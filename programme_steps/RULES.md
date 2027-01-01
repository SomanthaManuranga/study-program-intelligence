# Rules of the programme steps

A simpler version of `programme_decision/`, built in six steps. After each step the result is shown, and the next step
starts only after a yes from Soma. `programme_decision/` stays as it is: it is the closed earlier version.

**Question:** which new full-time programme should OTH Amberg-Weiden (faculty EMI) start now, so that it brings enough new
students and its graduates find good jobs in the future?

## 1. This is not a blind test

These things were known before the rules were written:

- `programme_decision/` put Informatik BA first (3.72), without a clear winner. Older analyses in this project had other
  first places (IT-Sicherheit BA, Embedded Systems BA, Technische Informatik BA).
- A quick calculation with today's students and weights 50/50, over programmes that were already compared by module:

| Programme | Score | Students new to OTH today |
|---|---|---|
| Informatik BA | 3.48 | 24 |
| Technische Informatik BA | 3.24 | 26 |
| Business Analytics & AI MA | 3.24 | 29 |
| Embedded Systems BA | 3.22 | 28 |
| Film BA | 3.09 | 52 |
| Visual Computing MA | 3.08 | 25 |
| Data Science BA | 3.03 | 23 |
| IT-Sicherheit BA | 2.92 | 32 |

- Film BA would be first with the weights 60/40 and 70/30, although its jobs shrink by 1.7 %. Embedded Systems MA falls just
  below 20 students. So a "clear winner" is already unlikely.
- 29 of the 66 kinds have been compared by module.
- The number of groups (824), of kinds after step 2 (66) and the weak points of the grouping were known too.

Not known: how many of the 66 kinds have at least 20 students today, and what the second reading of the marks changes.

## 2. Four rules (yes or no)

| No. | Rule |
|---|---|
| 1 | New to OTH, and in EMI's field |
| 2 | EMI already teaches 40 to 80 % of it, judged by the two timetables (the handbooks alone are not up to date) |
| 3 | At most one new professor (45 credits a year), and no laboratory EMI lacks |
| 4 | At least 20 students new to OTH today (data of 2024, the last normal year), German and international counted together from the start |

## 3. Two scores (1 to 5 points)

The lowest value of the kinds left after step 2 gets 1 point, the highest gets 5. (66 kinds were expected; 60 were left, 62
after the changes in section 8.)

| Score | Weight in the main table |
|---|---|
| Students new to OTH today | 50 % |
| Job growth from 2025 to 2035 | 50 % |

## 4. Six steps

1. Group all programmes in Germany by content.
2. Keep what is new to OTH and in EMI's field. Show what was removed and why.
3. Count today's students, German and international. Keep kinds with at least 20.
4. Compare the modules with EMI's timetables: overlap, new staff, laboratories. A second, independent reading of the existing
   marks is made for the eight programmes in section 1. Soma and Poovallal decide the rows where the two readings differ. A kind
   that was not compared, has at least 20 students and could come first is shown to Soma.
5. Add the job growth to 2035.
6. Ranking: five separate tables with the weights students/jobs 30/70, 40/60, **50/50**, 60/40 and 70/30, each with student points,
   job points, total and place, and a short summary of who is first in each. The 50/50 table gives the first place. First in all
   five tables = "clear winner". Otherwise "leading option", and we say which weights change the result.

**Left out on purpose:** student numbers for 2032 and any student trend, jobs in 2045, days to fill a job, a top-20 cut with a
first score, and a rule that jobs must not decline.

## 5. Honesty rules

- The exact rule of a step is written here and committed before its result is looked at.
- Something is changed only if it is wrong or unclear, never because of which programme wins.
- Every change and its reason go into `docs/decision_log.md`.
- A mark made by an AI reader is called an AI mark. It is never recorded as a check by a person.

## 6. Exact rule of step 1

**Reused:** the grouping of 14 November 2026 (`funnel_types.py`; `data/interim/funnel2_offer_types.csv` and `funnel2_types.csv`).
The language model is not run again, unless a real error is found.

**Counted again** by `programme_steps/step1.py`, from the saved replies of the study catalogue (19 October 2026):

| Count | Meaning |
|---|---|
| Entries in the catalogue | different entry numbers in the saved replies |
| All offers | bachelor and master in Germany; the same university, title and degree count once, and the full-time variant is kept |
| Full-time offers | of these, the study form is "Vollzeitstudium" |
| Groups | groups of full-time offers with similar content, each at two or more universities. A bachelor and a master can be in the same group; they are separated in step 2 |
| Offers without a group | full-time offers that fit no group |

**Step 1 is good if:**

| No. | Check | Target |
|---|---|---|
| A | The offers counted again are the offers in the group file | the same entry numbers, 19,872 and 14,902 |
| B | No offer is counted twice | 0 double entry numbers; 0 times the same university, title and degree |
| C | The groups agree in both files | 824 in both, the same size for each group, each full-time offer in at most one group |
| D | The files are unchanged since the grouping was made | the same file fingerprints as in `funnel2_step2.json` |

If a check fails, the difference is explained before step 2. Also reported, without a target:

- **Possible hidden doubles:** the same university, level and title after degree words, upper and lower case are removed. They are
  counted and not removed.
- **Split kinds:** how many groups hold full-time offers whose title without degree words is exactly "Informatik" or "Computer Science".

**Examples:** an AI reader judged 273 groups by their titles (`docs/funnel_type_coherence.csv`). Shown are the three largest good
groups and the three largest mixed groups, each with the five titles closest to its centre and the two farthest away. Added are the
three largest groups of the split check, because they matter for EMI.

## 7. Exact rule of step 2

**Known before this rule was written:** the 1,285 cases, the 66 kinds and their names, and how many cases each earlier filter
removed. Not known: how many of the 66 kinds two universities offer full-time, and what the readings below find.

