# Study Program Intelligence

**Which new study programme would attract the most students to OTH Amberg-Weiden, and why does it suit the faculty?**

A reproducible data-analytics project that answers this for the Faculty of Electrical Engineering, Media and
Computer Science (EMI) at OTH Amberg-Weiden. It combines public data from federal and state statistics offices,
the Federal Employment Agency, programme catalogues, competitor module handbooks and search trends, and ranks
the shortlisted options with a multi-criteria decision analysis under uncertainty.

---

## Result (data-driven funnel, rerun under rules version 4; analysis freeze 4 Dec 2026)

**Under the strict reading of "existing resources" no new programme fits. If the faculty lets its current lecturers
write new modules in their own field, a cybersecurity bachelor is the leading candidate.** By the project's own
decision rule this is a conditional shortlist, not a recommendation: the answer does not survive the stricter
readings.

The professor's conditions were applied to every candidate: more students for EMI through a new programme, existing
staff and labs only, at least 20 first-years, and an overlap with existing lectures between 40 % and 80 %.

| Candidate (order in the list) | First-years | EMI already teaches (by content / by credit size) | Lab EMI lacks | Teaching beyond current lecturers and the 10-ECTS allowance for teaching assignments, strict / lenient | Verdict |
|---|---|---|---|---|---|
| **Cybersecurity bachelor (2)** | 30.8 | 58-76 % / 53-59 % | no | 10.0 / 0 ECTS | **conditional, first in the ranking** |
| Data science bachelor (18) | 20.3 | 55-77 % / 38-47 % | no | 11.3 / 0 ECTS | conditional, by content only |
| Informatik bachelor (control, 25) | 21.9 | 77 % / 67-68 % | no | 6.2 / 0 ECTS | conditional; outside the first 20, so not eligible |
| Elektrotechnik bachelor (5) | 28.8 | 76-79 % / 71-80 % | yes | 12.7 / 1.8 ECTS | fails |
| Business analytics and data science (3), systems engineering (10), computational / software engineering (19), communication and social media (20), all bachelors | 21-78 | 33-47 % / 26-38 % | two of them | 23-62 / 9-47 ECTS | fail |
| Four masters | | | | | not checked: three have no complete public module handbook (6, 8, 9), one is below the minimum cohort (15) |

- **Strict or lenient** is about new topics. Strict: only a topic an EMI module or timetable subject already has
  counts as teachable by current lecturers. Lenient: a new module in a field EMI teaches (computing, electrical and
  information engineering, media) also counts. **By content or by credit size** is about existing modules: does an
  EMI module with the same content cover a module, or must its credits match as well? Up to 10 ECTS on other topics
  may go to teaching assignments; anything above that is teaching beyond existing resources.
