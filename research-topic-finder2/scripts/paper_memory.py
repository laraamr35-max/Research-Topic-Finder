#!/usr/bin/env python3
"""Shared paper memory: papers that were already read, with what was learned from them.

A skill folder is read-only and is not synced between accounts, so the memory is a plain
JSONL file that travels with the skill (memory/papers.jsonl) and can be exported, merged and
re-packaged. Only public bibliographic data and a neutral summary of the paper are stored,
never the user's own topic, ideas, files or name.

Commands (all take --db PATH; default: work/memory/papers.jsonl, seeded from the skill's
memory/papers.jsonl on first use):

  lookup  --doi D | --title T | --query "words"   print matching records as JSON
  add     --file rec.json                         add or update records (object or list)
  export  --out FILE                              write the user's working memory to FILE
  merge   FILE [FILE ...]                         merge other memory files into --db
  stats                                           counts by read depth, year, verified
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = os.path.join(SKILL_DIR, "memory", "papers.jsonl")
DEFAULT_DB = os.path.join("work", "memory", "papers.jsonl")

# Fields that may be stored. Anything else is dropped on purpose (privacy).
FIELDS = ["key", "doi", "arxiv", "title", "authors", "year", "venue", "url",
          "read_depth", "summary", "findings", "methods", "data", "limits",
          "tags", "verified", "retracted", "added", "updated"]
DEPTH = {"abstract": 1, "methods": 2, "fulltext": 3}


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def norm_doi(d):
    d = (d or "").strip().lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d)


def make_key(r):
    if r.get("doi"):
        return "doi:" + norm_doi(r["doi"])
    if r.get("arxiv"):
        return "arxiv:" + re.sub(r"v\d+$", "", r["arxiv"].strip().lower())
    t = norm(r.get("title"))
    first = norm((r.get("authors") or [""])[0] if isinstance(r.get("authors"), list) else r.get("authors"))
    return "t:" + hashlib.sha1(f"{t}|{r.get('year','')}|{first}".encode()).hexdigest()[:16]


def clean(r):
    out = {k: r[k] for k in FIELDS if k in r and r[k] not in (None, "")}
    if "doi" in out:
        out["doi"] = norm_doi(out["doi"])
    out["key"] = make_key(out)
    out.setdefault("read_depth", "abstract")
    return out


def load(path):
    recs = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    r = clean(json.loads(line))
                    recs[r["key"]] = r
    return recs


def save(path, recs):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for k in sorted(recs):
            f.write(json.dumps(recs[k], ensure_ascii=False) + "\n")


def better(new, old):
    """True if `new` should replace `old` on a conflict."""
    if new.get("retracted") and not old.get("retracted"):
        return True
    if old.get("retracted") and not new.get("retracted"):
        return False
    a = (DEPTH.get(new.get("read_depth"), 0), bool(new.get("verified")), new.get("updated", ""))
    b = (DEPTH.get(old.get("read_depth"), 0), bool(old.get("verified")), old.get("updated", ""))
    return a > b


def upsert(recs, r):
    r = clean(r)
    today = datetime.date.today().isoformat()
    r.setdefault("added", today)
    r.setdefault("updated", today)
    old = recs.get(r["key"])
    if old is None:
        recs[r["key"]] = r
        return "added"
    if better(r, old):
        r["added"] = old.get("added", r["added"])
        # keep tags from both sides
        r["tags"] = sorted(set(old.get("tags", [])) | set(r.get("tags", [])))
        recs[r["key"]] = r
        return "updated"
    old["tags"] = sorted(set(old.get("tags", [])) | set(r.get("tags", [])))
    return "kept"


def open_db(path):
    if not os.path.exists(path) and os.path.exists(SEED):
        save(path, load(SEED))
    return load(path)


def score(r, words):
    hay = norm(" ".join([r.get("title", ""), r.get("summary", ""), " ".join(r.get("tags", [])),
                         r.get("venue", "")]))
    return sum(1 for w in words if w in hay)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DEFAULT_DB)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("lookup")
    p.add_argument("--doi"); p.add_argument("--title"); p.add_argument("--query")
    p.add_argument("--limit", type=int, default=20)
    p = sub.add_parser("add"); p.add_argument("--file", required=True)
    p = sub.add_parser("export"); p.add_argument("--out", required=True)
    p = sub.add_parser("merge"); p.add_argument("files", nargs="+")
    sub.add_parser("stats")
    a = ap.parse_args()

    recs = open_db(a.db)

    if a.cmd == "lookup":
        hits = []
        if a.doi:
            r = recs.get("doi:" + norm_doi(a.doi))
            hits = [r] if r else []
        elif a.title:
            t = norm(a.title)
            hits = [r for r in recs.values() if norm(r.get("title")) == t]
        elif a.query:
            words = [w for w in norm(a.query).split() if len(w) > 2]
            scored = sorted(((score(r, words), r) for r in recs.values()), key=lambda x: -x[0])
            hits = [r for s, r in scored if s > 0][: a.limit]
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    elif a.cmd == "add":
        with open(a.file, encoding="utf-8") as f:
            data = json.load(f)
        data = data if isinstance(data, list) else [data]
        res = {"added": 0, "updated": 0, "kept": 0}
        for r in data:
            res[upsert(recs, r)] += 1
        save(a.db, recs)
        print(json.dumps(res))
    elif a.cmd == "export":
        save(a.out, recs)
        print(f"exported {len(recs)} records to {a.out}")
    elif a.cmd == "merge":
        res = {"added": 0, "updated": 0, "kept": 0}
        for fp in a.files:
            for r in load(fp).values():
                res[upsert(recs, r)] += 1
        save(a.db, recs)
        print(json.dumps(res), f"total={len(recs)}")
    elif a.cmd == "stats":
        by_depth, by_year = {}, {}
        for r in recs.values():
            by_depth[r.get("read_depth")] = by_depth.get(r.get("read_depth"), 0) + 1
            by_year[r.get("year")] = by_year.get(r.get("year"), 0) + 1
        print(json.dumps({"total": len(recs), "read_depth": by_depth,
                          "verified": sum(1 for r in recs.values() if r.get("verified")),
                          "retracted": sum(1 for r in recs.values() if r.get("retracted")),
                          "by_year": dict(sorted(by_year.items(), key=lambda x: str(x[0])))},
                         ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main())