**Reused** from the earlier analyses: the computer filters (`data/interim/funnel2_screen.csv`), the joining of groups with the same
main title (`funnel4_units.csv`), the AI marks of the groups (`docs/funnel_type_coherence.csv`) and the AI marks for EMI's field and
for the same subject at OTH (`docs/simple_marks.csv`).

A **case** is one group at one level (bachelor or master) that at least two universities offer. A **kind** is one or more cases
of the same level that are joined because they are the same subject. A case leaves at the first of these points that applies:

| No. | Point | A case or kind leaves if |
|---|---|---|
| 1 | Teacher training | at least half of its programmes are for school teachers; a faculty cannot start one alone |
| 2 | Far from EMI, by computer | its titles and topics are not similar to the module titles of EMI (a generous limit: it kept 95 % of the cases marked as EMI's field) |
| 3 | Already at OTH, by computer | an OTH programme of this level is in the group or as close to its centre as a typical member; or the case has the same main title as such a case |
| 4 | Mixed group | an AI reader found that fewer than 80 % of 10 titles are the same kind of programme |
| - | Joining | the cases that are left are joined to kinds |
| 5 | Not EMI's field, by reading | the AI mark is "no" (EMI's field: electrical engineering, computing, media technology and media design) |
| 6 | Same subject at OTH, by reading | an OTH programme of the same level has the same subject |
| 7 | Not full-time | fewer than two universities offer it full-time at this level |

Points 1 to 6 are the earlier ones. **Two changes:** the old filter "student numbers fall by more than 3 % a year" is gone, because
trends are left out. Point 7 is new, because the question is about full-time programmes and the cases were counted with all
study forms.

**Checks**

| No. | Check | Target |
|---|---|---|
| A | The cases are counted again from the programme file | 1,285 |
| B | Every case leaves at one point or belongs to one kind | the numbers add up |
| C | The list without the old trend filter is the same as with it | no difference |
| D | No OTH programme of the same level is in a group of a kind that is left | 0 |

**Readings by AI (Claude).** They are not blind, because the kinds and earlier results are known. They report; they do not
change the list. If one finds an error, Soma decides.

| No. | What is read | Question |
|---|---|---|
| R1 | all titles of the full-time programmes of every kind that is left | do at least 80 % of the programmes belong to the kind? |
| R2 | all programmes of OTH, next to the list | does OTH already offer the same subject at this level? |
| R3 | the mixed groups that left at point 4 | is there a subject in EMI's field, offered full-time by at least two universities, that is missing in the list and not at OTH? |
| R4 | the cases that left only at point 2 and have a word of EMI's field in their main title | the same question |
| R5 | programmes with the same main title as a kind that is left, but in another group | how many are there, and where? Informatik is shown apart |

Words for R4: informati, computer, software, data, daten, cyber, elektro, electr, medien, media, robot, automati, mechatron,
intelligen, digital.

## 8. Exact rule of step 3

**Two parts of the calculation were corrected after the first run: the place (b) and the students who would come to OTH anyway (d). The rule that
counts is in section 10.**

### Changes to the list before step 3 (decided by Soma)

The list goes from 60 to 62 kinds. The changes were decided before the student numbers of step 3 were looked at.

| Change | Kinds | Reason |
|---|---|---|
| Three added | Technische Informatik MA, Bioinformatik MA, Kommunikationsdesign MA | they left step 2 only because their group was mixed or a hair below the computer limit (0.427 against 0.428) |
| Two joined to one | Elektrotechnik MA (16 programmes) and Elektro- und Informationstechnik MA (53) | the same subject under two names |

**The added kinds are defined by title**, because their groups are mixed or split: all master programmes in Germany whose title has

| Kind | Words in the title |
|---|---|
| Technische Informatik MA | starts with "Technische Informatik" or "Computer Engineering", or names Technische Informatik after a slash or after "Fachrichtung" |
| Bioinformatik MA | a word that starts with "Bioinformati" |
| Kommunikationsdesign MA | "Kommunikationsdesign", "Visuelle Kommunikation" or "Communication Design" |

Teacher training does not count. The centre of such a kind is the average of its full-time programmes, and its radius holds 90 % of
them, as for the groups.

**A mark "close to an OTH programme"** (`step3_list.csv`) comes from reading the OTH website and the catalogue (AI reading, 31 December
2026). It is a warning and removes nothing.

### Known before this rule was written

The numbers of the 60 kinds were calculated in the earlier version and are stored in `programme_decision/results/ranking.csv`. Known to
the writer of this rule are the eight values in section 1, and that a few masters (Robotik, Microelectronics, AI Engineering of Autonomous
Systems, Embedded Systems) are near 20. Not known: the values of the three added kinds and of the joined kind, and how many kinds are left.

### The calculation

It is the one of `programme_decision/` with the setting "no trend". For every kind:

| No. | Part | How |
|---|---|---|
| a | German students per programme | German beginners of its subjects in Bavaria, divided by the Bavarian programmes of these subjects |
| b | Place | times a factor for Amberg-Weiden: how many people live near, and how near the other universities with a similar programme are |
| c | International students per programme | foreign beginners of its subjects in all of Germany, divided by the programmes of these subjects in Germany, times a factor for the campus Amberg (its foreign students per programme against the German average) |
| d | New to OTH | (a x b + c) without the share that would come from the closest OTH programme |

**Year of the data:** beginners of winter semester 2024/25, the last normal year. Winter 2025/26 is already in the same table, but one school class was missing:
the Gymnasium in Bavaria went back from 8 to 9 years, so almost no class finished in 2025. (Corrected: this line said that 2024/25 is the
newest data. That was not exact. The year and all numbers stay.)

The statistics count beginners only once in a student's life, so for a master the
German number is half of the German graduates of the subject in 2025 (assumption: every second one goes on to a master).

**Full-time:** the official tables (Destatis 21311 and 21321) do not separate full-time from part-time students. So students and
programmes are both counted with all study forms, and the result is an average over both. This is a limit.

