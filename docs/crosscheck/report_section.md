# Independent cross-check

Draft section for the report. The numbers come from the stored cross-check results
(`data/interim/crosscheck/verification/handbook_results.csv`, `sweep_winners.csv` and the archived sweeps) and from
`docs/decision_log.md`. Before this text moves into `docs/report/`, every number must become a key-number placeholder.
The result stays provisional until Poovallal's blind spot check of the AI marks is done.

## 1. Question and conditions

The question is the project's question, asked a second time. Which new EMI programme would bring the most students who
are new to OTH? It must be possible with the staff and labs EMI already has.

The cross-check uses the same rules and weights as the main analysis. It uses its own grouping, measures and code.
Agreement or disagreement with the main analysis is a result in itself.

The shared rules:

- **Not a relabelled programme.** More than 80 % overlap with one existing OTH programme means the programme is dropped.
- **Teachable with what EMI has.** 40-80 % of the content must already be taught at EMI. Below 40 % is too costly.
  Above 80 % is not a new programme.
- EMI subjects only. Bachelor and master. Full-time. German and international students.
- Success means students new to OTH. The minimum class is 20 first-years (an assumption).
- Weights: demand 0.30, jobs 0.20, fit 0.20, feasibility 0.15, differentiation 0.10, regional gap 0.05.

Independence: the method was written down before any code ran (`docs/crosscheck/method.md`). The main analysis's
tables, candidate lists and AI marks were not read. Only its headline was known.

## 2. Method

### Steps 1-7

1. **Which kinds of programme exist?** A kind is an official subject (the subjects Destatis counts) at one level. It
   covers all full-time bachelor and master offers in Germany. A kind fits EMI if it is an EMI subject, or if at least
   25 % of its offers also list an EMI subject.
2. **Is it a relabelled OTH programme?** Each kind gets a topic profile from the focus areas its offers list in the
   catalogue. Each topic is matched to EMI's modules by text similarity. If more than 80 % of the topics are covered by
   one OTH programme alone, the kind is dropped. Subjects OTH already runs at the same level are also removed.
3. **Can EMI teach it?** Coverage is the share of topics covered by any EMI module. The matching threshold was set
   before scoring, on control groups: subjects OTH already offers (should score high) and clearly non-EMI subjects
   such as law or medicine (should score low). Coverage must be 40-80 %.
4. **Will students come?** Bachelor: Destatis first-years in the subject in Bavaria, 2019-2024. Master: graduates in
   the subject in Bavaria, as the pipeline. The size counts students new to OTH only. Below 20 the kind is not
   recommended.
5. **Is there a regional gap?** Number of same-subject offers within 100 and 150 km of OTH, and how well the south of
   Germany is supplied compared with the rest.
6. **Are there jobs nearby?** Job ads for the subject's core term on the Federal Employment Agency job board, within
   100 km of Amberg, on one day.
7. **Which one, and how sure?** Each criterion becomes a score of 1-5 by rank among the remaining candidates. The
   weighted sum gives the ranking. 10,000 random weight sets test how often each candidate comes first.

### Handbook test

The topic measure in Steps 2 and 3 is a stand-in. The handbook test checks the leading candidates with real module
handbooks.

- For each candidate, two competitor programmes with a complete current module handbook are taken as references.
- Every reference module is marked as covered, partly covered, new or unclear against EMI's modules. Two AI reviewers
  mark blind and separately. A third reader settles the cases where they disagree.
- Compulsory modules count with their credits. Electives count with the credits a student must take, at the average
  mark of all listed electives. The best and worst elective choice are reported as a check.
- A reference passes if 40-80 % of its credits are already taught at EMI and at most 80 % come from one EMI programme.

### Sweep

The rules contain choices that could have been made differently: thresholds, the matching cut-off, the competition
radius, the minimum class, the weights. The sweep draws 2,000 random rule sets within stated ranges and reruns the
whole cross-check for each. It shows how often each candidate wins. Every candidate with a win share of at least 2 %
should get the handbook test (`docs/crosscheck/verification_protocol.md`).

## 3. Result

**IT-Sicherheit wins at both levels.**

| Level | Winner | Score | First in random weight draws |
|---|---|---|---|
| Bachelor | IT-Sicherheit | 4.05 | 98 % |
| Master | IT-Sicherheit | 4.40 | 99.5 % |

The handbook test puts IT-Sicherheit inside the 40-80 % band in all four references:

| Candidate | Reference | Overlap (worst-best electives) | New teaching (credits) | Largest share from one EMI programme | Passes |
|---|---|---|---|---|---|
| IT-Sicherheit BA | TH Deggendorf, Cyber Security (B.Sc.) | 74 % | 37.5 | 34 % | yes |
| IT-Sicherheit BA | THWS, Informationssicherheit (B.Sc.) | 61 % (50-72 %) | 65.7 | 12 % | yes |
| IT-Sicherheit MA | Hochschule Aalen, Cyber Security (M.Sc., part-time) | 60 % (32-86 %) | 22.0 | 13 % | yes |
| IT-Sicherheit MA | TH Deggendorf, Cyber Security (M.Eng., part-time) | 60 % | 20.0 | 20 % | yes |

The other tested candidates, for comparison:

| Candidate | Reference | Overlap (worst-best electives) | Passes |
|---|---|---|---|
| Informatik BA | OTH Regensburg, Informatik (B.Sc.) | 82 % | no (above 80 %) |
| Informatik BA | TH Nürnberg, Informatik (B.Sc.) | 81 % (64-94 %) | no (above 80 %) |
| Informatik MA | OTH Regensburg, Informatik (M.Sc.) | 46 % (12-81 %) | yes |
| Informatik MA | TH Nürnberg, Informatik (M.Sc.) | 35 % (0-65 %) | no (below 40 %) |
| Medien-, Multimediatechnik BA | TH Deggendorf, Medientechnik (B.Eng.) | 83 % (78-86 %) | no (above 80 %) |
| Medien-, Multimediatechnik BA | TU Ilmenau, Medientechnologie (B.Sc.) | 81 % (76-87 %) | no (above 80 %) |
| Technische Informatik MA | BHT Berlin, Technische Informatik - Embedded Systems (M.Eng.) | 75 % | yes |
| Technische Informatik MA | TH Köln, Technische Informatik (M.Sc.) | 53 % (10-95 %) | yes |

The two AI reviewers agreed on 84-100 % of the modules (kappa 0.70-1.00 across the 12 references).

## 4. Robustness

**Sweep.** Under 2,000 random rule sets, IT-Sicherheit wins most often at both levels.

| Level | 1st | 2nd | 3rd |
|---|---|---|---|
| Bachelor | IT-Sicherheit 83 % | Mikrotechnik, Mikrosystemtechnik 8 % | Film-, Fernsehkamera 3 % |
| Master | IT-Sicherheit 60 % | Informatik 27 % | Umweltinformatik 5 % |

The bachelor result is clear. The master result is less clear: in about a quarter of the rule sets Informatik wins.

**One rule at a time.** In an earlier check (rules before the changes in Section 5), the winner was always Informatik
or IT-Sicherheit at both levels, except with a very loose matching cut-off. This check has not been rerun on the
current rules.

**Part-time offers.** The catalogue labels some part-time programmes as full-time (6 % of all offers). Removing them
did not change the winners in the earlier rules. IT-Sicherheit MA then has fewer competitors and its score rises.
Whether to switch this on is still open.

**Informatik.** The general Informatik bachelor fails the handbook test: 81-82 % of it is already taught at EMI. By
the shared rule it is not a new programme.

## 5. Rule changes made after the results were seen

Three rules were changed after results were known. This is a weakness, and it is stated plainly. Each change is logged
in `docs/decision_log.md` with the result before it. None is confirmed by Somantha yet.

1. **Strict 40-80 % band.** Before, the upper end (80 %) was only a label. Now a subject whose topic coverage is above
   80 % is removed as "not a new programme".
2. **The handbook test decides.** Where a handbook test exists, it decides the 40-80 % check in both directions. The
   topic measure overshoots for subjects with few catalogue topics. IT-Sicherheit has 7-9 topics, and its topic
   coverage (91 % BA, 90 % MA) is 20-30 points above its handbook overlap (61-74 % BA, 60 % MA).
3. **Relabels removed.** Subjects OTH already runs at the same level are removed, not only flagged. This removes
   Künstliche Intelligenz BA and Technische Informatik MA, which is in the same subject as OTH's IT und Automation.

What each stage gives:

| Stage | Bachelor winner (score) | Master winner (score) | Sweep: most frequent winner BA / MA |
|---|---|---|---|
| Agreed rules before the changes | Informatik (4.20) | IT-Sicherheit (4.55) | IT-Sicherheit 69 % / IT-Sicherheit 67 % |
| + strict band (change 1) | Medien-, Multimediatechnik (4.10) | Technische Informatik (4.10) | Medien-, Multimediatechnik 31 % / IT-Sicherheit 39 % |
| + handbook only removes (alternative, not adopted) | Film-, Fernsehkamera | Mediendesign, -kunst | IT-Sicherheit 24 % / IT-Sicherheit 39 % |
| + handbook decides both ways, relabels removed (changes 2, 3) | IT-Sicherheit (4.05) | IT-Sicherheit (4.40) | IT-Sicherheit 83 % / IT-Sicherheit 60 % |

How to read this:

- The strict band alone swaps both winners for subjects whose handbook test then fails (Medien-, Multimediatechnik:
  81-83 %) or which OTH already runs (Technische Informatik).
- The "only removes" alternative gives two winners that no handbook test has checked. Film-, Fernsehkamera has 2 offers
  in Germany and a topic coverage of exactly 40 %.
- Even before any change, IT-Sicherheit was the most frequent winner in the sweep at both levels. The official
  bachelor winner (Informatik) won only 15 % of the rule sets. So the changes did not create IT-Sicherheit's lead.
  They removed a bachelor winner that was already fragile.

## 6. Limits

- **Topics, not credits.** Steps 2 and 3 use catalogue focus areas. About half of the offers list none. The measure is
  a share of topics, not of credits, and it overshoots for subjects with few topics.
- **Handbook test only for the leaders.** Only IT-Sicherheit, Informatik, Medien-, Multimediatechnik and Technische
  Informatik were tested. Other sweep contenders with at least 2 % win share were not (bachelor: Mikrotechnik,
  Film-, Fernsehkamera; master: Umweltinformatik). This is narrower than the protocol.
- **Part-time references.** Both master references for IT-Sicherheit are part-time programmes. No full-time cyber
  master near OTH publishes a handbook. The modules show what such a master teaches; the study form may differ.
- **AI marks.** The handbook marks come from AI reviewers. A human spot check is planned but not done yet.
- **Not tested here.** The cross-check does not ask whether a suitable EMI lecturer exists for every module, and it does
  not check labs. This is where it differs from the main analysis (Section 7).
- **Demand and jobs.** Master demand uses graduates as the pipeline, so bachelor and master sizes are not comparable.
  The factor for students taken from OTH programmes (0.5) is an assumption. Job ads are a one-day count, not a vacancy
  statistic.
- **Relative scores.** Scores are ranks among the remaining candidates, not absolute grades.

## 7. Comparison with Somantha's analysis

Somantha's analysis (branch `soma/funnel`, `docs/funnel_reasoning.md`) recommends a **data science bachelor**. It
expects about 20 first-years and about 17 new to OTH (range 5-55). It is the only one of 20 checked candidates that
passes.

| Question | Somantha's analysis | This cross-check |
|---|---|---|
| Recommendation | Data science BA | IT-Sicherheit BA and MA |
| Main test of "existing resources" | A suitable EMI lecturer for every module; no new lab | 40-80 % of credits already taught at EMI |
| IT-Sicherheit | Fails on one compulsory 5-credit IT law module per handbook | Passes (60-74 % already taught) |
| If one hired lecturer is allowed for that module | IT-Sicherheit passes and leads (first in 92 % of draws, about 31 first-years, 26 new to OTH) | not applicable |
| Data science | Passes narrowly (55-79 % already taught; up to 54 % from OTH's AI programmes) | Rarely wins (BA under 1 %, MA 1 % of rule sets) |
| Informatik | Used as a control; passes | BA fails: 81-82 % already taught |
| Rule changes after results were seen | Yes, logged | Yes, logged |

Where the two agree:

- IT-Sicherheit is the strongest candidate on demand, competition and jobs. Both analyses rank it first once its
  content is accepted as teachable.
- Both depend on rule choices made after earlier results, and both say so.

Where they differ: the strictness of "existing resources". Under "every module needs a suitable EMI lecturer",
IT-Sicherheit fails on one 5-credit module. Under "40-80 % already taught", it passes. Data science passes the strict
reading only narrowly, and with a small expected class.

**The open question for the supervisor:** is one compulsory 5-credit IT law module, taught by a hired lecturer,
compatible with "existing resources only"? If yes, both analyses point to IT-Sicherheit. If no, Somantha's data science
bachelor is the only candidate that passes.
