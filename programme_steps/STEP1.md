# Step 1: group all programmes in Germany by content

**Result: 14,902 full-time offers. 13,579 of them are in 824 groups with similar content; 1,323 fit no group.**
The counts were made again from the saved catalogue replies and agree with the files. The language model was not run again.

| Count | Number |
|---|---|
| Different entries in the catalogue (19 October 2026) | 22,093 |
| Bachelor and master in Germany | 20,374 |
| Removed: same university, title and degree again (other site, part-time form or repeated entry) | 502 |
| **All offers** | **19,872** |
| **Full-time offers** | **14,902** |
| Full-time offers in a group | 13,579 |
| **Groups** | **824** |
| Full-time offers without a group | 1,323 |

| Check (target written before the run) | Result |
|---|---|
| A The same offers as in the group file | passed, difference 0 |
| B No offer counted twice | passed, 0 doubles |
| C Groups agree in both files | passed, 824 and 824, all sizes equal |
| D Files unchanged since the grouping | passed |

A group can hold bachelor and master together (651 of 824 do). They are separated in step 2.

## Examples

Chosen by the rule in [RULES.md](RULES.md), section 6: the largest groups. Titles are shortened.

| Group | AI reader | Offers | Titles in the centre | Titles at the edge |
|---|---|---|---|---|
| 185 | good | 166 | Wirtschaftsingenieurwesen; Wirtschaftsingenieurwesen Elektrotechnik | Global Foresight and Technology Management; Fachübersetzen (Wirtschaft oder Technik) |
| 216 | good | 163 | Maschinenbau; Allgemeiner Maschinenbau | Maschinenbau, Schwerpunkt Wirtschaftsraum China |
| 84 | good | 144 | Wirtschaftsinformatik; Wirtschaft und Informatik | IT Management and SAP Consulting |
| 204 | mixed | 98 | Digital Business; Digital Management | Blockchain & Distributed Ledger Technologies; Smart Production and Digital Management |
| 195 | mixed | 63 | Kommunikationsdesign; Visuelle Kommunikation | Design for Sustainable Transition |
| 56 | mixed | 57 | Architektur; Architektur und Städtebau | Landschafts- und Feldarchäologie; Heritage Conservation |

## Weak points

- **About one group in four is mixed.** An AI reader looked at 30 random groups: 22 were good, the target was 24. Of the 273 groups
  read later, 186 were good and 87 mixed.
- **One subject can be in several groups.** 167 full-time offers are called exactly "Informatik" or "Computer Science". They are in 18
  groups; the two largest (242 and 13) hold 112 of them, 7 have no group. Group 102 is teacher training. So a group is not the full
  list of competitors.
- **Another language model gives other groups.** In an earlier test only 22 of the 66 kinds of step 2 were found again.
- **Many small groups.** 461 of the 824 groups have only 2 to 9 offers.
- **Little text.** For 10,416 of the 19,872 offers the catalogue gives no course content. They were grouped by title and subject only.
- **Possible hidden doubles:** 147 full-time offers (1 %) have the same university, level and title as another one when the degree words are
  removed. Many are really different (Informatik and Informatik for teachers), some are probably the same programme (Maschinenbau at
  Hochschule Trier). They stay in.
- **What nobody offers cannot be found,** and a programme that only one university offers has no group.

The groups only help to find possible programmes and their competitors. They do not choose the winner.

## Files

`python -m programme_steps.step1` writes [step1.json](results/step1.json) (all counts and checks),
[step1_groups.csv](results/step1_groups.csv) (all 824 groups) and [step1_examples.csv](results/step1_examples.csv).