### The decision

A kind stays if its number of students new to OTH is at least **20.0**, not rounded. German and international students are added first.

Because the numbers are rough, every kind also gets one of four words. They are information; only the 20 decides.

| Word | Students new to OTH |
|---|---|
| clearly above | 25 or more |
| just above | 20 to 25 |
| just below | 16 to 20 |
| clearly below | under 16 |

**Flags, also only information:** "mixed" (reading R1 of step 2); "close to an OTH programme"; "thin data" (fewer than two Bavarian
programmes in its subjects, or at most one Bavarian place with a similar programme).

### Checks

| No. | Check | Target |
|---|---|---|
| A | The numbers of the 58 unchanged kinds are the ones of the earlier version | difference at most 0.05 students |
| B | Every kind has a German and an international number above 0 | 62 of 62 |
| C | Kinds that stay and kinds that leave add up | 62 |
| D | No OTH programme of the same level is in one of the four changed kinds | 0 |
| E | Realistic size: our median for a kind that stays against OTH's official average per programme in Amberg | within a factor of 2, German and international |

**Also reported:** how many kinds would stay if the German numbers were 1.6 times too high, which is what the earlier check found.

## 9. Extra test of step 3: all related OTH programmes

**Why:** step 3 counts only the **one** closest OTH programme as a source of students who would come to OTH anyway. OTH can have several
related programmes. Soma asked for a test with all of them, for all 62 kinds.

**Known before this rule was written:** Informatik BA, tried by hand with four related OTH programmes picked by reading, falls from 23.6 to
19.4 (one place per city) or 17.2 (each programme counted on its own). This is why the test is made. For the other 61 kinds only the list of
related programmes was seen, no student number.

**Related** is an OTH programme of the same level that

- is the closest one by its text (as in step 3), or
- has a main subject of the kind. A main subject is an official subject of the study catalogue that at least half of the kind's
  programmes have.

The rule is the same for all kinds. Nothing is picked by hand.

**Three versions.** The rest of the calculation is the one of section 8.

| Version | What counts |
|---|---|
| A (main) | all related OTH programmes, as one place per city with half the pull. Other universities are also counted once per city |
| B (strictest) | every related OTH programme on its own with half the pull |
| C (both sides) | as A, and the related programmes of the other universities also count, once per university and city with half the pull. In A and B only OTH's related programmes count, which is stricter for OTH than for the others |

**What happens with the result:** the rule of step 3 and the list of kinds that stay are not changed by this test. A kind that stays in step 3
and falls below 20.0 in version A gets the flag "below 20 with all related OTH programmes". Soma then decides if version A becomes the rule. If
so, it becomes the rule for all 62 kinds.

| No. | Check | Target |
|---|---|---|
| A | With only the closest programme the code gives the numbers of step 3 | difference at most 0.001 students, 62 of 62 |
| B | Version A is never higher than step 3, and version B never higher than version A | 62 of 62 |
| C | Every kind has at least one related OTH programme, and the closest one is among them | 62 of 62 |

### Decision after the test (Soma), replaced by section 10

The list stays at 31 kinds, with the student numbers of step 3. The four kinds that fall below 20.0 in version A carry a **warning**:
Informatik BA, Data Science BA, Computational Engineering BA and Smart Systems BA.

In step 6 the ranking is shown with the four kinds and without them. The points of the others are the same in both, because the points are
scaled over the 62 kinds. If one of the four is first, the result says that its student number is uncertain, and it names the first kind
without the four.

Known when this was decided: the result of the test, and that Informatik BA was first in the earlier version. The decision helps
Informatik BA. The report has to say so if it comes first.

## 10. Corrected rule of step 3 (this one counts)

**One number was corrected later, only for masters: section 11.**

Section 8 stays as it is, except for two parts. Soma decided both changes before the new numbers were calculated.

| Part | First run | Now |
|---|---|---|
| b Place | a new bachelor is in Amberg or in Weiden, whichever is nearer | only in **Amberg**, as for a master |
| d New to OTH | without the share of the **one** closest OTH programme | without the share of **all related** OTH programmes (version A of section 9) |

**Why the place changes.** The old setting was wrong. EMI teaches in Amberg: all 12 EMI programmes in the study catalogue are there, and a
programme that shares 40 to 80 % of its lectures with EMI has to be where these lectures are. The setting was copied from the first analysis, which
looked at OTH as a whole. No other reason is written down. OTH's existing programmes keep their own city: a programme in Weiden still counts in Weiden.

**Why all related programmes count.** The goal is students who do not come from OTH's programmes, not only from one of them. With Amberg alone,
the closest programme of Informatik BA is in Weiden, so only 4 % of its students would count as coming to OTH anyway, although OTH has Künstliche
Intelligenz, Industrie-4.0-Informatik and Medieninformatik in Amberg.

**Known before this rule was written**

- only Amberg, but still only the closest OTH programme: 28 kinds stay. Data Science BA (19.5), Computational Engineering BA (19.3) and Robotik und
  Automatisierung BA (18.1) leave, Informatik BA has 21.6
- both cities, but all related OTH programmes (section 9): 27 kinds stay, Informatik BA has 19.4
- so it is expected that Informatik BA leaves and that about 26 kinds stay

Not known: the numbers with both changes together.

**The decision** is the one of section 8: at least 20.0, not rounded. The warnings of section 9 are gone. A kind stays or leaves, and step 6 shows one
ranking.

**Step 3 is closed after this run.** An error in the calculation would be corrected, but the rule is not changed again, whatever the result is.

