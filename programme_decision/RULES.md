# Rules of the programme decision

Written and committed before any new number was calculated. Soma approved this plan on 26 December 2026.

**Question:** which new full-time programme brings the most students to OTH, fits EMI's existing resources and leads to
good jobs in the future?

**What was known before (so this is not a blind test):** the result of the last analysis (IT-Sicherheit BA first, first in
85 % of its 320 combinations, 65 % with student errors of 25 %); the job values of the 2024 forecast; that the minimum of 20
students removes none of the 12 programmes with the old student numbers; and one sentence of the new forecast: employers
search longest for "Informatik" and shortest for "software development". The other new job numbers were hidden when the file
was checked. Not known: the new job scores, the new number of international students, and the new ranking.

## 1. Search (reused, not run again)

19,872 study offers in Germany, 14,902 of them full-time. A language model (`intfloat/multilingual-e5-base`) groups offers
with similar content into 824 kinds. 66 kinds (a bachelor and a master count separately) are new to OTH and belong to EMI's
field. The groups are used to find programmes and their competitors. They do not choose the winner.

## 2. Four rules (yes or no)

| No. | Rule | Source |
|---|---|---|
| 1 | New to OTH, and in EMI's field | task |
| 2 | EMI already teaches 40 to 80 % of it, by the two timetables, on every handbook that was read | supervisor |
| 3 | At most one new professor (45 credits a year), and no laboratory EMI lacks | supervisor allows new staff; the limit is ours; existing laboratories only |
| 4 | At least 20 students new to OTH in 2032, German and international together | ours |

The course comparisons are reused (26 programmes). A kind that was not compared gets no place.

## 3. Two scores (1 to 5 points)

Points: the lowest value of the 66 kinds gets 1, the highest gets 5.

### Students new to OTH in 2032 (50 %)

German and international students are estimated separately from the start and then added.

- **German students** (unchanged): first-years of the programme's subjects in Bavaria per Bavarian programme, adjusted by a
  distance model with Bavarian school leavers and nearby competitors.
- **International students** (new): they are not tied to a region, so no distance is used.
  International first-years of the subjects in all of Germany, divided by all bachelor and master programmes of these
  subjects in Germany (both, because people who come to Germany for a master are first-years too), times OTH's attraction.
  **Attraction** = foreign students per programme at the Amberg campus / foreign students per programme in Germany
  (winter semester 2024/25).
- Both: minus the share who would choose another OTH programme anyway; half of the yearly trend 2019 to 2024 is continued
  to 2032 (Bavaria for German, Germany for international students), each at most 10 % a year.

### Future jobs (50 %)

Source: BIBB-IAB forecast, ninth wave (2026), occupation groups with three digits. The link from programmes to occupations is
unchanged (`docs/simple_occupations.csv`, made before any job number was read).

- **Growth (half of the job score):** change in the number of jobs from 2025 to 2035.
- **Hard to hire (other half):** days employers will need to fill a job in 2035. A long search means good chances for graduates.

Each half gets its own points; the job score is their average.

## 4. Four tests

| Test | Settings |
|---|---|
| 1 Weights (students / jobs) | 30/70, 40/60, **50/50**, 60/40, 70/30 |
| 2 Students | no trend, full trend, German students only, half of the internationals, internationals as in Weiden, internationals as in the last analysis; and random errors of 25, 50 and 100 % |
| 3 Rules | overlap 30-80, 40-70, 40-90, 50-80 %; no new staff, half a professor, two professors; missing laboratory allowed; at least 15, 25, 30 students; strict comparison; all handbook courses |
| 4 Jobs | growth only; hard to hire only; AI case A: no growth of software development; AI case B: software development falls by 20 %; AI case C: no growth of any IT occupation |

In the AI cases the affected occupations also become as easy to fill as the average job.

**All combinations of our own choices:** 5 weights x 7 student settings x 5 job settings (main, growth only, hard to hire
only, AI case B, AI case C) x strict or normal comparison x 2 ways to weigh credits x 2 ways to choose electives = 1,400.
The four rules stay as they are.

**Random errors:** 10,000 draws. Every programme gets its own error on the student number (90 % of the errors within a
factor of 1.25, 1.5 or 2), on the job growth (3 points) and on the search time (5 days); the weight of the students is
drawn between 30 and 70 % and the share of the trend between none and full.

## 5. Decision

- **Clear winner:** first in the main ranking, first in at least 80 % of the 1,400 combinations, and first in at least 80 % of
  the draws with student errors of 25 %.
- **Leading candidate:** first in the main ranking and most often first in both tests, but below 80 % in at least one.
- **No clear winner:** otherwise. The shortlist is every programme that is first in the main ranking or in at least 10 % of
  the combinations or of the draws.

**Programmes that were not compared:** a kind that keeps rule 4 and scores above the first place must be compared course by
course before the result is final (public handbook, universities of applied sciences first, nearest first, at most 5 tries).
The same holds for "User Experience / Human-Computer Interaction" BA, which the first grouping missed: it is scored as a best
case, and compared only if that score is above the first place. Combinations in which a not compared kind stands above the
first are counted and reported.

## 6. After the run

The run is done once. After it no rule, weight or limit changes. Only an error may be corrected, with an entry in
`docs/decision_log.md`. Changed marks in `docs/final_person_check.csv` lead to one rerun of the same code.

## 7. Change after the first version, and the last run

Written and committed on 26 December 2026, after the result of the first version was known and before the last run.

**Change (Soma):** "hard to hire" (days to fill a job) is removed. The job score is the job growth from 2025 to 2035 only.
Reason: the analysis should stay simple, and the number describes a whole occupation group, not the graduates of a programme.
This breaks section 6 ("no rule changes after the run"), so both results are reported. The first version stays in
`results/first_version/`.

**Known before this run:** with job growth only and 50/50, Informatik BA is first (3.72), Business Analytics & AI MA second
(3.56), IT-Sicherheit BA on place 6 (3.24). Not known: the combinations, the random errors and the decision word.

**What follows from the change:** the tests "growth only" and "hard to hire only" disappear. Combinations: 5 weights x 7 student
settings x 3 job settings (main, AI case B, AI case C) x 2 comparisons x 2 x 2 = **840**. Random errors have no error on the search time.
Everything else stays, also the decision rule in section 5.

**Health check of the whole analysis** (code `health.py`). It reports; it does not change the ranking. An error that it finds is
corrected and logged.

| No. | Question | Good if |
|---|---|---|
| H1 | Are the search data sound? | no double offers; none of the programmes that keep the rules is in OTH's own list |
| H2 | Are the student numbers of a realistic size? | the same estimate for programmes OTH already has, or OTH's official average per programme, is within a factor of 2 |
| H3 | Are the course comparisons sound? | every EMI course that is cited is in a timetable; shares calculated a second way agree within 1 point |
| H4 | Are the job numbers right? | growth calculated again from the forecast tables agrees within 0.1 points |
| H5 | Does the way of giving points decide the winner? | the first stays first with points over the kept programmes only, with ranks and with standard scores |
| H6 | Does one handbook decide the winner? | the first keeps all rules when any one of its handbooks is left out |
| H7 | Can the result be repeated? | a second run gives the same files |
| H8 | Does the version of the forecast decide the winner? | the first stays first with the forecast of 2024 |

After this run the analysis is closed. Only an error or changed marks of the person check lead to another run.
