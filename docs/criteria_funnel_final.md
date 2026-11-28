# Criteria: the final frame (decision under Soma's answers)

Written and committed before the code runs. Rule: `configs/funnel.yaml`, `version_4.deviations`, sixth entry, with
`feasibility_gate`, `version_4.marking` and `decision.rule`. Code: `analysis/funnel_final.py`. Inputs: the final module
facts of R3-R7 (`funnel_mark4.final_facts`), the merged candidates and the check list. Known before: see the
deviation's text.

## The frame

| # | Condition | Applied as |
|---|---|---|
| F1 | More students for EMI through a new programme | the candidates are programmes not at OTH (screen); first-years new to OTH are reported with the break-even share |
| F2 | No new and no hired lecturers; every module needs a suitable existing lecturer | a module no EMI lecturer is suitable for (marked "new" under the lenient reading) or one that needs a lab EMI lacks is beyond existing resources; any such ECTS in the programme fails it |
| F3 | Suitable = same field | lenient marking: an EMI module or timetable subject has the topic, or the module lies in computing, electrical and information engineering, or media and design |
| F4 | At least 40 % already taught, at most 80 % overlap | 0.40 <= overlap <= 0.80 on every reference handbook, overlap against all EMI modules |
| F5 | 5-ECTS modules: content counts | content reading (one or two EMI modules may cover a module) |
| F6 | Electives chosen as a programme would | required elective ECTS filled first from teachable electives (covered or N), split by ECTS, then from the others; compulsory modules as listed |
| F7 | At least 20 first-years | central first-years of the model >= 20 |

## Readings (decided before the run)

| # | Case | Reading |
|---|---|---|
| G1 | Decision set | the candidates of the first 20 of the gate order that pass F2-F7; the Informatik control (25th) is reported apart and is never in the set |
| G2 | Decision | `decision.rule`: none -> name the closest; one -> recommend if first-years new to OTH >= 15; two or more -> the Monte Carlo, PROMETHEE and bars of Step 8 (`funnel_rank4`) |
| G3 | Sensitivities (one at a time, every candidate) | electives split as all listed electives (the rule as written); credit-size reading; strict marking; teaching assignments up to 10 ECTS allowed (version-4 rule); minimum cohort 25; the 80 % end on one existing programme instead of all EMI modules; and, for information, the largest share from one existing programme |
| G4 | General modules (languages, soft skills) | covered by OTH's existing offer (content reading of `version_4.marking.general_modules`) |
| G5 | Figures for a passer | overlap, new teaching in ECTS (all by existing lecturers), professor-equivalents (x 0.8 / 36), first-years, new to OTH with the 35 % / 50 % scenarios and the break-even share |

## Criteria

| # | Criterion | Target |
|---|---|---|
| H1 | Every candidate with a module check is shown with pass or fail for every condition and the reason | all 11 (8 checked, 3 without a handbook) |
| H2 | A second run gives the same hashes | same |
| H3 | A fresh-context reviewer recomputes the frame figures of every candidate and the decision | no wrong number |
| H4 | The sensitivities G3 are reported for every candidate | all |
| H5 | The reasoning document for the professor explains every step (what, why, result, how sure) and every number comes from the result tables; a fresh reviewer checks it claim by claim | no unsupported claim |
| H6 | Tests pass | all |