| No. | Check | Target |
|---|---|---|
| A | With the settings of the first run, the new code gives the numbers of the first run and of the three versions of section 9 | difference at most 0.001 students, 4 x 62 numbers |
| B | The distance model is written again for this run. The old function gives the same numbers | difference at most 0.001 students, 62 of 62 |
| C | For a master only part d changes, so its number is the one of version A in section 9 | difference at most 0.001 students, 37 of 37 |
| D | Every kind has a German and an international number above 0, and the kinds that stay and leave add up | 62 of 62 |
| E | Realistic size, as in section 8 | within a factor of 2, German and international |
| F | No OTH programme of the same level is in one of the four changed kinds | 0 |

**What if an assumption is different?** One assumption is changed at a time, and everything else stays. This is information for the reader. It does
not change the list.

| Assumption | Rule | Tried instead |
|---|---|---|
| Place of the new programme | Amberg | Amberg or Weiden, whichever is nearer |
| OTH programmes that count | all related ones, one place per city | only the closest; each one on its own; the related ones of the other universities too |
| Pull of a related OTH programme | half of a new programme | a quarter; the same |
| Strength of the distance | 1.6 | 1.3; 1.95 (both still fit the real student data) |
| Shortest distance | 5 km | 2 km; 10 km |
| Region of the German students | Bavaria | Germany |
| German graduates who start a master | 50 % | 30 %; 70 % |
| International students per programme | as at the campus Amberg | as in Germany on average |
| German numbers | as calculated | 1.6 times lower |
| Limit | 20 | 15; 25 |

### Added after the run: one open point (the calculation was not changed)

Section 8 says for a master: half of the German graduates of the subject, because every second one goes on to a master. This was not exact. The
official table counts **all** final exams, also those of people who have just finished a master or a doctorate. Official Bavarian numbers point to about 40
people for every 100 final exams in the technical subjects, not 50, and to fewer in business, science and design (STEP3.md, "Masters"). With 40 for every
master, three masters more would leave. (Corrected: the first version of this note said about 30; the reason is in the decision log.)

Soma decides before step 4 if this is corrected. If yes, the new rule is written and committed before the new run.
**Soma decided: it is corrected. The rule is in section 11.**

## 11. Corrected number for masters

Soma decided this after the result of section 10 was known. It changes **one** number: how many Germans start a master. Everything else in section 10
stays, also the list of 62, the limit of 20 and the international number.

**What was wrong.** For every 100 German final exams we counted 50 people who start a master, in every subject. This was our own guess. The table counts
all final exams, also those of people who have just finished a master or a doctorate. And the subjects are very different.

**The new number.** Every official subject gets its own number, from the official exam report for Bavaria (exam year 2024). "Later exams" are the exams
after a first degree: master exams and doctorates, German and foreign.

| No. | What we do | Informatik | Wirtschaftsinformatik |
|---|---|---|---|
| 1 | Later exams per 100 exams in the subject (table 5 of the report) | 2,210 of 4,075 = 54.2 | 460 of 1,613 = 28.5 |
| 2 | We need only German master exams. For a whole subject group the report shows both numbers (table 3). In the technical subjects 47.8 of 100 exams are later exams, and 36.7 of 100 German exams are master exams. 36.7 is 77 % of 47.8, so we take 77 % | 54.2 x 0.77 = 41.7 | 28.5 x 0.77 = 21.9 |
| 3 | About 7 of 100 people stop a master, so more people start than finish: divided by 0.93 | **44.8** | **23.6** |

After that as before: German final exams of the subject in Bavaria (2025) x this number / 100, divided by the Bavarian master programmes of the subject.

| Subject group | Later exams per 100 exams | German master exams per 100 German exams | Part we take |
|---|---|---|---|
| Technical subjects with Informatik | 47.8 | 36.7 | 77 % |
| Business, law, social sciences | 35.8 | 28.8 | 80 % |
| Mathematics and science | 50.7 | 30.7 | 60 % |
| Art and design | 13.6 | 11.8 | 87 % |
| Humanities | 30.6 | 16.2 | 53 % |

- **Art and design:** only the universities of applied sciences are used. At the art and music colleges most exams are artistic degrees, and the report
  does not divide them into bachelor and master.
- **No number in the report** (three small subjects): the subject gets the number of its group.
- **Sources:** Bavarian statistics office, report B3320C 202400, tables 3 and 5; the 7 %: Wissenschaft weltoffen 2026, page 52 (people who stop in the first
  four semesters). The numbers are in [step3_exams_subjects.csv](step3_exams_subjects.csv) and [step3_exams_groups.csv](step3_exams_groups.csv). Which
  subject belongs to which group is from the official list of the Federal Statistical Office.

**Why one number per subject, and not per subject group.** The idea that Soma agreed to was one number for each subject group. While this rule was written, this
turned out to be not exact enough. In Wirtschaftsinformatik at most 33 of 100 German exams can be master exams (460 later exams, 1,393 German exams), but the
number of its group is 37. The report has a table for every subject, so we use it.

**Known before this rule was written**

- with 40 for every master, 23 kinds stay; Medienmanagement MA, Business Analytics & Data Science MA and Computational Science MA leave
- the new numbers of the official subjects. With 50, Grafikdesign had 101 Germans per Bavarian master programme and Neue Medien 133; with the new numbers
  both have about 32. Wirtschaftsinformatik, Medientechnik and Mathematik also lose much. Wirtschaftswissenschaften, Technische Informatik and
  communication technology win a little. So masters can leave, and masters can also come in.
- a harder way to separate German and foreign master exams gives nearly the same numbers in the big subjects (Informatik 42 and 42,
  Wirtschaftsinformatik 22 and 22, Betriebswirtschaft 33 and 34). In small subjects with few Germans it differs more (Medizinische Informatik 39
  and 31)

Not known: the number of any kind with this rule.

**The decision** is the same: at least 20.0, not rounded. No bachelor can change.

**Step 3 is closed after this run**, as in section 10. This correction is the exception that section 10 allows: the old number was an error.

