# Simplified analysis: rules

Written before the run (Soma, 22 Dec 2026: "find out the loopholes", "remove the unwanted criteria or the less important
ones and do the analysis again from the beginning"). Code: `joint/simple.py`.

**Known beforehand, so this is not a blind test:** every earlier result (IT-Sicherheit BA first with 4.02, Embedded
Systems BA 3.84), the students new to OTH of today per kind, and which programmes passed the module check. Not known:
the new order, and the values for 2032 and jobs of the kinds never checked. A criterion is removed only for a reason
that does not depend on who wins. The result is reported whichever programme comes first.

## Loopholes found and what is done

| No. | Loophole | Evidence | Done |
|---|---|---|---|
| L1 | Overlap and new teaching effort are one measure, counted twice (35 % of the score) | correlation 0.99 among the five passers | both leave the score; the 40-80 % test already covers them |
| L2 | More overlap gave more points, although the supervisor set an upper limit because more overlap means a relabelled programme | scope 1 | as L1 |
| L3 | Competition counted twice: in the student estimate (nearby competitors reduce it) and as a criterion; its count failed validation twice | funnel Steps 3 and 6 | leaves the score |
| L4 | Supply gap in the south: data for one of five passers, everybody gets 3.0 | results/joint_v2_route_a_total | removed |
| L5 | The "not clearly declining" filter removes nothing by itself | 17 of 1,285 units flagged, all already out for another reason | removed; the trend is in the student estimate |
| L6 | The first score used job ads of one day, which the final ranking rejects; and had other criteria than the final ranking | configs/analysis.yaml, frame2 | one ranking with the same criteria from the start |
| L7 | "First 20" is an arbitrary cut, and 7 of the 20 places went to subjects outside EMI's field (architecture, civil engineering) | list.csv | EMI's field is checked before ranking; no cut |
| L8 | Elektrotechnik BA counted as new although OTH runs Elektro- und Informationstechnik BA; the cross-check had a rule for this, route A did not | screen of Step 3 | same-subject rule (S1) |
| L9 | The expected 77 students are the top of the range: full growth to 2032, although the last value forecast better than the trend in our own test | backtest, MASE | half the trend is the main value, none and full are the range |
| L10 | Four candidates were not checked by module (best-case test) | criteria_route_a_total.md | the walk (S5) replaces the best-case test |
| L11 | The minimum of 20 first-years removed nobody and is our own number | list.csv | removed; students are ranked anyway |
| L12 | Points from 1 to 5 change when a weak programme joins or leaves the group | min-max among passers | scaled over the whole list before the module check; ranks as a check |

Cannot be repaired with public data, stated as limits: students per single programme are estimated from subject averages
(all computing programmes share one average); jobs are forecast by occupation, not by degree; no person checked the AI
readers' marks; the rules were changed several times after results were seen.

## Rules

| No. | Rule |
|---|---|
| S1 New | Not at OTH: the content screen of Step 3 as before, and the main title does not name the same subject as an OTH programme of the same level |
| S2 EMI's field | A reader's mark "yes" or "partly" from the titles: electrical engineering, computing, or media technology and media design. Business, natural sciences, mechanical and civil engineering, arts and social science: no. Marks: earlier ones kept, 124 new ones in `docs/simple_marks.csv` by one AI reader |
| S3 Students (60 %) | Students new to OTH in 2032, German plus international, one estimate for all steps: today's model value, grown by half the German and half the international trend of the subject in Bavaria (each capped at 10 % a year) |
| S4 Jobs (40 %) | Change of labour demand 2023 to 2035 (BIBB-IAB), occupations by `docs/joint_occupations_rule.md`; new kinds in `docs/simple_occupations.csv` |
| S5 Walk | All kinds that pass S1 and S2 are ordered by S3 and S4. From the top down each gets the feasibility test until three pass. No public handbook: recorded and skipped |
| S6 Feasible | On every handbook: 40-80 % taught by courses offered today, at most 45 credits of new staff, no new lab. One test, passed or not; no points |

Weights: the former .30 and .20 of students and jobs, scaled to 100 %. Points: 1 (lowest) to 5 (highest) over the list
of S1 and S2.

**Robustness**, one change at a time: students' weight from 40 % to 80 %; no trend; full trend; German students only;
ranks instead of points; job history instead of the forecast; the strict marking; no new staff at all. Reported: who is
first each time. The recommendation is called clear if the same programme is first in at least 80 % of the changes.

**Done when:** every kind of the list has a value or a stated gap; every kind above the third passer has a feasibility
result or a recorded reason; the old and the new result are compared.
