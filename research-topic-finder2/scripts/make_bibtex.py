#!/usr/bin/env python3
"""Create references.bib from refs.json, keeping only verified references.

Usage: python make_bibtex.py refs.json references.bib [--include-unverified]
"""
import argparse
import json
import re


def esc(s):
    return (s or "").replace("{", "\\{").replace("}", "\\}").replace("&", "\\&")


def key_for(ref, used):
    base = ref.get("key")
    if not base:
        first = (ref.get("authors") or ["anon"])[0]
        surname = re.sub(r"[^A-Za-z]", "", first.split(",")[0].split()[-1]) or "anon"
        base = f"{surname}{ref.get('year', 'nd')}"
    key, n = base, 1
    while key in used:
        n += 1
        key = f"{base}{chr(96 + n)}"
    used.add(key)
    return key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("refs")
    ap.add_argument("out")
    ap.add_argument("--include-unverified", action="store_true")
    a = ap.parse_args()
    with open(a.refs, encoding="utf-8") as f:
        refs = json.load(f)
    if isinstance(refs, dict):
        refs = refs.get("references", list(refs.values()))
    used, kept, skipped = set(), 0, []
    with open(a.out, "w", encoding="utf-8") as out:
        for ref in refs:
            if not ref.get("verified") and not a.include_unverified:
                skipped.append(ref.get("key") or ref.get("title"))
                continue
            authors = ref.get("authors") or []
            if isinstance(authors, str):
                authors = [authors]
            out.write(f"@article{{{key_for(ref, used)},\n")
            out.write(f"  title = {{{esc(ref.get('title'))}}},\n")
            if authors:
                out.write(f"  author = {{{' and '.join(esc(x) for x in authors)}}},\n")
            if ref.get("year"):
                out.write(f"  year = {{{ref['year']}}},\n")
            if ref.get("venue"):
                out.write(f"  journal = {{{esc(ref['venue'])}}},\n")
            if ref.get("doi"):
                out.write(f"  doi = {{{re.sub(r'^https?://(dx[.])?doi[.]org/', '', ref['doi'])}}},\n")
            if ref.get("url"):
                out.write(f"  url = {{{ref['url']}}},\n")
            out.write("}\n\n")
            kept += 1
    print(f"Wrote {kept} entries to {a.out}. Skipped {len(skipped)} unverified: {skipped}")


if __name__ == "__main__":
    main()
