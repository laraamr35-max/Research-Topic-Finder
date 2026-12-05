# Research Topic Finder

A Claude skill (`research-topic-finder2`) that finds, verifies, ranks and plans research topics, with a **shared paper memory**: papers that earlier users already read are reused instead of re-read.

## Install
Download `research-topic-finder2.skill` from this repository and add it as a skill in Claude.

## How the shared memory works
- `memory/papers.jsonl` is the shared library: one JSON record per paper (DOI, title, year, read depth, a short paraphrased summary, findings, methods, data, limits, tags, verified and retracted flags).
- At the start of a run the skill pulls this file (no account needed). At the end it lists the papers that are new and **asks the user before sharing**.
- With a yes, and a signed-in GitHub CLI, it opens a pull request adding a file under `contributions/`. The owner reviews and merges; a GitHub Action then folds the file into `memory/papers.jsonl`.
- Only public bibliographic data and paraphrased summaries are stored. Users' topics, ideas, files and names are never sent.
- Conflicts resolve to the deeper read, then verified, then newer. A retraction always wins.

## Layout
- `research-topic-finder2/` the skill source (`SKILL.md`, `agents/`, `scripts/`, `templates/`)
- `memory/papers.jsonl` the shared library
- `contributions/` incoming pull-request files, merged automatically
