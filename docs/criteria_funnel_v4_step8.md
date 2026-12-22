# Criteria: rules version 4, Step 8 (which programme, and how sure)

Written and committed before the ranking code runs. Rules: `configs/funnel.yaml`, `ranking`, `stress_tests`,
`decision` (version 3) with `version_4.verdict`, `ranking_inputs`, `new_to_oth_scenarios`, `decision_first` and the
deviations. Code: `analysis/funnel_rank4.py`. Known before this step: the gate verdicts of R3-R8 (no firm passer;
conditional: cybersecurity, data science, the Informatik control). No ranking number has been computed.

## The frame (professor's conditions, as Soma restated them on 28 Nov 2026)

| Condition | How it enters |
|---|---|
| More students for EMI through a new programme | criterion demand (first-years new to OTH) and the screen "not at OTH" |
| Must match OTH's existing resources | the gate: no lab EMI lacks, no teaching beyond current lecturers (X = 0) |
| At least 20 first-years | minimum cohort 20 on the central first-years of the model (stress 25) |
| Overlap below 40 %: ruled out | band minimum 0.40 on every reference handbook |
| Overlap above 80 %: not a new programme | band maximum 0.80, reported in both readings: share from one existing OTH programme (primary) and overlap with all EMI modules |

## Exact readings (decided before the run)

| # | Case | Reading |
|---|---|---|
| D1 | Decision set | the candidates of the first 20 of the gate order that got a module check; the Informatik control (order 25) is not in the set and is shown in a separate information ranking |
| D2 | No firm passer | the set is the conditional passers (`version_4.decision_first`); a winner is a "conditional recommendation" with its condition |
| D3 | Inputs | trend, first-years, job ads, competition and regional share from the merged candidates (`funnel4_candidates.csv`); trend low and high from the windows starting one year earlier and later; job ads low and high from the smallest and largest keyword; fit and feasibility as `version_4.ranking_inputs` |
| D4 | Stress grid | every factor of `stress_tests.downstream_factorial` that can change a set or a central score (min_cohort, pool_trend, overlap_band, overlap_reading, one_programme_max, N cap, references, fit_value, feasibility_value, differentiation, labour_measure, value_anchors, widenings), plus the factor "combination" (strict or lenient x content or size). In a spec the set is the first-20 candidates that pass the gate under that spec; its winner has the highest central score; a spec without a passer has no winner |
| D5 | Win share | share of all specs won by the candidate, no-winner specs in the denominator; also reported within the specs of each combination |
| D6 | Person check | not done (deviation 5); verdicts are "AI marks only" |
| D7 | "New to OTH" | scenarios (model share, 35 %, 50 %) and the break-even share for every conditional passer; the ranking keeps the model's share |
| D8 | Foreign students added flat (pool_trend) | first-years new to OTH x 1 / (1 - foreign share of the merged pool's last year) |

## Criteria

| # | Criterion | Target |
|---|---|---|
| S1 | A second run gives the same output hashes | same |
| S2 | A fresh-context reviewer recomputes the central scores, P(rank 1), P(beats the runner-up), the PROMETHEE order and the win share | no wrong number |
| S3 | The outcome follows `decision.rule` mechanically (bars 0.5 / 0.8 / 0.5; PROMETHEE agreement) | yes |
| S4 | The decision sentences name the condition, the new teaching in ECTS and professor-equivalents under strict x size and under the passing combination, the first-years, and the break-even share | all named |
| S5 | Every one of the professor's conditions is shown with pass or fail for every checked candidate | all |
| S6 | Tests pass | all |
| S7 | README, explainer and notebook state the result with its condition and limits; a fresh reviewer checks every claim | no unsupported claim |