| No. | Check | Target |
|---|---|---|
| A | With the old number (50 for every subject), the new code gives the numbers of section 10, of the first run and of the versions of section 9 | difference at most 0.001 students, 5 x 62 numbers |
| B | The old distance function gives the same numbers | difference at most 0.001 students, 62 of 62 |
| C | No bachelor changes | difference at most 0.001 students, 25 of 25 |
| D | Every kind has a German and an international number above 0, and the kinds that stay and leave add up | 62 of 62 |
| E | Realistic size, as in section 8 | within a factor of 2, German and international |
| F | No OTH programme of the same level is in one of the four changed kinds | 0 |
| G | The two official sources agree: exams per subject in the report and in the table of the Federal Statistical Office, 2024 | difference 0, every subject with a number |

**What if** (information only, as in section 10; the two lines "30 %" and "70 %" are replaced):

| Assumption | Rule | Tried instead |
|---|---|---|
| Germans who start a master, per 100 German final exams | own number for every subject | 50 for every subject (the old rule); one number for every subject group; 20 of 100 people stop a master instead of 7 |

## 12. Exact rule of step 4

**Known before this rule was written**

- The result of the earlier comparison for 16 of the 20 programmes (`programme_decision/results/ranking.csv`): 10 keep the rules, 6 do not.
- Who read the courses before: in five programmes every course already had two AI readers, and a third where the two differed (IT-Sicherheit BA,
  Technische Informatik BA, Systems Engineering BA, Medien und Kommunikation BA, Business Analytics & Data Science BA). In the other eleven there was one reader.

Not known: any number of the four programmes that were never compared, and any answer of the new reading.

**Changed with Soma's yes, before the work:** the four programmes that were never compared are compared now, not only if one could come first. And the second
reading is made for all 20 programmes, not only for six, so that the same rule counts for everybody.

### What is compared

EMI's courses with the **module handbook** of a real programme of the same kind at another German university. 21 handbooks of 16 programmes were read before.
The four missing programmes get one handbook each: Online-Medien BA, Medienmanagement BA, Elektrische Energiesysteme BA, Elektromobilität BA.

**Which handbook:** the full-time programmes of the kind whose title was not marked as another subject in step 2, at universities of applied sciences before
universities, the nearest to Amberg first, one per university. The order is fixed in [step4_order.csv](results/step4_order.csv). At most five are tried, and the first
usable one is taken. Usable means: public, allowed by the site's robots.txt, the current official handbook, and at least 80 % of the credits are described. If
none is usable, the programme stays "not compared", and Soma is told.

### What EMI teaches today

Only courses in EMI's timetables of summer 2026 or winter 2026/27 count. The handbook of EMI only says what is in a course. A timetable course without a text in the
handbook counts if its title names the same subject.

### What a reader answers for every course

The marking rules are the ones of the earlier readings (`docs/funnel_marking_rules.md`, version 4). From the answers the code makes one of four results:

| Result | When |
|---|---|
| taught today | one EMI course, or two together, teach at least two thirds of the content. Languages and soft skills also count, because OTH has such courses |
| an existing lecturer could teach it | not taught today, but EMI has a course with this topic, or the course is in EMI's field (computing with mathematics and physics, electrical engineering, media and design) |
| needs a new professor | not taught, and not in EMI's field |
| needs a laboratory EMI lacks | it cannot be taught without equipment that is not in the list of EMI's laboratories |

### The numbers of a handbook

1. Thesis, internship and practical semester do not count.
2. Compulsory courses count with all their credits. Of the electives only the credits that a student has to take count, first those that EMI can teach.
3. **Taught today** = credits of the courses taught today / all counted credits.
4. **Credits for a new professor** = the part of the credits that needs a new professor x 165 for a bachelor, or x 60 for a master. This is what an OTH programme with 210 or
   90 credits has without thesis and practical semester. So a programme with more or fewer credits is brought to the size of an OTH programme.
5. The credits for a missing laboratory are counted in the same way.

### Yes or no

| Rule | Limit |
|---|---|
| Taught today | at least 40 % and at most 80 %, not rounded |
| New professor | at most 45 credits a year. A course with 5 credits has 4 hours a week, and a professor teaches about 36 hours a week in two semesters together |
| Laboratory EMI lacks | 0 credits |

All three must hold **on every handbook** of the programme that was read.

### Two readings

- **Reading 1:** the earlier answers. For the four new programmes one new AI reader.
- **Reading 2:** every course of all 25 handbooks is read again by new AI readers. They see the title, the credits and the text of a course, and EMI's courses. They do not see
  the programme, the university, the earlier answers or any result.
- Two readings **agree** on a course if the result is the same. Only the result counts in the calculation.

Each programme gets one of three words. For this, the numbers are also calculated with the lowest and with the highest mix: where the readings differ, every course
takes the less favourable or the more favourable of the two results.

| Word | When |
|---|---|
| **yes** | the three rules hold with every mix of the two readings |
| **no** | one of the rules is broken with every mix |
| **open** | it depends on the courses where the readings differ |

**Who decides:** in an open programme, Soma and Poovallal decide the courses where the readings differ. Only the courses that can change the answer are put to
them. Their answers are saved with their names, and the result is calculated once more. An AI does not decide such a course.

**Next steps:** programmes with "yes" and "open" go on to step 5. If an open programme could come first in step 6, its courses are decided before a winner is named.

### Checks

| No. | Check | Target |
|---|---|---|
| A | With the earlier answers, the new code gives the earlier numbers of the 16 programmes | difference at most 0.05 |
| B | Every course has exactly one answer in each reading, and every EMI course that is named is in the timetables | no error |
| C | The new handbooks add up: compulsory, electives to take, thesis and practical semester together are the credits of the programme, and at least 80 % are described | all |
| D | The two readings agree | at least 80 % of the courses |
| E | The readers' sheets name no university and no earlier answer | 0 |
| F | Two programmes are calculated again with separate, simple code | difference at most 0.05 |

