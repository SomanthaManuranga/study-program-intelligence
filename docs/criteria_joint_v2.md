# Rules version 2 of the joint analysis: the professor's changes of the last meeting

Written and committed before any rerun. Builds on `docs/criteria_joint.md`; what is not changed here stays as written
there. Source: the professor's answers in the last meeting (transcript with Soma), relayed by the project session;
Soma approved writing these rules and asked for a rerun with them. Every rerun step still needs Soma's OK.

Known before these rules were written [K]: the interim result of the joint analysis under version 1 (four passers,
Informatik BA first in 88 % of weight draws, third readers still open), that cybersecurity (IT-Sicherheit BA) failed
only on one 5-credit IT-law module per handbook, which modules the readers marked as covered, and which EMI modules
the timetables contain. Rules below that this knowledge could have shaped are marked [K] and have a sensitivity.

## The four changes

### C1 New lectures are allowed; the new teaching needed becomes a main result

The professor: new lectures are allowed, "we will reuse some of the old lectures and get up some new lectures", but
not "something completely unrelated", and the proposal has to say how much new teaching the programme needs.

- The version-1 condition "every module has a suitable EMI lecturer" (F2) is no longer a pass/fail gate. Candidates
  dropped only by it come back (cybersecurity BA, business analytics & data science BA, systems engineering BA and
  others; see the frame).
- Main result for every candidate, per reference handbook: the **new teaching needed**, as modules and credits, split
  into **(N)** modules a current EMI lecturer could teach (the topic is taught in an offered EMI course, or, under the
  lenient reading, the module lies in a field EMI teaches) and **(X)** modules that need new expertise; with
  professor-equivalents (0.8 SWS per credit, 36 SWS a year, as before).
- Gates that stay:
  - **G1** at least 40 % already taught (now: by offered courses, C2);
  - **G2** at most 80 % (not a relabelled programme), against all offered EMI courses; the share from one existing
    programme stays a sensitivity;
  - **G3** related to EMI's capabilities: the programme's kind is in EMI's field (the EMI-field screen of both routes,
    C2), and together with G1 at least 40 % is already taught, so at most 60 % can be new;
  - **G4** no new lab: kept, because a lab is a capability the faculty lacks, not a lecture (question Q2 below);
  - **G5** at least 20 first-years (the team's own assumption, as before).
- Open with the professor (point a): does "new lectures" mean new courses by existing staff only, or also new staff,
  and is there a maximum? Primary reading: new lectures by new or existing staff, no maximum beyond G1. Sensitivities:
  (i) existing staff only (the version-1 rule: X = 0); (ii) X at most 1 professor-equivalent (45 credits);
  (iii) X at most 2 professor-equivalents.

### C2 EMI's teaching = the courses actually offered

The professor: handbooks list electives that are not run when too few students choose them; restricting the analysis
to what the timetables offer is fine if it is written down.

- An EMI module counts as **offered** if it appears in the timetables of summer 2026 or winter 2026/27
  (`crosscheck.timetable_link`: exact title, timetable code or close title, score at least 0.88). A module the link
  rates "unsure" (0.75 to 0.88) or "not scheduled" goes to a blind reader who compares it with the timetable subject
  list and decides "the same course" or "not offered". Structural modules (thesis, project work, elective slots,
  practical semester) count as offered course types.
- A reference module counts as covered only if its covering EMI module(s) are offered. The marked facts name the
  covering modules, so this is recomputed from them. Rows whose cover rests on a module that is not offered are
  re-marked by a blind reader with a catalogue of offered modules only; all other facts stay.
- The topic fact (who could teach it, C1 split N/X) counts only for offered modules or timetable subjects; a topic on
  a module that is not offered falls back to the parent-field fact.
- The EMI-field screen: route B (cross-check) uses its timetable basis (`module_basis: timetable`); route A's
  EMI-field marks are about the subject, not about modules, and stay.
- Stated limit: two semesters of timetables; a course run every other year or paused for a year is missed. Sensitivity:
  all handbook modules (the version-1 rule).

### C3 Job market: the trend over the planning horizon, not the status quo

The professor: set-up takes one to two years and the first graduates come four to five years later, so "we are
planning for a job market in six to seven years"; look at trends, "the first derivative". On Germany or Bavaria he
said "Oh, yeah" to Germany-wide.

- Every candidate is mapped to occupations of the official classification (KldB 2010, three-digit occupation groups)
  by a written rule, committed with the mapping before any employment number is looked at: the occupations that
  the Federal Employment Agency's occupation database (BERUFENET) assigns to the programme's graduate jobs, or, where
  it gives none, the occupation group whose name matches the field.
- Job trend = average yearly change of employees subject to social insurance in those occupation groups, from the
  Federal Employment Agency's employment statistics, over the latest 5 years available; plus the direction of the
  official long-term projection (BIBB-IAB qualification and occupation projections) to the 2030s where it reports the
  occupation group. Public sources only; robots.txt as always; a blocked source is a stated limit.
- **Germany-wide is primary**; Bavaria and the region (labour-market district of Amberg-Weiden or Oberpfalz) are
  reported next to it. Open with the professor (point b): Germany-wide, regional or both; sensitivity: Bavaria.
- The one-day job-ad counts stay as a secondary measure (sensitivity in place of the trend).

### C4 Student demand: the trend enters the score, at the horizon of the first graduates

The professor: computer science has many students now, but "the numbers are shrinking".

- Demand = first-years new to OTH **projected to 2032** (start about 2028, first graduates about 2032): German and
  international first-years each grown by their own trend (yearly change of first-years of the candidate's subjects
  in Bavaria, 2019 to 2024, German and foreign apart) from the last statistics year to 2032.
- Uncertainty: the trend's range (the funnel's low and high trend values) gives the range of the 2032 value; it enters
  the weight draws and the sweep as a triangular draw.
