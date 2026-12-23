# Final analysis: rules

Written before the run (Soma, 23 Dec 2026: "make a meaningful analysis and finish this whole analysis"). The method of
`docs/criteria_simple_v2.md` stays unchanged: fixed rules, two ranking criteria, five robustness tables, 320
combinations. No criterion is added. This step closes the open gaps, runs everything once, and then the rules are
closed. Whatever comes first is reported.

**Known beforehand:** the result of version 2 (IT-Sicherheit BA 3.89, first in 96.6 % of the combinations). Not known:
the grouping of the second language model, the six new handbooks, and the result of the student simulation.

## F1 Does the result depend on the language model?

The grouping used `intfloat/multilingual-e5-base` on 14,902 full-time offers. It is repeated with
`sentence-transformers/paraphrase-multilingual-mpnet-base-v2` on the same texts with the same settings and the same
selection rule (`configs/funnel.yaml`, discovery).

| Measure | Rule |
|---|---|
| Kind found again | its offers (same level) and the best matching new group share at least half of their union (Jaccard >= 0.5) |
| Effect on the ranking | the student estimate of every programme that keeps the fixed rules is computed again from the offers of its best matching new group; jobs and the course comparison do not depend on the grouping |
| Missed programmes | new groups of at least 2 universities whose offers mostly carry EMI subjects and lie mostly outside the 175 kinds are listed and read |

Passed when IT-Sicherheit BA is still first with the new student estimates. The share of kinds found again is reported
without a bar.

## F2 Gaps in the course comparison

By the fixed order of references (title names the subject, full-time, university of applied sciences before university,
nearest first, at most 5 tries):

- second handbook for the two programmes of the first five places that have only one: Embedded Systems BA, Visual
  Computing MA;
- first handbook for every unchecked kind that scores above the sixth place (Wirtschaftsinformatik MA, Umweltinformatik
  BA, Bioinformatik BA) or stands above the first in one of the 320 combinations (Film BA).

Marks by the written marking rules, one AI reader, only courses in the timetables. A kind without a usable public
handbook is recorded and stays "not compared".

## F3 Uncertain student numbers, all programmes at once

10,000 draws. In each draw every kind gets its own error on the student number (log-normal, independent), its own error
on the job growth (normal, 90 % within 3 percentage points), one share of the trend for all (uniform, none to full) and one
weight of the students (uniform, 40 to 80 %). A common error of all programmes does not change the order and is left out.
The size of the student error is not known, so four sizes are shown: 90 % of the errors within a factor of 1.25, 1.5, 2
and 3. The point scale is that of the main result. Reported: how often each programme is first. No bar; the size at which
IT-Sicherheit BA falls below 80 % and below 50 % is stated.

## F4 Check by a person

A table of the course rows that decide the result, with the module, its content in English, the mark and the reason, for
Soma and the second team member to tick. The analysis is finished without the ticks; the report says whether they were
made. A changed mark leads to one rerun of the same code.

## F5 Final run

All tables again with F2 included. Outputs in `results/final/`, all numbers for the report in
`results/final/numbers.json`. After this run no rule, weight or limit is changed; only an error may be corrected, with
an entry in the decision log.

**Recommendation rule (unchanged):** the first programme is recommended when it is first in at least 80 % of the 320
combinations; otherwise a shortlist is reported.