### What if an assumption is different?

Information only, one change at a time, as in step 3.

| Assumption | Rule | Tried instead |
|---|---|---|
| Part that EMI already teaches | 40 to 80 % | 30 to 80; 50 to 80; 40 to 70; 40 to 90 |
| New professors | at most one | none; half; two |
| Missing laboratory | not allowed | allowed |
| An existing lecturer could teach it | EMI's field is enough | EMI must already have a course or a timetable subject with this topic |
| Electives | first those that EMI can teach | all electives in the same proportion |
| Size of a course | only the content counts | EMI's courses must also have as many credits |

### Details, written down before the first reader started

1. **The four new handbooks** ([step4_new_handbooks.csv](results/step4_new_handbooks.csv)). In all four programmes the first university of the order could be used:
   Stuttgart (Hochschule der Medien), Würzburg-Schweinfurt, Aschaffenburg, Ingolstadt. Each adds up to 210 credits, and 94 to 100 % of the credits are described.
   "Described" means a text of at least 100 letters. In Stuttgart, the numbered copies of a project ("Management 1" to "5") are one course, because their text is the
   same, and three electives without a page are left out.
2. **Electives:** as many elective credits count as are needed to reach 165 credits (bachelor) or 60 credits (master) together with the compulsory courses. The
   earlier calculation did the same.
3. **The sheets for the new readers are better than the earlier ones.** Two faults were found: for many EMI courses the earlier list showed the learning goals and cut
   off the contents, and for some it showed no contents at all; and in the sheets the word "Elektrotechnik" was hidden in seven course titles and in some texts,
   because it is also part of a university's name. Both are repaired for the new readers. Part of the differences between the two readings can come from this.
4. **Level:** a bachelor course can only be covered by EMI's bachelor courses, as before. This also holds for timetable courses without a text.
5. **Reading 1 of the four new programmes** is made by an AI reader of its own, with the same sheets and the same [brief](step4_brief.md) as the other readers, and not by
   the AI that wrote these rules, because that one knows which programme a course belongs to.

### Correction after the first calculation

**What was wrong:** the rule says "yes" only if the three rules hold with **every** mix of the two readings. The code tried only two mixes, the less favourable and the
more favourable result everywhere, and took them for the limits. They are not always the limits. Example: an elective that EMI cannot teach leaves the group of electives
that are taken first. Then the other electives weigh more, and the part taught today can go up. For Digital Engineering MA the "lowest" value was above the "highest".

**What is done now:** no handbook has more than 10 courses where the readings differ. So every mix is calculated (3,286 in total), as the rule says. No limit and no answer of
a reader was changed.

**What it changed:** one answer. IT-Sicherheit BA goes from "yes" to "open", because 3 of its 256 mixes have 80.2 % instead of at most 80 %.

## 13. Check by a person, between step 4 and step 5

Written before the page for the check was built and before a person answered. Soma asked for the check on 1 January 2027.

**Changed:** section 12 says that Soma and Poovallal decide the courses of an open programme only if it could come first in step 6. Now they decide them **before step 5**.
Reason: at this moment nobody knows which programme will be first, so the ranking cannot influence an answer.

### Which courses

| Part | Courses | Why a person looks at them | Question |
|---|---|---|---|
| 1 | the 25 courses of the six open programmes ([step4_to_decide.csv](results/step4_before_check/step4_to_decide.csv)) | the two AI readings differ, and the course can change the answer | Does EMI teach at least two thirds of this content today, with one course or with two together? For two of them the readings differ on something else. There the question is: could an existing lecturer of EMI teach it? |
| 2 | the 4 courses that alone make a programme a "no" because of a laboratory: Werkstoffkunde, Grundlagen der Elektrochemie, Medizinisches Praktikum, Character Animation | one course decides about a whole programme | Could EMI teach this course with the laboratories it has? |
| 3 | 10 courses drawn by chance where both AI readings agree | until now nobody knows how often both AI readings make the same mistake | the same question as in part 1 |

**How part 3 is drawn:** compulsory courses of the 14 programmes with "yes" or "open", with a text of at least 300 letters. First one course of every handbook is drawn, then 5
where both readings say "taught today" and 5 where both say "an existing lecturer could teach it". Random number 2027.

### What the person sees

For every course a page shows its topics in short English. Next to each topic are the closest lines of EMI's courses. Both were written by an AI from the original texts, so that
a person only has to compare. The full original texts are one click away. The page does not show the programme, the answers of the AI readers, or what an answer would change.
It is still not a blind check: Soma has seen the result of step 4 and knows which courses decide.

The page has texts of other universities. So it stays on the computer and is not in the repository.

### How an answer is used

1. The answer of a person replaces both AI readings of this course.
2. "Not sure" changes nothing: the course stays as it is.
3. If Soma and Poovallal answer separately and differ, they talk and give one answer. If they cannot agree, the course stays as it is.
4. Part 2: if the laboratory is not missing, the course gets the result that it would have without the question of the laboratory.
5. Then step 4 is calculated once more with the same rules. A programme that is still "open" goes on as "open".
6. Part 3 is passed if a person and the AI readings agree on at least 8 of the 10 courses. If not, Soma is told before anything else is done, and decides whether more courses
   are checked.
7. The answers are saved with the name of the person. Only answers that a person gave are called a check by a person.

### How the answers came

- Soma answered all 39 courses; there is no "not sure". The answers are in [step4_person_check.csv](results/step4_person_check.csv).
- **Soma had help of an AI.** The notes in the file were written with an AI, one of them still said "NOT checked by a person", and the name was missing. So the file was not used at
  first. Then Soma confirmed: every answer was checked by Soma and compared with a second AI model. Since this confirmation the answers count as a check by a person.
- **Not blind:** before the confirmation Soma was told what the answers would change. No answer was changed after that.
- Poovallal has not answered.
- In the calculation, both readings of a course get the facts of the reading that says the same as Soma. This is always possible: for each of the 39 courses, at least one reading says the
  same.