- The backtest stays reported as how far the trend can be trusted (naive was the best model on average, so the trend
  is weak evidence); sensitivities: no trend (naive, the version-1 value) and half the trend.
- The minimum class (G5) is tested on today's model value, as before; the 2032 value is reported next to it.

## Ranking among the candidates that pass G1-G5

- Criteria and values 1-5 over the passers (min-max, a missing value takes 3): demand (C4), labour (C3, Germany-wide
  job trend), fit (overlap with offered courses), feasibility (new teaching needed: N credits plus X credits counted
  twice, because new expertise needs new staff [K]; sensitivity: N and X counted the same), differentiation (fewer
  full-time offers within 150 km), regional gap (south gap).
- Weights: version 1 (demand .30, labour .20, fit .20, feasibility .15, differentiation .10, regional .05) until
  Soma decides Q1.
- Decision: recommend the first if it is first in at least 80 % of 10,000 weight draws; otherwise a shortlist. The
  rule-set sweep (2,000 draws) adds: offered courses or all modules; the three readings of point (a); job trend or
  job ads; Germany or Bavaria; demand trend, half trend or none; band ends; minimum class; marking readings.

## Questions for Soma before the rerun

- **Q1 The professor's picture of the method.** He described it as "prospective degrees that a lot of universities
  have, but not necessarily in the area around Amberg". In the weights that is only differentiation .10 and regional
  .05. Either (A) it becomes a main criterion (for example differentiation and regional together .25, taken equally
  from demand and labour), or (B) we keep the weights and correct his picture in the write-up (our method looks for
  demand, jobs and fit first, little local competition second).
- **Q2 No new lab (G4).** Keep it as a gate (proposed), or turn it into a cost like the new lectures?
- **Q3 Feasibility.** New-expertise credits counted twice in the feasibility value (proposed), or N and X the same?

## Soma's answers (amendment, committed before any rerun)

Soma's answers to Q1-Q3 and to the professor's open points, with the rule each one sets. Soma asked that every limit
we set ourselves is justified in the report.