- **Cybersecurity bachelor in numbers:** about 31 first-years, about 26 of them new to OTH (range 8 to 83; fewer than
  15 if more than 51 % came from OTH's own programmes). New teaching 63-70 ECTS by credit size, about 1.4-1.6
  professor-equivalents a year, no new lab. Under the strict reading 15-20 ECTS lie on topics no current lecturer
  teaches (10 within the allowance for teaching assignments, 5-10 beyond it), among them penetration testing,
  forensics, reverse engineering, security operations, hardware security and IT-security law. Under the lenient
  reading the computing topics count as new modules by current lecturers, and about 5-7 ECTS (IT-security law,
  non-computing electives) remain teaching assignments.
- **Ranking:** cybersecurity is first in 91.6 % of 10,000 Monte Carlo draws against data science, first under every
  leave-one-criterion-out, and PROMETHEE II agrees. In an information ranking with the Informatik control it is first
  in 59.5 % of the draws (Informatik 36.3 %).
- **Robustness:** it wins 13.9 % of 248,832 rule combinations; in the other 86.1 % nothing passes. It falls with the
  strict reading, with a cap of 20 ECTS or less on new modules by current lecturers, or with at most 50 % from one
  existing programme (content reading).

**How this differs from the first funnel run.** That run named a general computer science bachelor as "the only
candidate". An independent re-check (`docs/funnel_recheck.md`) showed that only two EMI bachelors had been compared,
that the marking was not consistent, and that the lead came from a small "Computer Science" group. The rerun counts
each field as one candidate (Informatik then ranks 25th, 63rd as the rule was first written, for its many competitors
and a modest job measure), checks every EMI-field candidate of the first 20 that has a complete public handbook and
reaches the minimum cohort (7 bachelors, plus Informatik as a control), and marks all modules under one standard.

**Limits.** Every module judgement comes from AI readers (two blind readers on every module, a third on every
difference, a consistency pass); no person checked a row. First-year numbers are rough model sizes; "new to OTH" is
modelled, not measured. The job measure counts words in ads; competition counts are not validated. Earlier quality
checks that were not passed stay on record (Step 2 reader check 22 of 30, Step 3 coherence 70 %, similarity check,
Step 1b threshold). The supervisor has not yet confirmed three rule readings in writing (the 40-80 % reading,
uncapped new modules by current lecturers, two EMI modules covering one). Every rule changed after a result is a
logged deviation (`configs/funnel.yaml`, `version_4.deviations`). Details: `docs/funnel_run2_notes.md`; tables:
`results/v4_rerun/`.

**Earlier baseline (with new resources):** before the existing-resources condition, the analysis recommended a
Cyber Security B.Sc. with about 2 new professorships and a lab (tag `baseline-new-resources`,
`docs/evidence_tie_break.md`). The rerun reaches the same field from the data: under the lenient reading it needs no
lab EMI lacks and no new field of expertise, but 1.4-1.6 professor-equivalents of extra teaching that current staff
would have to absorb (whether they have the hours is not tested). The report and dashboard still show the baseline and are rewritten before the freeze.

---

## How the argument is built

| Claim | Question | Main methods |
|---|---|---|
| A. Demand | Do enough students want this? | Destatis first-year series, KMK projection, forecasting with rolling-origin backtests (MASE), Google Trends |
| B. Capture | How many would come to OTH? | Programme catalogue (4,875 unique offers, 4,806 of them bachelor or master), catchment from county school-leaver data, gravity/Huff model, cannibalisation model |
| C. Fit | Can EMI teach it? | NLP comparison of competitor and EMI module handbooks (multilingual embeddings + TF-IDF cross-check, CyBOK areas), staff and lab mapping |
| D. Outlet | Are there jobs? | BA job-ad snapshots, Bavarian employment statistics, BA shortage analysis |

All options then go through the kill rules (`docs/kill_rules.md`) and a ranking with MCDA + Monte Carlo
(Dirichlet-sampled weights, sampled score ranges, leave-one-criterion-out). Rules, weights and scoring scales
were fixed before any ranking was run; every method decision is in `docs/decision_log.md`.

**The data-driven funnel** (the current working answer; rules written before each step in `configs/funnel.yaml`,
`docs/funnel_preregistration.md`, later changes recorded in `docs/decision_log.md`; one step at a time, each
reviewed):

| Step | Question | Code (`analysis/`) |
|---|---|---|
| 0-1 | Rules; is the data there? | `funnel_inventory.py`, `funnel_modules.py` |
| 2 | What kinds of programme exist? (824 types from all offers, multilingual embeddings + clustering) | `funnel_types.py` |
| 3 | Not at OTH, in EMI's field; competition by content similarity | `funnel_units.py` |
| 4 | Are students coming? (subject pools, backtested trends) | `funnel_demand.py` |
| 5 | Are there jobs nearby? (BA job board) | `funnel_labour.py` |
| 6 | How many first-years, how many new to OTH? (Huff model) | `funnel_capture.py` |
| 7 | Can EMI teach it? (real handbooks, module by module, AI readers) | `funnel_shortlist.py`, `funnel_refs.py`, `funnel_feasibility.py` |
| 8 | Which one, and how sure? (MCDA, Monte Carlo, PROMETHEE, stress grid) | `funnel_rank.py`, `funnel_listspecs.py` |
| rerun | Rules version 4 after the re-check: one candidate per title, every EMI-field candidate of the first 20 with a complete public handbook, one marking standard, decision | `funnel_merge.py`, `funnel_gate4.py`, `funnel_mark4.py`, `funnel_rank4.py` |

---

## Repository structure

```
configs/            weights, scores, source register, download lists, portfolio and overlap configs
docs/               evidence documents (one per claim/step), decision log, kill rules, manifests
docs/report/        report source (one Markdown file per section; numbers are placeholders)
src/study_program_intelligence/
  ingest/           data collection (Destatis GENESIS, BA Studiensuche, BA Jobsuche, documents)
  transform/        parsing and cleaning (programmes, module handbooks, school-leaver tables)
  analysis/         themes, trends, module gaps, catchment, labour, forecast, capture,
                    cannibalisation, options, ranking
  report/           key numbers, figures, outline, report builder, spot checks
app/                Streamlit dashboard
data/               raw / interim / processed data (git-ignored, regenerated by the code)
results/            final tables of the funnel, one folder per step (committed; MANIFEST.csv lists every file)
reports/            generated tables, figures and the final report (git-ignored)
tests/              tests
```

Key documents to start with:
- `docs/funnel_run2_notes.md`: the data-driven funnel, step by step, with every number
- `notebooks/funnel_progress.ipynb`: the same in plain language, for the progress meetings
- `docs/evidence_funnel.md`: how the baseline shortlist was narrowed down
- `docs/evidence_ranking.md`: the final ranking and its robustness
- `docs/decision_log.md`: every method decision with date and reason
- `docs/kill_rules.md`: the exclusion and scoring rules

---

## Setup (Windows / PowerShell)

Requires Python 3.11+ (developed with 3.13).

```powershell
git clone https://github.com/SomanthaManuranga/study-program-intelligence.git
cd study-program-intelligence
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev,nlp,report,dashboard]"
```

Create a `.env` file in the repo root (never commit it; it is git-ignored):

```
GENESIS_TOKEN=<your Destatis GENESIS-Online API token>
CONTACT_EMAIL=<your email, sent in the User-Agent of every request>
```

A free GENESIS-Online account gives the API token. The PDF build of the report also needs a LaTeX engine
(xelatex, e.g. MiKTeX); Markdown and .docx work without it.

---

## Running the analysis

Run from the repo root with the virtual environment active. **One command rebuilds everything** from the data in
`data/raw/` (transform, analysis, key numbers, figures, report) and runs the tests:

```powershell
python -m study_program_intelligence.pipeline
```

Before it starts it checks that the manual inputs are in place (see *Manual downloads* below). It stops at the first
failing step, writes the full console output to `reports/pipeline_output.log`, and writes `reports/pipeline_log.md`
with the time of every step and a comparison of the new key numbers with the previous run, so any change in a result
is visible.

| Option | Use |
|---|---|
| `--ingest` | download the sources first (needs `.env`; files already downloaded are kept) |
| `--snapshot` | also take a dated job-ad snapshot (only on the snapshot dates; it adds data) |
| `--list` | show every step with its exact command |
| `--from <step>` | resume at a step, e.g. `--from analysis.forecast` |
| `--skip <step> ...` | leave steps out |
| `--no-tests` | do not run the tests at the end |

Every step is an ordinary module call (`python -m study_program_intelligence.<package>.<module>`) and can also be run
on its own; `--list` prints them in order. The `ingest` modules have a command-line help (`--help`).

**Tests** (also run at the end of the pipeline):
```powershell
python -m pytest
```
They check the PDF number parsing, the model building blocks (distances, gravity model, forecasts, score mappings,
Monte Carlo reproducibility), the configs (weights, score ranges, source register, citations), that every key number
is found in its evidence document and the report contains no hand-typed numbers, and the dashboard.

**Dashboard** (local only)
```powershell
streamlit run app/dashboard.py
python app/screenshots.py      # screenshots of every page (dashboard must be running)
```

Every number in the report and dashboard comes from `reports/key_numbers.yaml`, which links each value to its
evidence document. The report build stops on unknown placeholders or hand-typed numbers.

**The funnel** runs step by step, each from committed code (it refuses to run on uncommitted changes):
```powershell
python -m study_program_intelligence.analysis.funnel_types scan; python -m study_program_intelligence.analysis.funnel_types embed; python -m study_program_intelligence.analysis.funnel_types run
python -m study_program_intelligence.analysis.funnel_units run
python -m study_program_intelligence.analysis.funnel_demand
python -m study_program_intelligence.analysis.funnel_labour measure
python -m study_program_intelligence.analysis.funnel_capture
python -m study_program_intelligence.analysis.funnel_shortlist
python -m study_program_intelligence.analysis.funnel_feasibility verdict
python -m study_program_intelligence.analysis.funnel_rank
python -m study_program_intelligence.analysis.funnel_listspecs
# rerun under rules version 4 (the current result)
python -m study_program_intelligence.analysis.funnel_merge keywords; python -m study_program_intelligence.analysis.funnel_merge run
python -m study_program_intelligence.analysis.funnel_gate4 list
python -m study_program_intelligence.analysis.funnel_mark4 verdict
python -m study_program_intelligence.analysis.funnel_rank4
python -m study_program_intelligence.analysis.funnel_results      # copies the final tables into results/
```
Steps 5 and 7 and the rerun also collect data (job-ad counts, reference handbooks, AI marks); how is described in
`docs/funnel_run2_notes.md`. The marks of the AI readers are committed in `docs/funnel_module_marks_*.csv` and
`docs/funnel4_marks_*.csv`.

### Manual downloads
A few sources cannot be fetched by script (robots.txt or no API). These files must be placed by hand:
- **Google Trends** CSVs in `data/raw/trends/` (settings are recorded in `docs/evidence_demand_trends.md`)
- **OTH module handbooks** in `data/raw/oth modules/` (OTH `/fileadmin/` is disallowed for scripts)
- anything listed in `docs/manual_downloads.md`

The team's hand-checked theme labels (Step 38) are committed as `docs/theme_labels.csv`.

---

## Data sources and ethics

- **Public data only**, no personal data. Professors are referred to by role, not by name.
- **robots.txt respected** for every site; when a site disallows scripts, the data was skipped or downloaded by
  hand. Requests use a User-Agent with a contact address and a delay of at least 3 s (more if a site's Crawl-delay asks for it).
- **Every source is registered** in `configs/sources.yaml` with licence notes, and every download is recorded in
  a manifest in `docs/` (URL, date, SHA-256).
- **Raw data is not redistributed.** `data/` is git-ignored; the code regenerates it from the original sources.
  `results/` holds only derived tables (no raw download, no module text of another university, no internal file).

Main sources: Destatis GENESIS-Online (tables 21311, 21321), Bayerisches Landesamt für Statistik (school leavers,
employment, students by origin), KMK projections, Bundesagentur für Arbeit (Studiensuche/Hochschulkompass data,
Jobsuche, Engpassanalyse), university module handbooks, Google Trends.

