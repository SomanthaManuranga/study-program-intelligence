# Result of the programme decision

**Informatik (bachelor) is on first place, but it is not a clear winner.** By the rule written before the run
([RULES.md](RULES.md), section 5) the answer is a shortlist of six programmes. What holds much better: the new programme
should be a **computing programme**. The first eight places are all computing programmes.

This is the last version. It uses two scores only: students new to OTH and job growth. The first version also used the days
to fill a job. That criterion was removed after the result was known, to keep the analysis simple ([RULES.md](RULES.md),
section 7). Both results are shown below.

## From all programmes to the ranking

| Step | Left |
|---|---|
| Full-time study offers in Germany | 14,902 |
| Kinds of programmes with similar content | 824 |
| New to OTH and in EMI's field | 66 |
| At least 20 new students in 2032 | 38 |
| Compared course by course (29 of the 66) and all four rules kept | 14 |

## The ranking

| Place | Programme | Score | New students 2032 (German + international) | Job growth to 2035 | EMI already teaches | Handbooks read | Place in the first version |
|---|---|---|---|---|---|---|---|
| 1 | Informatik BA | 3.72 | 28 (20 + 8) | +12.6 % | 66-77 % | 4 | 3 |
| 2 | Business Analytics & AI MA | 3.56 | 34 (28 + 7) | +8.4 % | 43 % | 1 | 1 |
| 3 | Technische Informatik BA | 3.48 | 30 (22 + 9) | +9.4 % | 76-80 % | 2 | 4 |
| 4 | Visual Computing MA | 3.48 | 33 (28 + 5) | +8.3 % | 57 % | 1 | 5 |
| 5 | Data Science BA | 3.27 | 27 (19 + 8) | +8.4 % | 55-79 % | 2 | 6 |
| 6 | IT-Sicherheit BA | 3.24 | 37 (29 + 8) | +4.2 % | 58-61 % | 2 | 11 |
| 7 | Embedded Systems BA | 3.21 | 26 (22 + 4) | +8.6 % | 62-78 % | 2 | 7 |
| 8 | Embedded Systems MA | 3.03 | 21 (16 + 5) | +8.6 % | 42 % | 1 | 9 |
| 10 | Film BA | 2.74 | 39 (38 + 2) | -1.7 % | 55 % | 1 | 13 |

All 66 kinds: [results/ranking.csv](results/ranking.csv). All jobs in Germany together shrink by 2.8 % from 2025 to 2035.

## The four tests

| Test | First place |
|---|---|
| One change at a time (26 changes) | Informatik BA 17, Business Analytics & AI MA 5, four others 1 each |
| All 840 combinations | IT-Sicherheit BA 28 %, Visual Computing MA 16 %, Film BA 15 %, Business Analytics & AI MA 14 %, Informatik BA 11 %, Technische Informatik BA 9 % |
| Student numbers wrong by 25 % | Informatik BA 42 %, Business Analytics & AI MA 18 %, Visual Computing MA 13 %, Technische Informatik BA 10 % |
| Fewer IT jobs because of AI | Informatik BA loses the first place in all three cases (twice to Business Analytics & AI MA, once to IT-Sicherheit BA) |

The bar for a clear winner was 80 %. **Shortlist by the rule:** Informatik BA, IT-Sicherheit BA, Business Analytics & AI MA,
Visual Computing MA, Film BA, Technische Informatik BA.

Counted after the run, not part of the decision rule: a computing programme is first in 81 % of the combinations and in 94 %
of the draws with student errors of 25 %.

| Programme | Keeps the rules in | Among the first five in |
|---|---|---|
| Visual Computing MA | 100 % of the combinations | 86 % |
| Technische Informatik BA | 100 % | 82 % |
| IT-Sicherheit BA | 100 % | 64 % |
| Film BA | 100 % | 60 % |
| Business Analytics & AI MA | 50 % | 47 % |
| Informatik BA | 50 % | 41 % |

Informatik BA drops out when credits are compared by size: TH Nürnberg's programme then has only 23 % that EMI teaches.

## Health check of the whole analysis

[results/health.json](results/health.json), written by `health.py`. Questions and limits were fixed before the run.

