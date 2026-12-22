# Criteria and rules: the joint analysis

Written and committed before the joint code runs. Branch `soma/joint`. Code: `src/study_program_intelligence/joint/`.
Outputs: `data/interim/joint/` (working tables), `results/joint/` (final tables), `docs/joint_analysis.md` (the
write-up) and its PDF.

## Why

The team has two analyses of the same question with two answers: the funnel on `soma/funnel` (data science bachelor)
and the independent cross-check on `poovallal/dev` (IT-Sicherheit, bachelor and master). Soma's four comments on the
study guide name gaps in the funnel. The joint analysis keeps what each analysis does well, closes the gaps, and
gives one answer with its reasoning.

Known before these rules were written: both answers, both result tables, and that the two analyses disagree mainly on
how "existing resources" is tested. So this is not a blind analysis. Every rule below that could move the answer is
marked [K] and has a sensitivity.

## What is kept, and from whom

| Piece | Taken from | Why |
|---|---|---|
| The conditions of the final frame (F1-F7 in `docs/criteria_funnel_final.md`): a suitable EMI lecturer for every module, no new lab, 40-80 % already taught, content counts, electives teachable first, minimum class 20 | funnel | it is the supervisor's binding condition (existing staff and labs only), tested module by module |
| Marking by facts (covered, topic, field, lab, general), strict and lenient reading from the same marks | funnel | one standard for every candidate; `docs/funnel_marking_rules.md`, version 4, unchanged |
| Candidates by official subject and level, ranked for every EMI subject, masters included | cross-check | independent of the funnel's text grouping; covers masters |
| Random rule sets (sweep) | cross-check | tests all rules at once, not one at a time |
| Two blind readers and a third on disagreement | both | |

## The nine changes (J1-J9)

| # | Change | Rule |
|---|---|---|
| J1 | Full-time only, strictly | An offer labelled full-time whose study models say "berufsbegleitend" is not full-time. Competition counts are reported with and without these offers. A reference handbook of a part-time programme is flagged; a verdict that rests only on part-time references is "not established for a full-time programme". |
| J2 | Modules, not names | A candidate is tested on each reference handbook separately and must pass on every one. For every candidate with two or more handbooks the agreement between the handbooks is reported (difference in overlap, and whether the verdict is the same). Whether a kind is "already at OTH" is decided by the module test (more than 80 % from one OTH programme), not by a subject tag; the only name rule is an identical programme name at the same level at OTH. |
| J3 | International students | First-years = German first-years (distance model, as before) + international first-years. International first-years = German first-years x f / (1 - f) x k, where f is the foreign share of first-years in the candidate's subjects in Bavaria (last year of the series) and k is OTH's share of foreign students relative to the Bavarian universities of applied sciences (official statistics by university; 1 if not available, flagged). Range: low 0, high k = 1. The minimum class is tested on the total [K]; the German-only test is a sensitivity. |
| J4 | At least 20 candidates with a module check | See "The walk" below. |
| J5 | Northern Germany | A descriptive step: first-years per full-time offer in EMI's subjects by Land and by north / south, German and foreign, 2019-2024; which kinds are popular elsewhere and missing in the south; what public data say about reasons. It nominates nobody by itself; it is reported for each checked candidate. Scope 2 is unchanged: student numbers come from Bavaria and the catchment, competition and trends are Germany-wide, and the north is the comparison group of the regional-gap measure. Two exceptions are measured (amended 30 Nov, before this step's code ran, after the cross-check's note on where the north enters): international students are not tied to a region (J3), and a rare programme (at most 5 full-time offers in Germany at its level) can draw students from all of Germany, so for rare candidates the Germany-wide first-years per offer are reported next to the Bavarian size, as a sensitivity that does not enter the class-size test. |
| J6 | Masters are checked | A master candidate is not dropped for lack of a nearby handbook; references are searched Germany-wide. Master class size: the funnel's model where it has the candidate, otherwise the cross-check's graduate pipeline, flagged as a different measure. |
| J7 | Two routes | Route A: the funnel's gate order (rules version 4). Route B: the cross-check's ranking per level with its handbook rule off and its band and relabel rules as flags (the state before its three rule changes of 29 Nov), because the module check now decides those questions for every candidate. |
| J8 | Rule sweep | After the module check: 2,000 random rule sets (ranges below). Reported: how often each candidate passes and how often it is first. |
| J9 | The lecturer rule stays the main test | F2 as in the final frame. Reported next to it for every candidate: the result if hired teaching of up to 5 and up to 10 credits is allowed. Checked from public handbooks: whether a law module is already taught at OTH (in EMI or in another faculty). |

## The walk (J4, J7)

