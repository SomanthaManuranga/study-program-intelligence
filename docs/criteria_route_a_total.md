# Route A with international students from Step 1: rules

Written before the run. Reason (Soma, 20 Dec 2026): the target group is German and international students (scope 4), but
the screen and the first score of route A counted German students only; international students came in only at the
student estimate.

Known before the rule was written: a quick test (international first-years added to the first score, German trend kept)
moved Technische Informatik BA from place 33 to 16 and Informatik BA from 25 to 14; with both in the list Technische
Informatik BA led (4.32 against 4.05 for IT-Sicherheit BA). The rule is the same for every programme.

| No. | Rule |
|---|---|
| T1 | Student numbers in Step 1 are German plus international, in Bavaria: the trend 2019 to 2024 (master: graduates to 2025), its validation, the drop below -3 % a year, the first-years and the students new to OTH. First-years = German first-years of the model / (1 - f), f = international share of the subject pool in Bavaria (J3 with k = 1) |
| T2 | Everything else in Step 1 is unchanged: kinds, at OTH, teacher training, EMI-field score, job ads, competition, weights, the first 20, EMI's field by a reader's mark, at least 20 first-years |
| T3 | A kind without a field mark is marked by the existing marking rule |
| T4 | A programme already checked module by module in the joint analysis keeps those marks (same key as `joint.walk`). A new one is checked with the same reader rules and up to two public handbooks; without a usable public handbook it leaves the list |
| T5 | Tests, student estimate, job forecast, scores, weights and robustness are those of version 2 (`joint.frame2`), run on this list |
| T6 | The result is reported whichever programme comes first; no second change of rules |

Done when: the first score with German numbers reproduces the stored order exactly; every nominee is checked or has a
recorded reason; the decision is run with the unchanged version 2 code.
