#!/usr/bin/env python3
"""Verify that references in refs.json exist, using Crossref (DOI) and a URL check.

Usage: python check_refs.py refs.json [--out refs_checked.json]

Each reference gets "verified": true/false and "verify_note". The network is allowlisted in
some sandboxes; if requests fail the reference is marked "unverified" (not "verified"), so
the integrity expert must confirm it by another route.
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def fetch_json(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "research-topic-finder/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def check_doi(ref):
    doi = (ref.get("doi") or "").strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    if not doi:
        return None, "no DOI"
    try:
        data = fetch_json("https://api.crossref.org/works/" + urllib.parse.quote(doi))
    except Exception as e:  # network blocked, 404, timeout
        return None, f"DOI lookup failed: {e}"
    msg = data.get("message", {})
    title = (msg.get("title") or [""])[0]
    year = None
    for k in ("issued", "published-print", "published-online"):
        parts = (msg.get(k) or {}).get("date-parts") or [[None]]
        if parts and parts[0] and parts[0][0]:
            year = parts[0][0]
            break
    t_ok = norm(title) and (norm(title) in norm(ref.get("title")) or norm(ref.get("title")) in norm(title))
    y_ok = (not ref.get("year")) or (year is None) or abs(int(ref["year"]) - int(year)) <= 1
    if t_ok and y_ok:
        return True, "DOI resolves, title and year match"
    return False, f"DOI resolves but mismatch (Crossref: '{title}', {year})"


def check_url(ref):
    url = ref.get("url")
    if not url:
        return None, "no URL"
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "research-topic-finder/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return (r.status < 400), f"URL status {r.status} (page exists; title not compared)"
    except Exception as e:
        return None, f"URL check failed: {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("refs")
    ap.add_argument("--out")
    a = ap.parse_args()
    with open(a.refs, encoding="utf-8") as f:
        refs = json.load(f)
    if isinstance(refs, dict):
        refs = refs.get("references", list(refs.values()))
    bad = 0
    for ref in refs:
        ok, note = check_doi(ref)
        if ok is None:
            _, note2 = check_url(ref)
            # A URL alone only proves a page exists, so it never upgrades to "verified"
            note = f"{note}; {note2}"
            # Network may be blocked: a reference the integrity expert confirmed by hand
            # (opened it through a search tool and matched title/year) keeps its status.
            if ref.get("verified_manually") is True:
                ok = True
                note += "; confirmed manually"
        ref["verified"] = ok is True
        ref["verify_note"] = note
        status = "OK " if ok else ("BAD" if ok is False else "UNV")
        if ok is not True:
            bad += 1
        print(f"[{status}] {ref.get('key', '?')}: {note}")
    out = a.out or a.refs
    with open(out, "w", encoding="utf-8") as f:
        json.dump(refs, f, ensure_ascii=False, indent=2)
    print(f"\n{len(refs) - bad}/{len(refs)} verified; {bad} need manual confirmation. Saved to {out}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
