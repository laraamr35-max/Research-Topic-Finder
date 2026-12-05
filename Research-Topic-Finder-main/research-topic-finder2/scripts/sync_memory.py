#!/usr/bin/env python3
"""Sync the paper memory with the shared GitHub library.

  pull                       download the shared library and merge it into the working memory
  contribute [--yes]         send the records this user added to the shared library as a pull request

The shared library lives in the repository named in memory/config.json (memory/papers.jsonl on
the main branch). Reading needs no account. Contributing needs the GitHub CLI signed in
(`gh auth status`); it opens a pull request that the library owner reviews before anything
becomes shared. Without --yes, contribute only prints what would be sent (dry run). Always show
that list to the user and get a yes first.

Only public bibliographic data and paraphrased summaries are ever sent (paper_memory.py drops
every other field).
"""
import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_memory as pm  # noqa: E402

CFG = json.load(open(os.path.join(pm.SKILL_DIR, "memory", "config.json"), encoding="utf-8"))
REPO, BRANCH, SHARED = CFG["repo"], CFG.get("branch", "main"), CFG.get("path", "memory/papers.jsonl")
RAW = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{SHARED}"
BASELINE = os.path.join("work", "memory", "shared_baseline.jsonl")


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw).stdout.strip()


def pull(db):
    try:
        req = urllib.request.Request(RAW, headers={"User-Agent": "research-topic-finder"})
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8")
    except Exception as e:
        print(f"pull failed ({e}). Continuing with the local memory only.")
        return 1
    os.makedirs(os.path.dirname(BASELINE), exist_ok=True)
    with open(BASELINE, "w", encoding="utf-8") as f:
        f.write(body)
    recs = pm.open_db(db)
    res = {"added": 0, "updated": 0, "kept": 0}
    for r in pm.load(BASELINE).values():
        res[pm.upsert(recs, r)] += 1
    pm.save(db, recs)
    print(json.dumps(res), f"total={len(recs)} (from {REPO})")
    return 0


def new_records(db):
    """Records in the working memory that the shared library does not have, or has less deeply."""
    shared = pm.load(BASELINE)
    out = []
    for k, r in pm.open_db(db).items():
        old = shared.get(k)
        if old is None or pm.better(r, old):
            out.append(r)
    return out


def contribute(db, yes):
    if not os.path.exists(BASELINE):
        pull(db)
    recs = new_records(db)
    if not recs:
        print("Nothing new to contribute.")
        return 0
    print(f"{len(recs)} record(s) would be shared with {REPO}:")
    for r in recs:
        print(f"  - {r.get('title','?')} ({r.get('year','?')}) [{r.get('read_depth')}]")
    if not yes:
        print("Dry run. Ask the user, then re-run with --yes to open the pull request.")
        return 0
    try:
        run(["gh", "auth", "status"])
    except Exception:
        out = os.path.join("work", "paper_memory_export.jsonl")
        pm.save(out, {r["key"]: r for r in recs})
        print(f"GitHub CLI is not signed in. Records saved to {out}; send that file to the library owner.")
        return 2
    me = run(["gh", "api", "user", "--jq", ".login"])
    owner = REPO.split("/")[0]
    tmp = tempfile.mkdtemp(prefix="memsync_")
    try:
        if me.lower() == owner.lower():
            run(["gh", "repo", "clone", REPO, tmp, "--", "--depth", "1"])
            push_repo = REPO
        else:
            run(["gh", "repo", "fork", REPO, "--clone=false"])
            push_repo = f"{me}/{REPO.split('/')[1]}"
            run(["gh", "repo", "clone", push_repo, tmp, "--", "--depth", "1"])
        stamp = datetime.datetime.utcnow().strftime("%Y%m%d-%H%M%S")
        branch = f"memory-{stamp}"
        run(["git", "-C", tmp, "checkout", "-b", branch])
        d = os.path.join(tmp, "contributions")
        os.makedirs(d, exist_ok=True)
        pm.save(os.path.join(d, f"{stamp}-{os.getpid()}.jsonl"), {r["key"]: r for r in recs})
        run(["git", "-C", tmp, "add", "contributions"])
        run(["git", "-C", tmp, "-c", "user.name=paper-memory", "-c", "user.email=paper-memory@users.noreply.github.com",
             "commit", "-m", f"Add {len(recs)} paper memory record(s)"])
        run(["git", "-C", tmp, "push", "-u", "origin", branch])
        head = branch if push_repo == REPO else f"{me}:{branch}"
        url = run(["gh", "pr", "create", "--repo", REPO, "--base", BRANCH, "--head", head,
                   "--title", f"Add {len(recs)} paper memory record(s)",
                   "--body", "Records added by a user of research-topic-finder2. Public bibliographic data and paraphrased summaries only."])
        print("Pull request opened:", url)
    except subprocess.CalledProcessError as e:
        print("contribute failed:", e.stderr or e)
        return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=pm.DEFAULT_DB)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("pull")
    c = sub.add_parser("contribute")
    c.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    return pull(a.db) if a.cmd == "pull" else contribute(a.db, a.yes)


if __name__ == "__main__":
    sys.exit(main())