- Nominees of route A: candidates in gate order that are in EMI's field (reader's mark yes or partly), not a mixed
  type, with at least 20 first-years in the funnel's model.
- Nominees of route B, bachelor and master lists apart: kinds in rank order that are "eligible" there (at least 20
  new first-years, topic coverage at least 40 %).
- The lists take turns: A, B bachelor, B master. A list's turn takes its next nominee that is not yet in the set. A
  nominee of one route that is the same programme as a nominee already in the set (crosswalk: the B subject is the
  most frequent subject among the A candidate's full-time offers of that level, or equal names) joins it and is marked
  "found by both".
- A nominee whose name OTH already offers at the same level is not a candidate (condition "not already at OTH").
- A nominee without a complete, public, full-time reference handbook after 5 tries (universities of applied sciences
  first) is logged "no handbook" and does not count.
- The walk stops when 20 candidates have a completed module check. Every candidate already checked by either team
  stays in the set, so the set can be larger than 20, never smaller. [K: the 12 candidates already checked are known;
  the walk decides only the new ones.]

## Module check

- Marking rules: `docs/funnel_marking_rules.md`, version 4, unchanged. Every handbook in the set is marked under this
  one standard, also the cross-check's handbooks (its own marks stay as an independent second opinion and are
  reported next to ours).
- Packet format (deviation from version 4, to keep the reading load possible): each row shows up to 8 EMI modules
  with descriptions cut to 700 characters; the reader has the short catalogue (number, title, credits, 300
  characters) and may search the full catalogue. Calibration: 40 rows of the earlier marking are marked again in the
  new format; the agreement with the earlier final facts is reported (target: at least 85 % of rows give the same
  status; if lower, the difference is reported as marking uncertainty, the marks are not changed).
- Readers: a first reader marks every row. A second blind reader marks every row of a handbook that passes or lies
  near a pass on the first reader's marks (overlap within 10 points of the band, or at most 10 credits without a
  suitable lecturer), and 10 drawn rows of every other handbook. A third reader settles the rows on which the two
  differ. No person checks the marks (as in the final frame); stated as a limit.
- Sequential rule: a candidate must pass on every reference. A candidate that clearly fails its first reference
  (after the second reader) gets no second reference; a candidate that passes or nearly passes gets a second one
  where a public handbook exists. One reference only is flagged.

## Decision (unchanged from the final frame, applied to the joint set)

- Pass: F2-F7 on every reference, with J1 and J3.
- No passer: name the closest. One passer: recommend if first-years new to OTH (total) are at least 15, else
  shortlist. Two or more: rank the passers on the shared criteria (demand .30, labour .20, fit .20 with feasibility
  .15 as teaching load, differentiation .10, regional .05; values 1-5 scaled over the checked set), 10,000 weight
  draws; recommend the first if it is first in at least 80 % of the draws, otherwise report a shortlist.
- Reported for every candidate, one rule at a time: German students only; hired teaching up to 5 and up to 10
  credits; strict marking; electives as listed; credit-size reading; minimum class 15 and 25; the cross-check's own
  marks where they exist.

## Sweep ranges (J8)

marking: lenient, strict. size: content, size. electives: teachable first, as listed. hired teaching: 0, 5, 10 credits.
minimum class: 15, 20, 25. internationals counted: yes, no. band low: 0.30, 0.40, 0.50. band high: 0.75, 0.80, 0.85.
upper end on: all EMI modules, one programme. first-years: one draw from each candidate's low-central-high range
(triangular). weights: Dirichlet around the shared weights (concentration 20). Seed 2026.

## Criteria

| # | Criterion | Target |
|---|---|---|
| Q1 | At least 20 candidates have a completed module check under one marking standard | >= 20 |
| Q2 | Every candidate in the set is shown with pass or fail for every condition, the reason, and which route found it | all |
| Q3 | Every one of Soma's four comments has a step that answers it with numbers, or a stated limit | 4 of 4 |
| Q4 | Marking: calibration agreement with the earlier marks reported; reader agreement reported per handbook | reported; calibration >= 85 % or stated as uncertainty |
| Q5 | Where both teams marked the same handbook, both overlaps are shown side by side | all such handbooks |
| Q6 | A second run of the frame and the sweep gives the same numbers | same |
| Q7 | A fresh-context reviewer recomputes the frame figures and the decision, and checks every claim of the write-up against the result tables | no wrong number, no unsupported claim |
| Q8 | The write-up is in plain English, explains each step (what, why, result, how sure), names what came from which analysis, and states the limits | reviewer confirms |
| Q9 | Tests pass | all |
| Q10 | No lecturer data, no module text of other universities and no internal file in the repository | none |

If a criterion still fails after three rounds it is reported as failed; no criterion is loosened.
