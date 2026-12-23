# Final analysis: result

Rules: `docs/criteria_final_analysis.md` (written before the run). Numbers: `results/final/numbers.json`.

**Recommendation: a bachelor in IT-Sicherheit (cyber security).** It is first in 85.0 % of the 320 combinations of our own
settings; the bar was 80 %.

## How the list gets shorter

| Step | Left |
|---|---|
| Programmes in Germany, all study forms | 19,872 |
| Full-time programmes | 14,902 |
| Kinds of programmes (grouped by meaning) | 824 |
| Kinds by degree (bachelor, master) | 1,285 |
| Close to EMI and not at OTH, by computer | 365 |
| Similar kinds merged | 175 |
| In EMI's field, read one by one | 74 |
| Not the same subject as an OTH programme | 66 |
| Compared course by course | 26 |
| Keep all fixed rules | 12 |

Fixed rules: 40 to 80 % of the courses are taught at EMI today (two timetables), at most one professorship of new staff
(45 credits), no laboratory EMI lacks.

## Ranking

| Place | Programme | Score | New students 2032 | Jobs to 2035 | Taught today | New staff (credits) |
|---|---|---|---|---|---|---|
| 1 | IT-Sicherheit BA | 3.89 | 61 | +9.7 % | 58-61 % | 5 |
| 2 | Informatik BA | 3.59 | 42 | +11.7 % | 66-77 % | 0 |
| 3 | Technische Informatik BA | 3.41 | 46 | +8.8 % | 76-80 % | 0 |
| 4 | Embedded Systems BA | 3.40 | 51 | +7.3 % | 62-78 % | 0 |
| 5 | Visual Computing MA | 3.20 | 42 | +7.8 % | 57 % | 0 |
| 6 | Data Science BA | 3.11 | 40 | +7.6 % | 55-79 % | 0 |
| 7 | Film BA | 2.88 | 47 | +3.4 % | 55 % (best case) | 0 |
| 8 | Embedded Systems MA | 2.75 | 27 | +7.3 % | 42 % | 0 |
| 9 | Systems Engineering BA | 2.62 | 54 | -1.0 % | 42 % | 5 |
| 10 | Elektromobilität und autonomes Fahren BA | 2.43 | 49 | -1.8 % | 69 % | 5 |
| 11 | Robotik und Automatisierung BA | 2.36 | 34 | +1.8 % | 60 % | 0 |
| 12 | Kommunikation und Soziale Medien BA | 2.16 | 27 | +1.7 % | 42-47 % | 36 |

Higher score, but a fixed rule is broken: Business Analytics & Data Science BA (4.02; 55 credits of new staff) and Digital
Engineering BA (3.99; needs a materials-testing laboratory).

Existing lecturers would have to prepare 59 to 65 credits of new courses for IT-Sicherheit BA. "Existing staff" means that
the subject belongs to EMI's field; whether they have the time and the special knowledge (digital forensics, penetration
testing) is for the faculty to answer.

## Scorecard

| Test | Rule written before | Result | |
|---|---|---|---|
| Recommendation | first in at least 80 % of 320 combinations | 85.0 % | passed |
| Single changes | reported | first in 15 of 18 | reported |
| F1 second language model | IT-Sicherheit BA still first | second; Systems Engineering BA first | **not passed** |
| F2 handbooks | six more handbooks | five read; none usable for Visual Computing MA | partly |
| F2 unchecked programmes | reported | none scores above the first in any combination | reported |
| F3 student numbers | reported | first in 65 / 48 / 33 / 23 % of the draws (error 1.25 / 1.5 / 2 / 3 times) | reported |
| F4 check by a person | table prepared | 52 rows, not ticked yet | open |

## What the tests say

**Second language model.** The number of kinds is almost the same (818 against 824), but the borders between them move: only
22 of 66 kinds are found again. IT-Sicherheit BA is one of them (74 % overlap, 60 students both times). Systems Engineering BA
is not: its new group mixes it with mechanical engineering and teacher training, and its estimate rises from 54 to 140
students, which puts it first. By the written rule the test is not passed. The places below the first depend on the grouping.
Of the 96 groups read, one is a kind the first grouping did not have and that fits EMI: "User Experience /
Human-Computer-Interaction" BA (3 programmes, about 58 students). It was not compared.

**Student numbers.** The model's error is not known. If every estimate may be wrong by 25 % on its own, IT-Sicherheit BA is
first in 65 % of the draws; at about 50 % it is first in fewer than half. It stays the most frequent first place at every size.

**Where the first place changes.** No new staff at all: Informatik BA. Two professorships: Business Analytics & Data Science
BA. Laboratories of other faculties allowed: Digital Engineering BA. Students weighted 70-80 % with no trend or with German
students only: Film BA.

**Margins.** IT-Sicherheit BA would have to lose 5 (handbook A) or 8 (handbook B) of its taught courses to fall below 40 %.
Business Analytics & Data Science BA would come first if EMI could teach two of its business courses.

## Limits

- About half of the students in the estimate for IT-Sicherheit BA are international (29 of 61 are German).
- The course marks come from AI readers; the five new handbooks have one reader.
- Visual Computing MA, Film BA and four others rest on one handbook. Film BA is a best case (its technical track).
- Student numbers are rough estimates of a distance model, not a forecast.
- The job forecast is for Germany, not for the region.