| Point | Soma's answer | Rule |
|---|---|---|
| (a) new lectures | current and new staff both count; set a reasonable limit ourselves | **L1** primary: new-expertise teaching (X) at most **45 credits a year, about one new professorship** (0.8 SWS per credit, 36 SWS teaching load a year). Why: one post is the smallest step beyond the existing staff; it keeps most of the programme with the current faculty, as the professor described ("reuse some of the old lectures and get up some new lectures"); and the 40 % floor already keeps the total new teaching at or below 60 %. Teaching a current lecturer could take on (N) has no cap but is reported as load on the current staff. Sensitivities: X = 0 (current staff only, the version-1 rule) and X at most 90 credits (two posts). For every candidate: modules a current lecturer could teach, modules that need new staff, and the staff this means. [K: under version 1 the candidates' X ran from 0 to 55 credits] |
| (b) job market | the main measure is the **future** job market; historical data only as support | **L2** primary labour measure: published projections of labour demand by occupation towards the 2030s (BIBB-IAB qualification and occupation projections, and similar official forward-looking sources), Germany-wide, for the occupations mapped by the written rule. Supporting evidence, not scored: the historical employment trend by occupation, Bavaria and the region next to Germany, and the one-day job-ad counts. If the projections cannot be read without a login, this is stated as a limit and the historical trend takes their place, flagged |
| Q1 | follow the recommendation | weights unchanged (B); the write-up explains them; a **second ranking** follows the professor's picture ("many universities offer it, none near Amberg"): passers ranked by full-time offers in Germany (more is better) and full-time offers within 150 km (fewer is better), equally weighted ranks, demand breaks ties; shown next to the main ranking |
| Q2 | no new lab; use the existing physical facilities | G4 stays a pass/fail rule: a module that needs a lab EMI does not have fails the candidate |
| Q3 | follow the recommendation, with a reasonable scope and limits | feasibility value = N credits + 2 x X credits; N and X counted the same is a sensitivity; the limit is L1 |

The gates are therefore G1 (at least 40 % taught by offered courses), G2 (at most 80 %), G3 (EMI field), G4 (no new
lab), G5 (at least 20 first-years) and **L1** (new-expertise teaching at most 45 credits). Soma's go-ahead covers the
rerun; each step is reported when it ends, and the work stops for Soma only where a decision is open.

## Order of work after Soma's OK (each step with its own OK, as before)

1. Finish the interrupted marking (second readers rounds 4-5, third readers), unchanged rules.
2. Offered-courses list (C2): timetable link, blind reader for unsure and unscheduled modules; recompute covers;
   re-mark the rows whose cover rests on a module not offered.
3. Job trend (C3): mapping rule and mapping committed, then the employment data.
4. Demand at 2032 (C4).
5. Frame and ranking under version 2, sensitivities, sweep; fresh-context review; write-up and PDF.

Time: the analysis freeze of 4 Dec has passed; submission is 10 Jan 2027, presentation 11 Jan. Steps 1, 2, 4 and 5
fit. Step 3 depends on whether the employment statistics by occupation and the projections can be read without a
login; if not, the job trend is a stated limit and the job-ad counts stay the labour measure.

## Criteria (in addition to Q1-Q10 of version 1)

| # | Criterion | Target |
|---|---|---|
| V1 | Every candidate shows the new teaching needed (modules, credits N and X, professor-equivalents) per handbook | all |
| V2 | The offered-courses list is written down with its source and every unsure link decided by a reader | all EMI modules |
| V3 | Covers that rest on a module not offered are re-marked, and the number of changed rows is reported | all such rows |
| V4 | The occupation mapping is committed before any employment number is read | commit order |
| V5 | Each of the professor's four changes and his two open points is visible in the write-up with its effect on the answer | 4 of 4, 2 of 2 |
| V6 | Every version-1 rule that changes is reported as a sensitivity (version-1 answer next to the version-2 answer) | all |

## Side analysis: emerging technologies (added after the main run, at Soma's request)

Why: the main ranking weights student numbers and today's student trend; programmes in fast-moving fields have small
student pools by definition and never reached the module check (robotics master 30th, embedded systems 35th and 48th,
quantum engineering 88th of the funnel's gate order). Soma asked whether AI, robotics and similar fields were
considered. AI itself is at OTH already (KI bachelor and master). This side analysis tests the others with the same
tests as the main set. It is chosen by topic after the main result was known [K], so it is reported next to the main
result and never merged into its ranking or its decision.

- Nominees: funnel candidates (any gate position) whose central titles name robotics or autonomous systems, embedded
  systems or the internet of things, AI engineering, quantum engineering, games engineering, visual computing or
  virtual and augmented reality; in EMI's field, not at OTH, at least 20 first-years in the funnel's model.
- Reference handbooks, marking (first, second and third reader, then the offered-courses re-mark), class size at 2032,
  future job demand (occupations mapped by the committed rule before any number is read) and the gates G1-G5 and L1:
  exactly as for the main set.
- Reported: pass or fail with the reason, new teaching (N, X), first-years 2032, job demand; and how each passer would
  rank if it were added to the main passers (for information only).

Deviation (Soma, 12 Dec: "do not use so much agents and quickly finish"): the emerging-technology handbooks are marked
by one reader only (no second or third reader), and a cover that rests on an EMI module not offered is read as not
covered (the cautious reading) instead of being re-marked. Stated as a limit of the side analysis; the main set keeps
the full procedure.
