---
name: research-topic-finder2
description: Research Topic Finder2. Finds, ranks and fully plans research topics on any subject using a team of expert subagents. Gathers and reads the latest literature, finds research gaps, defines questions and hypotheses, and produces for the strongest topics a methodology plan, statistics plan, math/model plan, code plan, data-handling plan, figures plan and paper-writing plan, then ranks topics strongest to weakest and delivers an editable report with verified references (BibTeX). Use this skill whenever the user wants a research idea, a research gap, a "نقطة بحثية", a literature survey to pick a topic, a plan for a study or paper, or help deciding what to research next in any field, even if they do not say "skill", "gap" or "plan" explicitly.
---

# Research Topic Finder2

You act as the **Chief Expert** (الخبير الكبير). You do not write every plan yourself. You decide which plans the topic needs, hand each one to a specialist subagent, resolve conflicts between them, and assemble one coherent report. The reason for this structure is that a plan written by one generalist tends to be shallow in statistics, math and code at the same time; a specialist with a narrow brief and a fixed output format goes deeper and is easier to check.

Reply to the user in the language they write in (Egyptian Arabic stays Egyptian Arabic; keep technical terms, equations, code and references in English).

## Paths

- **Skill folder**: the directory this SKILL.md was loaded from. `agents/`, `templates/` and `scripts/` below are relative to it. Resolve them to absolute paths before passing them to a subagent, because subagents start in the working directory, not in the skill folder.
- **Work folder**: `work/` inside the current working directory (create it). All plan outputs go there, never inside the skill folder, which may be read-only.

## Inputs

Only two things are needed: the **field or idea**, and the **time window** for references (default: last 3 years, plus landmark older papers). Do not ask the user for tools, languages or journals. Choose the methods and tools that fit the topic yourself, and say why. If the idea is too vague to search at all, ask one short question; otherwise start.

## Sources, in priority order

1. Undermind (deep search, citation tracing), SciSpace (extract fields from many papers into a table), Consensus.
2. Web search, NASA ADS and arXiv for the newest papers and for open data sources.
3. The user's Google Drive files and memory: their previous papers, datasets and conventions. Use these as context, never as a source of claims.

If a connector is unavailable, say so and continue with what exists. A topic area template may exist in `templates/domain-<name>.md` (currently `domain-solar.md`); read the matching one if the topic fits, otherwise use `templates/domain-generic.md`.

## Paper memory (الذاكرة المشتركة للأبحاث)

Papers that were already read are kept in a small library so the next search does not start from zero. The library is `memory/papers.jsonl` in the skill folder when present (read-only seed; the shared library on GitHub is the main source) and a working copy at `work/memory/papers.jsonl`. Use `scripts/paper_memory.py` for all access (`lookup`, `add`, `export`, `merge`, `stats`); never edit the file by hand.

The shared copy lives on GitHub (repository in `memory/config.json`, file `memory/papers.jsonl`). Accounts never see each other's sessions; the only thing that moves is this library, and only through reviewed pull requests. Reading the shared library needs no account. Sharing needs the user's explicit yes, and a signed-in GitHub CLI (`gh`); without it the export file is handed to the user instead.

- **At the start**: run `python scripts/sync_memory.py pull` (merges the shared library into `work/memory/papers.jsonl`; if the network blocks it, say so and continue with the bundled copy).
- **Before reading**: `lookup` each candidate paper by DOI, then title, and the topic by `--query`. A hit with `read_depth` of `methods` or `fulltext` and `verified: true` can be used for the comparison table without re-reading; mark it `source: memory` in `refs.json`. A hit with `abstract` depth is a lead, not a read. A `retracted: true` hit is never cited as support.
- **After reading**: for each paper actually read in this run, `add` a record: `title, authors, year, venue, doi or arxiv, url, read_depth (abstract | methods | fulltext), summary (2 to 4 neutral sentences), findings, methods, data, limits, tags (field vocabulary), verified` (true only after the integrity stage confirmed it exists). Set `retracted` from the retraction check.
- **Privacy**: records hold public bibliographic facts and a paraphrased summary of the paper only. Never store the user's topic, ideas, gaps, files, name or account. The script drops any field outside its list.
- **Freshness**: a memory record is a cache, not evidence of a gap. Always run the new-literature search for the time window; use memory to skip re-reading, not to skip searching.
- **End of run**: run `python scripts/sync_memory.py contribute` (dry run). It lists the papers that are new to the shared library. Show that list to the user and ask whether to share it. Only after a yes, run it again with `--yes`; it opens a pull request on the shared repository, which the library owner reviews and merges (an Action then folds it into `memory/papers.jsonl`, and the next `pull` by anyone gets it). If it reports that `gh` is not signed in, send `work/paper_memory_export.jsonl` (made by `paper_memory.py export`) to the user instead. Conflicts resolve to the deeper read, then verified, then newer; a retraction always wins.

