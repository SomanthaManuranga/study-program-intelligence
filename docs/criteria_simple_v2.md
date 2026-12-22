# Simplified analysis, version 2: fixed rules first, then ranking, then robustness tables

Written before the run (Soma, 22 Dec 2026: the 40-80 % rule and the limit of one professorship of new staff must be
visible in the ranking, the timetables decide what EMI teaches, less important criteria go, and the supervisor asked for
the robustness analysis as several tables with changed settings). Replaces the walk and the robustness part of
`docs/criteria_simple.md`; the list, the student estimate and the job forecast stay. Code: `joint/simple_tables.py`.

**Known beforehand, so not a blind test:** the result of version 1 (IT-Sicherheit BA 3.89, Informatik BA 3.59,
Technische Informatik BA 3.41), its 11 single changes, and that Digital Engineering BA comes first if the laboratory
rule is dropped. Not known: the ranking when limits change, and the share of all combinations.

## Fixed rules (yes or no, before any ranking)

| No. | Rule | Source |
|---|---|---|
| R1 | New to OTH, and within EMI's field | task |
| R2 | 40 to 80 % of the programme is taught by courses EMI offers today | supervisor |
| R3 | New staff at most one professorship: 45 credits a year | supervisor allows new staff; the limit is the team's |
| R4 | No laboratory EMI lacks | scope: existing resources |

R2 to R4 must hold on every handbook of the programme that was read.

**What EMI teaches comes from the timetables** of summer 2026 and winter 2026/27, because the handbooks are not up to
date. A handbook only describes the content of a course. So:

- A handbook course that is in neither timetable does not count (65 of 478 entries). As before.
- New: a timetable course without any handbook entry counts when its title names the same subject and it belongs to a
  programme of the same level. 53 of 259 timetable subjects have no handbook entry; most are teacher training and
  language courses. The four modules this changes are in `docs/simple_timetable_only.csv`. Their content is not known.

## Ranking of the programmes that keep the fixed rules

Two criteria: students new to OTH in 2032 (60 %) and change of labour demand to 2035 (40 %). Points as before, over all
66 kinds, so a point does not change when a limit changes. A programme that breaks a fixed rule gets no place.
Programmes that were not compared course by course get no place either; the table says how high the best of them stands.

## Robustness tables

Each table changes one setting and shows the place of every programme; the other settings stay at the main rules.

| Table | Settings |
|---|---|
| A Weights (students / jobs) | 40/60, 50/50, **60/40**, 70/30, 80/20 |
| B Overlap limits | 30-80 %, 40-70 %, **40-80 %**, 40-90 %, 50-80 % |
| C New staff | none, half a professorship (22.5), **one (45)**, two (90; outside the rule, only to show the effect) |
| D Student numbers | no trend, **half the trend**, full trend, German students only |
| E Course comparison and data | **main**, strict comparison, all handbook courses (also those not in the timetables), past job growth, a missing laboratory allowed |

**All combinations:** the fixed rules stay (40-80 %, one professorship, timetables, no new laboratory); everything that is
our own choice varies: 5 weights x 4 student numbers x 2 job measures x 2 comparisons x 2 ways to weigh credits x 2 ways
to choose electives = 320. Reported: the share in which each programme is first.

**Clear:** the recommended programme is first in at least 80 % of the 320 combinations. If not, it is reported as a
shortlist. A setting in which another programme is first is named in the text and on the slide.

**Done when:** the five tables and the 320 combinations are in `results/simple_v2/`, the main ranking repeats version 1
apart from the timetable-only courses, and for every setting it is stated if an unchecked programme stands above the first.

## Result (22 Dec 2026)

66 kinds on the list, 22 compared course by course, 11 keep the fixed rules. No programme that was not compared scores
above the fifth place (best: Wirtschaftsinformatik MA, 3.19).

| Place | Programme | Taught today | New staff | Students new to OTH 2032 | Jobs to 2035 | Score |
|---|---|---|---|---|---|---|
| 1 | **IT-Sicherheit BA** | 58 to 61 % | 5 credits | 61 | +9.7 % | 3.89 |
| 2 | Informatik BA | 66 to 77 % | 0 | 42 | +11.7 % | 3.59 |
| 3 | Technische Informatik BA | 76 to 80 % | 0 | 46 | +8.8 % | 3.41 |
| 4 | Embedded Systems BA | 62 % | 0 | 51 | +7.3 % | 3.40 |
| 5 | Visual Computing MA | 57 % | 0 | 42 | +7.8 % | 3.20 |

- **Single changes:** IT-Sicherheit BA is first in 15 of 18 settings, among them every weight and every overlap limit.
  Another programme is first when no new staff is allowed (Informatik BA), with two professorships (Business Analytics &
  Data Science BA, outside rule R3) and when a missing laboratory is allowed (Digital Engineering BA, outside rule R4).
- **All combinations inside the fixed rules:** first in 309 of 320 (96.6 %); Informatik BA in 8, Game Design MA in 3.
  **Clear** by the rule above.
- **Unchecked programmes:** in 41 of the 320 combinations one stands above the first (Film BA in 37, Wirtschaftsinformatik
  MA in 4), all with 80 % weight on students or German students only. If all of them kept the rules, IT-Sicherheit BA
  would still be first in 268 of 320 (83.8 %).
- **Timetable-only courses** change three programmes by a few points (Digital Engineering BA 62 instead of 56 % at the
  lower end); none gains or loses a place.
- Places 3 and 4 are a tie in practice (3.41 and 3.40), and Technische Informatik BA is at the upper limit (79.7 %).

**Added after the first run, disclosed:** two master programmes (Quantum Engineering, Game Design) had been compared for
the joint analysis but were not linked to this list; both fail (10 % and 24 % taught). Before that the share was 97.5 %.