## 14. Exact rule of step 5

Written and saved before the forecast of 2026 was opened for this step. Soma asked for this order on 1 January 2027: first the links and the rule, then the numbers.

**Question:** how many more or fewer jobs will there be in 2035 in the jobs that graduates of a programme typically do?

### Links from programme to jobs

- The links are in [step5_links.csv](step5_links.csv). They follow the rule in [joint_occupations_rule.md](../docs/joint_occupations_rule.md), which was written before any job number was read: the own job title of the
  programme in the official list of the Bundesagentur für Arbeit decides the main job group; at most two more groups with typical jobs. The weights are fixed: one group 100 %; two groups 60/40; three groups 50/30/20.
- All 62 programmes of step 3 need a link, because the scale of the points uses all of them.
- **Corrected, because the official list says something else:** Film BA and MA (the title "Filmemacher/in" is in group 944, which was missing; Animation and Game MA in the same way), and Visual Computing BA and MA (the title
  "Computervisualist/in" is in group 232, so this is the main group; before it was 431). **New:** Technische Informatik MA and Bioinformatik MA get the link of their bachelor, Kommunikationsdesign MA gets group 232. All other links stay.
- **Not clear, and not changed:**
  - Online-Medien BA and Digital Engineering MA have no own job title in the list. Their links use the nearest titles.
  - Medien und Kommunikation BA: the title "Kommunikationswirt/in" is in group 921 and "Kommunikationswissenschaftler/in" in 912. Only 2 of the 15 programmes are communication science, so 921 stays.
  - Elektrische Energiesysteme BA: 7 of the 9 programmes in this kind teach building technology. The link follows the name and the handbook of step 4 (renewable energy), not building technology.

### Growth and points

1. Source: forecast of BIBB and IAB (QuBe project, ninth wave, 2026), number of people who work in a job group in Germany, 2025 and 2035.
2. Growth of a job group = jobs 2035 / jobs 2025 - 1, in per cent. Growth of a programme = weighted mean of its job groups.
3. Points = 1 + 4 x (growth - lowest) / (highest - lowest), lowest and highest of all 62 programmes. Nothing is rounded before.
4. **Only this growth gives points.**
5. Every number is read from the official PDF with two different programs. Both must give the same number.

### The word for a programme

| Word | Limit |
|---|---|
| strong | its jobs grow (above 0 %) |
| medium | its jobs shrink, but less than all jobs in Germany together |
| weak | its jobs shrink as much as all jobs in Germany, or more |

The word gives no points. The same calculation is made with the older forecast (eighth wave, 2024). If it gives a different word, the programme gets the note "not firm".

### Two notes without points

- **Today:** the reports of the Bundesagentur für Arbeit about jobs for graduates (August 2026, data of 2025), for the main job group: unemployment rate, and if the report names a shortage. Groups: 431 to 434 = chapter 2.2, 261 to 263 = 2.1.2, 271 and
  273 = 2.1.3, 922 to 924 = 2.12, 921 = 2.4 if this chapter covers it. If no chapter covers the group: "no data".
- **AI:** the Job-Futuromat of the IAB, share of the main tasks that computers could do (technology of 2022, with generative AI), for the job title of the main group. Words of the IAB: up to 30 % low, above 30 % to 70 % medium, above 70 % high. If
  the title is not there: "no data". The share says what is possible, not how many jobs will be lost.

### What is not blind

- From the earlier version I already knew: all jobs in Germany -2.8 %, Film with the old link -1.7 %, IT-Sicherheit BA +4.2 % (forecast of 2026) and +9.7 % (2024). (Corrected after the
  calculation: the first text named Informatik BA by mistake.)
- The two corrections were named to Soma in the plan, before the numbers were read. After that, and before this rule was saved, a search in the code showed me the numbers of the **older** forecast for most groups by accident. No link was changed after
  that. The value of group 944 was not among them.
- The links were made by an AI with the official list. No person has checked them yet.

### What was made clear while calculating

No point and no limit was changed.

- The older forecast has the years 2023, 2030 and 2040. So its values for 2025 and 2035 lie on a straight line between these years.
- Chapter 2.4 of the reports does not cover group 921, so Medien und Kommunikation BA has "no data" for today.
- The Job-Futuromat leads from two titles to another title: Filmemacher/in to Regisseur/in, Diplom-Kommunikationswirt/in (Uni) to Betriebswirt/in (Hochschule) - Marketing. For Digital Engineering MA the nearest title is used
  (Ingenieurinformatiker/in). "Multimedia-Projektmanager/in" leads to an engineering title of another group, so Online-Medien BA has "no data".
- **Added, without points:** the forecast gives full thousands. For small job groups this matters, so the table shows how low and how high the growth can be. And for the programmes without an unemployment rate, the report names the unemployed people
  and the reported free jobs at the end of 2024, from the same page of the Job-Futuromat.

## 15. Check of the links by a person, between step 5 and step 6

Written before the page for the check was built and before a person answered. Soma asked for this check on 1 January 2027. Reason: the links from programme to jobs carry the whole step 5, and an AI made them.

### What the person checks

The links of the 10 programmes that passed step 4. For every job group of a link there is one question, and then two for the programme:

1. Do graduates of this programme typically work in these jobs? Yes, no, or not sure.
2. Which of these job groups is the most important one?
3. Is an important job group missing?

**To compare, the page shows for every job group:** the share, job titles from the official list, and what two universities with such a programme say about the jobs of their graduates, with a link to the page. The universities were fixed before their pages were
read: the universities of step 4, and where this was only one, a second one with the same kind of programme.