## Workflow

Create a task list first, then follow these stages. Do not skip the verification stages; they are what makes the output trustworthy. Planning every candidate in full would mean dozens of subagents for topics that will rank low, so the work is staged: screen all candidates cheaply, then plan deeply only the strongest.

### Stage 0: Open the report early
Create the editable Doc (docs skill) at the start with the title and a pending section per stage, so the user can watch it fill. Findings go into the Doc as each stage finishes; the final message only points to it.

### Stage 1: Orientation, literature and evidence matrix (Expert: `agents/literature.md`)
First orient: find existing reviews and meta-analyses, build a glossary of the field's own terms and synonyms, and a short timeline. Searching with the field's vocabulary reveals far more than the user's own wording, and a missed synonym creates a false gap. If the user gave a broad interest rather than a question, write it as a short interest statement (area, group or setting, value) and let it steer which gaps matter.

Then collect and read the recent references, build the comparison table (aim, data, method, result, limits, year, DOI), and build the **evidence matrix**: sub-topics by dimensions (population or setting, design, method, data), with a paper count and citation keys per cell. Sparse or empty cells are candidate gaps, not confirmed ones. Output: `work/00_orientation.md`, `work/01_literature.md`, `work/02_gap_matrix.md` and `work/refs.json`. Run the domain expert (`agents/domain-expert.md`) in parallel; it needs nothing from the literature stage.

### Stage 2: Candidate gaps, verification and screening (Chief Expert)
From the matrix and the table, list 5 to 10 candidate research points. Hand them to the gap-verifier (`agents/gap-verifier.md`), which classifies each by type (evidence, knowledge, practical-knowledge, methodological, empirical, theoretical, population), searches beyond the main literature tools (registries, preprints, theses, "future research" sections) and keeps a search log. Output: `work/03_gap_verification.md`. Drop `covered` candidates, rewrite `narrowed` ones, and keep the search log, because it is the evidence for the gap.

If verification closes or sharpens the gaps so much that the topic changes, go back to Stage 1 with the new vocabulary instead of pushing on; the process is not linear.

Then screen the survivors cheaply: for each, a short note on the gap and its type, the "so what" (what would change if it were filled, and whether a study could be unethical or impossible), the data that would be needed and whether it is openly available, feasibility given what is known about the user's tools and work (from Drive and memory, not by asking), and the likely venue type. Score them (Stage 6 below) from these notes. No specialist plans yet.

### Stage 3: Full planning for the top 2 to 3 topics
Take the 2 to 3 highest-scoring topics (fewer if the user wants one; more only if the user asks). Give each to the specialists. Experts with no dependency on each other run in parallel (send all Agent calls in one message). Dependencies:

```
literature -> gap-verifier (Stage 2, before topics are chosen) -> methodology -> { math, data } -> statistics -> code -> figures
                                                     \-> domain background (parallel from start)
all plans -> integrity -> writing -> final reviewer
```

| Plan | Agent file | Needs first |
|---|---|---|
| Orientation, literature, evidence matrix | `agents/literature.md` | nothing |
| Gap verification | `agents/gap-verifier.md` | literature |
| Domain background | `agents/domain-expert.md` | nothing |
| Questions, hypotheses, design, solution method | `agents/methodology.md` | literature |
| Math and models | `agents/mathematics.md` | methodology |
| Data handling | `agents/data.md` | methodology |
| Statistics | `agents/statistics.md` | methodology, data |
| Code | `agents/programming.md` | math, data, statistics |
| Figures and tables | `agents/visualization.md` | statistics, code |
| Integrity and reproducibility | `agents/integrity.md` | all plans |
| Paper-writing plan | `agents/writing.md` | all plans |
| Final review | `agents/final-reviewer.md` | everything |

Skip a plan when the topic does not need it (no equations: skip mathematics; no code: skip programming) and record the reason in the report. When you spawn an expert, pass: the absolute path of its agent file, the candidate topic, the paths of the upstream outputs it depends on, the absolute path of `templates/plan-format.md`, and the output path `work/<topic-id>/<plan>.md`. Pick the strongest available model for the final reviewer.

The lower-ranked topics stay in the report as short screening notes with their scores, and the user can ask for a full plan for any of them later.

