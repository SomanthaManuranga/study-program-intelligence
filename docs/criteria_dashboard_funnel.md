# Criteria: the funnel dashboard (written before building)

**Goal.** An interactive dashboard of the funnel's final result for the meeting with the supervisor. A reader who
has never seen the project understands the answer in about 30 seconds and can then explore the evidence: candidates,
the module check, students, jobs and robustness.

**Build.**
- `python -m study_program_intelligence.report.funnel_dashboard` reads `results/` (final frame, rules version 4) and,
  for the module rows, the facts in `docs/funnel4_marks_*.csv` via `final_facts()`. It writes `reports/dashboard/`:
  `index.html` (copied from the template `app/funnel_dashboard/index.html`) and `data.js` (all numbers).
- To run it locally, open `reports/dashboard/index.html` in a browser. No server is needed. A private Artifact link
  is published for the meeting.

| # | Criterion | Target |
|---|---|---|
| D1 | Every number shown comes from `data.js`; the template has no digit in visible text | test passes |
| D2 | Per handbook, the ECTS split recomputed from the module rows equals `funnel5_frame.csv` (overlap, new teaching, outside teaching) | difference below 1e-6, asserted in the build |
| D3 | The 2019-2024 student series of each checked candidate gives back the candidate's trend in `funnel4_candidates.csv` | difference below 1e-6, asserted |
| D4 | The new-to-OTH curve gives back the decision's values (model share, 35 %, 50 %, break-even) | difference below 0.05, asserted |
| D5 | Every section has a title, one sentence on why it matters, and labels what is fact and what is interpretation | all sections |
| D6 | Interactions: tooltips on every chart; clicking a candidate opens its details; clicking a handbook bar opens its modules; search, filter and sort in the module table; sidebar navigation with a way back to the overview | all work in the browser |
| D7 | Results of the earlier run (Monte Carlo, PROMETHEE, stress grid) are labelled as such wherever they appear | every place |
| D8 | No console errors; no sideways page scroll at 1366 px or 400 px; readable in light and dark | checked in the browser |
| D9 | A fresh reviewer checks every claim sentence against the sources | no wrong claim left |
| D10 | No lecturer names or labels, no personal data | none |
| D11 | Works opened from disk and as a published Artifact | both |

At most three rounds of fixes. If a criterion still fails after that, it is reported as failed.
