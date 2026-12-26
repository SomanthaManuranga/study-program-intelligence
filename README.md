# Study Program Intelligence

**Which new study programme would attract the most students to OTH Amberg-Weiden, and why does it suit the faculty?**

A reproducible data-analytics project that answers this for the Faculty of Electrical Engineering, Media and
Computer Science (EMI) at OTH Amberg-Weiden. It combines public data from federal and state statistics offices,
the Federal Employment Agency, programme catalogues, competitor module handbooks and search trends, and ranks
the shortlisted options with a multi-criteria decision analysis under uncertainty.

---

## Result

> **Newest analysis: [programme_decision/RESULT.md](programme_decision/RESULT.md).** Four yes/no rules, then two scores: students new to OTH
> (German and international, counted separately from the start) and job growth to 2035 (forecast of 2026). A bachelor in Informatik is first, but it
> is **not a clear winner**; the shortlist has six programmes. The first eight places are all computing programmes. IT-Sicherheit is on place 6,
> because the new forecast expects less growth in its occupations. The result below is the earlier analysis.

**Recommendation: a bachelor in IT-Sicherheit (IT security) at the EMI faculty. Close alternative: a bachelor in
Embedded Systems, which ranks first if no new staff is allowed.** German and international students are counted from
the first step on. Rules: `docs/criteria_joint_v2.md` and `docs/criteria_route_a_total.md` (written before the
run; the best-case test was added when the list of candidates was known, before its result).

| | IT-Sicherheit | Embedded Systems |
|---|---|---|
| Score (1 to 5) | **4.02** | 3.84 |
| Already taught at EMI | 58-61 % (TH Deggendorf, TH Mannheim) | 62 % (one handbook, Universität Freiburg) |
| New teaching by existing lecturers | 59-65 ECTS | 62 ECTS |
| New staff | 5 ECTS of IT law | none |
| New lab | none | none |
| Students new to OTH in 2032 | 77 (range 50-77) | 62 (range 38-63) |
| Job growth 2023-2035, Germany | +9.7 % | +7.3 % |
| Full-time competitors within 150 km | 3 | 0 |

**How it was found.** 14,902 full-time programmes in Germany were grouped by meaning into 824 kinds. 175 are related to
EMI, not offered at OTH and not clearly shrinking. Of the 20 with the best first score, 13 are in EMI's field, and 7
were compared with EMI's courses module by module (10 handbooks, 528 modules). Five meet all conditions: 40-80 % taught
by courses EMI offers today, at most 45 ECTS (one professorship) of new staff, no new lab, at least 20 first-years.
They are ranked on students, future jobs, overlap, new teaching, competition and the regional gap: IT-Sicherheit 4.02,
Embedded Systems 3.84, Elektrotechnik 2.92, Systems Engineering 2.40, Robotik und Automatisierung 2.23.

**How sure.** IT-Sicherheit is first in 86.5 % of 10,000 random weight sets (76 % with a wider variation, below the
project's 80 % bar), clearly first in 13 of 18 single-rule changes, and first in 40 % of 2,000 random rule sets (in
25 % no programme passes). Embedded Systems leads with no new staff, under strict marking and, narrowly, without the
student trend.

**Limits.**
- First-years are model sizes from subject statistics. The 77 assumes that the growth of international students
  continues; without any trend it is 47, with German students only 32.
- Module judgements come from AI readers following written rules; no person checked them. Embedded Systems and Robotik
  rest on one handbook and one reader each.
- Six of the 13 were not checked by module: two have no public handbook, four do not reach first place in a best-case
  test. The closest of these, Informations- und Elektrotechnik, misses it by only 0.001 points in the most extreme case.
- The job forecast covers all workers in Germany, not graduates or the region.
- This run was made after the analysis freeze of 4 December 2026.

**The written report gives a different answer.** `docs/report_final/` also uses a second way of grouping, the official
subject classification. With both groupings, Technische Informatik is first (4.31) and IT-Sicherheit second (4.00).
Whether to use one grouping or both is an open question for the supervisor.

**Earlier result (data-driven funnel):** a data science bachelor, under stricter rules (no new and no hired lecturers,
German students only in the first step). See `docs/funnel_reasoning.md`, `docs/funnel_run2_notes.md` and
`results/final_frame/`.

**Earlier baseline (with new resources):** before the existing-resources condition, the analysis recommended a
Cyber Security B.Sc. with about 2 new professorships and a lab (tag `baseline-new-resources`). The report and
dashboard still show the baseline and are rewritten before the freeze.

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

**The data-driven funnel** (steps 1 to 6 feed the current result; rules written before each step in `configs/funnel.yaml`,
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
| final | The supervisor's conditions: suitable existing lecturers only, 40-80 % overlap, 20 first-years | `funnel_final.py` |

**The current result** builds on the funnel (code in `joint/`):

| Step | Question | Code (`joint/`) |
|---|---|---|
| 1 | Which kinds lead when German and international students count? | `route_a_total.py` |
| 2 | How much does EMI teach today? (real handbooks, courses in the current timetables only) | `mark.py`, `offered.py` |
| 3 | How many students in 2032? | `demand.py` |
| 4 | How do the jobs develop to 2035? (BIBB-IAB projection) | `jobs_build.py` |
| 5 | Which one, and how sure? | `frame2.py`, `route_a_total_rank.py` |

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
                    cannibalisation, options, ranking, funnel
  joint/            joint analysis of both team members' approaches and the current result
  crosscheck/       independent cross-check with a second grouping (local app: app_crosscheck/)
  report/           key numbers, figures, outline, report builder, spot checks
app/                Streamlit dashboard
data/               raw / interim / processed data (git-ignored, regenerated by the code)
results/            final tables (committed): joint_v2_route_a_total/ is the current result, joint_v2/ the report's,
                    the other folders are the funnel's steps
reports/            generated tables, figures and the final report (git-ignored)
tests/              tests
```

Key documents to start with:
- `docs/criteria_route_a_total.md` and `docs/criteria_joint_v2.md`: the rules of the current result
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
# rerun under rules version 4
python -m study_program_intelligence.analysis.funnel_merge keywords; python -m study_program_intelligence.analysis.funnel_merge run
python -m study_program_intelligence.analysis.funnel_gate4 list
python -m study_program_intelligence.analysis.funnel_mark4 verdict
python -m study_program_intelligence.analysis.funnel_rank4
python -m study_program_intelligence.analysis.funnel_final      # the decision under the supervisor's conditions
python -m study_program_intelligence.analysis.funnel_results      # copies the final tables into results/
```

**The current result** (after the funnel):
```powershell
python -m study_program_intelligence.joint.route_a_total          # Step 1 with German and international students
python -m study_program_intelligence.joint.route_a_total_rank     # decision and robustness -> results/joint_v2_route_a_total/
```
It uses the committed marks (`docs/funnel4_marks_*.csv`, `docs/joint_marks_*.csv`) and the outputs of the other `joint`
modules; their order is in the docstring of `joint/frame2.py`.

Funnel steps 5 and 7 and the rerun also collect data (job-ad counts, reference handbooks, AI marks); how is described in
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