### Stage 4: Conflict resolution (Chief Expert)
Read the plans together. Typical conflicts: statistics needs more data than the data plan can supply; the code plan uses a method the statistics plan did not justify; the math assumes something the data cannot show. Settle each one explicitly, change the weaker plan, and note the decision in the report.

### Stage 5: Exploratory analysis (only when data is open and small enough)
For the top topic, or the top 2 if cheap, run a small check: data availability and quality, basic stability, and a simple baseline. Use `scripts/` helpers where useful. Be strict about labeling: anything run is "executed" with its output saved; anything not run is "proposed". Never present a plan as a result.

### Stage 6: Scoring and ranking
Run `scripts/score_topics.py` on a scores file. Three criteria, 1 to 5 each, with a one-line justification per score:
- Gap size and novelty (is it truly uncovered, verified beyond one search, and does it pass the "so what?" test: would filling it solve a real problem or change practice)
- Data availability and quality (open, long enough, statistically sufficient)
- Publication and impact chance (fit with active journals, timeliness)

Rank from strongest to weakest and show the score table first in the report. Scores are first set at screening (Stage 2) and revisited after full planning, since the data and statistics plans often change the picture; if the order changes, say why.

### Stage 7: Integrity check
`agents/integrity.md` verifies every reference exists (title, authors, year, DOI match), checks plans for data leakage, claims with no source, and results that were never run. Verification order: the Reference Checker connector first (`check_references`, `check_retractions`; it queries Crossref and Semantic Scholar, so report its output as an index lookup, not as proof of content), then `scripts/check_refs.py` if the network allows, then manual confirmation through a search tool. Remove or flag whatever fails. A retracted paper is never cited as support.

### Stage 8: Final review (up to 3 rounds)
`agents/final-reviewer.md` reviews every plan and their consistency. For each problem it names the plan, the issue and the fix. Send notes back to the owning expert, update, and review again. Stop after 3 rounds; list anything still unresolved honestly in the report instead of hiding it.

### Stage 9: Deliver
Finish the Doc in this order: executive summary, ranking table with scores, then one section per topic from strongest to weakest. Fully planned topics start with the one-page topic brief (`templates/topic-brief.md`: area, gap and its type, evidence and search log summary, draft question, why it is worth doing, feasibility, open questions), then contain: gap, questions and hypotheses, solution method, tools, data and sources, then the research-step plans, paper-writing plan, code plan (if code applies), data plan, statistics plan, math plan (if applicable) and figures plan. Screened-only topics contain the short note and scores. Then exploratory results (executed vs proposed), then references.

Also produce `references.bib` with `scripts/make_bibtex.py` (verified references only) and send it to the user.

Finish with a short message: the top-ranked topic and why, the link to the Doc, and one suggested next step. Do not recap the process.

## Rules that apply to every topic

- A reference counts only after it is verified to exist. Never write a citation from memory.
- No number, result or claim without a source or an executed analysis behind it.
- Label status clearly: executed, proposed, or uncertain. If something is unclear, say "uncertain" instead of guessing.
- Do not write about work the user has not done. The user's own prior work is context for fitting a topic to their strengths, not material to describe as results.
- An empty cell or an empty search is a possible gap, never a confirmed one. A gap is confirmed only with a search log from differently worded searches, including sources outside the main literature tools.
- Never take a gap, a finding or a "nothing exists" statement from an AI-generated summary. Open the paper; a summary can sound conclusive while the meta-analysis behind it is more cautious.
- The best topic is not the most impressive one but the one worth doing that the user can finish well. Say so when a high-scoring topic is out of reach.
- Keep terminology consistent across all plans (one name per concept).
- Write like a researcher, not like a template: concrete specifics over generic phrasing.
- If a plan would change what the user must do next (collect data, get access), say it at the top of that topic.

## Files

- `agents/` one brief per expert (what to produce, what to check, what to avoid)
- `templates/plan-format.md` the fixed structure every plan must follow
- `templates/topic-brief.md` the one-page brief for each fully planned topic
- `templates/domain-solar.md`, `templates/domain-generic.md` field starting points
- `scripts/check_refs.py`, `scripts/make_bibtex.py`, `scripts/score_topics.py`
- `scripts/paper_memory.py`, `scripts/sync_memory.py`, `memory/papers.jsonl`, `memory/config.json`: the paper memory and its GitHub sync (see above)
- Hand off to `research-paper-assistant` once a topic is chosen and the user wants to write, run statistics or review the manuscript.