| No. | Question | Result | Good? |
|---|---|---|---|
| H1 | Are the search data sound? | 19,872 offers, none twice; no kept programme has the title of an OTH programme | yes |
| H2 | Are the student numbers realistic? | Germans: 28 per bachelor programme in our estimate, 18 in OTH's official average at Amberg for 2024 (factor 1.6). Internationals: 6.4 and 6.2 | yes, but high |
| H3 | Are the course comparisons sound? | all 839 courses of 22 handbooks: every course counted as taught is in a timetable; a second calculation gives the same shares | yes |
| H4 | Are the job numbers right? | growth calculated again: same. 18 of 19 rows found automatically in the forecast PDFs, one checked by eye | yes |
| H5 | Does the way of giving points decide the winner? | with points over the kept programmes only, Business Analytics & AI MA is first; with ranks, Technische Informatik BA | **no** |
| H6 | Does one handbook decide the winner? | Informatik BA keeps the rules without any one of its four handbooks | yes |
| H7 | Can the result be repeated? | a second run gives the same files | yes |
| H8 | Does the version of the job forecast decide the winner? | with the forecast of 2024, IT-Sicherheit BA is first (4.12) and Informatik BA second (4.00) | **no** |

"No" means the check is not passed. **In short: the data and the calculations are sound. The exact order of the first places
is not certain.** This fits the decision "no clear winner".

## Weak points

- **The student numbers are probably too high.** If the German numbers are cut to the size of OTH's official average, Informatik
  BA has 21 new students, just above the limit of 20, and four of the 14 programmes fall below it. In 2025 OTH's official
  number was lower still. The first six places stay the same with these lower numbers.
- **Informatik BA is close to what OTH has.** OTH offers Medieninformatik, Industrie-4.0-Informatik, Künstliche Intelligenz and
  Geoinformatik. We assume that 17 % of the students would come from other OTH programmes. Above 28 % Informatik BA loses
  the first place, above 41 % it has fewer than 20 new students.
- **One programme scores higher but breaks a rule:** Business Analytics & Data Science BA (4.30, 52 students) needs 55 credits
  of new staff; the limit is 45. Two changed marks would let it pass. It was read in one handbook.
- No person has checked the course comparisons yet. They were made by AI readers. The three programmes added for this analysis were
  read by one AI reader who knew the first ranking.
- The job forecast has no group for IT security. It is counted with networks, administration and software development.
- "International" means foreign citizens, also those who went to school in Germany.
- In 36 % of the combinations a programme that was not compared stands above the first. In the main ranking none does.
- User Experience / Human-Computer Interaction BA, missed by the first grouping, stays below the first place (2.60; at most
  3.31 by the occupation rule). It would score 4.38 if all its graduates counted as computer scientists.
- Several analyses were made in this project, with different first places. This one had the simplest rules, but its rules were
  written with the earlier results known.

## Why IT-Sicherheit BA is not first

It has the most new students of the computing programmes that keep the rules (37). It loses on jobs: the 2026 forecast expects +4.2 % for its
occupations, the forecast of 2024 expected +9.7 %. The weights are not the reason: with 60 or 70 % for students it is still
not first. It is first when no IT occupation grows, because then the computing programmes differ mostly in their students.

## AI, robotics, chips and quantum

| Field | Where it is |
|---|---|
| AI | OTH already has AI programmes. Business Analytics & AI MA is on place 2; AI Engineering of Autonomous Systems MA has fewer than 20 students (19) |
| Robotics | Robotik und Automatisierung BA keeps all rules, place 12; the master has 18 students |
| Chips | Microelectronics and Microsystems MA has 19 students, just below the limit |
| Quantum | the master fails the 40 % rule (10 %); the bachelor has 18 students and needs a laboratory EMI lacks |

## The first version, with days to fill a job

Business Analytics & AI MA 3.36, Digital Engineering MA 3.30, Informatik BA 3.25, Technische Informatik BA 3.19, Visual
Computing MA 3.17, IT-Sicherheit BA 2.81 (place 11). Also no clear winner. Files:
[results/first_version/](results/first_version/).

## Files

`python -m programme_decision.run` and `python -m programme_decision.health` (from the repository root, need the project's
data folder) write [numbers.json](results/numbers.json), [ranking.csv](results/ranking.csv), [tests.csv](results/tests.csv),
[combinations.csv](results/combinations.csv), [random_errors.csv](results/random_errors.csv) and
[health.json](results/health.json). Job numbers: [inputs/jobs_2026.csv](inputs/jobs_2026.csv).