| Programme | Universities |
|---|---|
| Embedded Systems BA | Freiburg, DHBW Stuttgart |
| Visual Computing MA | Coburg, Koblenz |
| IT-Sicherheit BA | Mannheim, Deggendorf |
| Digital Engineering MA | Weimar, Siegen |
| Medien und Kommunikation BA | Ostfalia, Zwickau |
| Film BA | TH Köln, FH Dortmund |
| Online-Medien BA | HdM Stuttgart, Furtwangen |
| Medienmanagement BA | Würzburg-Schweinfurt, Mittweida |
| Systems Engineering BA | Saarland, Bremen |
| Elektrische Energiesysteme BA | Aschaffenburg, TU Chemnitz |

If a page does not name jobs or may not be read by a program, the page says so.

**The page does not show** growth, points or the words strong, medium and weak. It is still not a blind check: Soma has seen the result of step 5.

### How an answer is used

1. "No" for a job group: the group leaves the link. "Not sure" changes nothing.
2. A missing job group comes into the link if the person names it. At most three groups stay; then the person says which ones.
3. The most important group comes first. The others keep their order, a new group comes last. The shares stay fixed: 100 %; 60/40; 50/30/20.
4. The same change is made for the bachelor and the master of the same kind, as in the rule for the links.
5. Then step 5 is calculated once more with the same rule. The result before the check is kept and both are shown.
6. The answers are saved with the name of the person, and if an AI helped.

### What was made clear while building the page (before a person answered)

1. The page also shows other job groups that are not in the link (31 in total), because a person can only miss what they know. A group is shown only if a word on one of the two university pages points to it. An AI made this list from the pages and the
   official job titles. The same three buttons are used for it; only "yes" brings a group into the link.
2. If more than three groups stay, the person clicks the ones that leave.
3. The texts about the universities are short summaries by an AI in English, with a link to the page. TH Köln, Furtwangen, Siegen and Freiburg name no single jobs; Koblenz writes mainly about the bachelor. The page says so.
4. The person also says if an AI helped.

### The answers and what is done with them (written before step 5 was calculated again)

1. **Who answered.** Another Claude session filled the page. The file with the answers ([step5_person_check.csv](results/step5_person_check.csv), 57 answers) is the same as this draft of the AI in every answer; it has no name, and every row has the mark
   "NOT checked by a person". Soma wrote in the chat that Soma checked the answers. So we say: filled by an AI, then checked and confirmed by Soma in the chat. We do not say that a person answered the questions alone.
2. **Used: two changed links.** Visual Computing BA and MA: 431 comes first (50), then 232 (30), 434 (20). Online-Medien BA: 921 (50), 923 (30), 431 (20).
3. **Not used: one.** The file also puts 431 first for Digital Engineering MA, but calls it a "close decision" with low confidence. "Not sure" changes nothing, so the link stays for the bachelor and the master. Claude proposed this, Soma decided it.
4. The other seven links stay.
5. **Not blind.** Before this decision Soma saw a preview of the new growth numbers in the chat. All three changes give more weight to group 431, which grows the most. So the result before and after the check is always shown.
6. **The notes about today and AI** belong to the main job group. So they change for the two programmes, with the job titles that were already in the links: Medieninformatiker/in for 431 and Onlinemarketing-Manager/in for 921.
7. **Two mistakes in our texts, without an effect on a link.** The title "Kommunikationswirt/in" is in group 922, not in 921 as section 14 says; the title in 921 is "Diplom-Kommunikationswirt/in (Uni)". And the text about Furtwangen on the page
   left out that the university also names web development, e-commerce and online marketing.

## 16. Exact rule of step 6

Written and saved before the ranking was calculated. Soma said yes to this plan on 1 January 2027.

**Question:** which of the 10 programmes is the best, if we put the students and the jobs together?

### Calculation

1. Only the 10 programmes with "yes" in step 4 take part.
2. **Student points** = 1 + 4 x (students - lowest) / (highest - lowest), with the students new to OTH of step 3, lowest and highest of all 62 programmes. **Job points** = the points of step 5 after the check of the links.
3. **Score** = weight of the students x student points + weight of the jobs x job points. Nothing is rounded before the places are given.
4. Five tables, students/jobs: 30/70, 40/60, **50/50**, 60/40, 70/30.

### The words for the result

- The **50/50** table gives the first place.
- First in all five tables = **"clear winner"**. Otherwise **"leading option"**, and we say with which weights another programme is first.
- If the first two of the 50/50 table are less than 0.10 points apart, we add **"too close to call"** and name both.
- If the first programme has thin student data (step 3), we say so, and we also name the best programme with safer student data.
- One sentence says if the links before the check of step 5 would give another first place. It changes nothing.

### Film BA has no place

Film BA stands in every table with its points, but without a place, and it cannot be first. Reason, written down in step 3 before the steps 4 and 5: its number of students (50.5) is not usable. It rests on only 1.4 Bavarian programmes (the other nine
programmes: 7 to 69), and the main subject has only OTH's own Digital Design, which was counted as one third of a programme. With the data of all of Germany the number falls from 50.5 to 16.1, which is below the limit of 20. The numbers of the other nine
change much less with the same test (at most from 34.6 to 22.3). For information we say which place Film BA would have with the number 50.5, and with 40.1.

**Corrected before the ranking was calculated:** the first text of this rule, and the plan that Soma said yes to, said that Film BA would have about 18 students if Digital Design is counted as a whole programme. This was a wrong quick estimate. The right
number is 40.1. So this is not the reason any more; the reasons above are.

**Confirmed after the result:** Soma saw the right number, the ranking, and that Film BA would be first in the main table with 50.5 students and fifth with 40.1. Soma decided that Film BA stays without a place.

This replaces the sentence "step 6 shows one ranking" of section 10 only for Film BA.

### What is not blind

All student numbers and all job points were known before this rule was written. So everybody could estimate the ranking, and it was clear that Film BA would be high with its number. The limit of 0.10 points was chosen without calculating a score.

### Not done on purpose

No other weights, no random draws, no new criteria.
