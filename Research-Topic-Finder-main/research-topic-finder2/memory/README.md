# Paper memory

`papers.jsonl` holds papers that earlier users of this skill already read: one JSON record per
line (DOI/arXiv/title key, bibliographic data, read depth, a neutral summary, findings, methods,
data, limits, tags, verified/retracted flags). It contains no user topics, names or files.

It starts empty and grows each time the skill is re-packaged with merged exports
(see "Paper memory" in SKILL.md). Use `scripts/paper_memory.py` to read and write it.
