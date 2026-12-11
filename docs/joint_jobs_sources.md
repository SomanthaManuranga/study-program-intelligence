# Joint analysis: future labour demand and employment history - sources

Outputs: `data/interim/joint/jobs_occupations.csv` (one row per KldB 2010 three-digit group of
`docs/joint_occupations.csv`, 20 groups) and `data/interim/joint/jobs.csv` (one row per programme, 32 programmes).
Built by `src/study_program_intelligence/joint/jobs_build.py`. Every document was fetched with `study_program_intelligence.joint.fetch`
(robots.txt checked, request log in `data/raw/joint_refs/log`); none was blocked.

## Future demand (primary): QuBe, wave 8

- Source: BIBB-IAB-GWS QuBe-Basisprojektion, 8th wave (data cut-off June 2024, horizon 2040), "BHG-Dossier" PDF per
  Berufshauptgruppe, **Tabelle 2**. It lists, for every three-digit Berufsgruppe of the main group, Erwerbstaetige
  (labour demand) and Erwerbspersonen (labour supply) in 1,000 persons for **2023, 2030 and 2040**.
- Nine dossiers cover all 20 groups (doc id: main group):
  - `jobs_qube_bhg19_w8`: 43 Informatik/IKT (431, 432, 433, 434)
  - `jobs_qube_bhg17_w8`: 41 Mathematik, Biologie, Chemie, Physik (411, 414)
  - `jobs_qube_bhg08_w8`: 25 Maschinen- und Fahrzeugtechnik (252)
  - `jobs_qube_bhg09_w8`: 26 Mechatronik, Energie, Elektro (261, 262, 263)
  - `jobs_qube_bhg07_w8`: 24 Metallerzeugung, Metallbau (245)
  - `jobs_qube_bhg10_w8`: 27 Technische F&E, Konstruktion, Produktionssteuerung (271, 273)
  - `jobs_qube_bhg06_w8`: 23 Papier, Druck, technische Mediengestaltung (232, 234)
  - `jobs_qube_bhg35_w8`: 92 Werbung, Marketing, Medienberufe (921, 922, 923, 924)
  - `jobs_qube_bhg37_w8`: 94 Darstellende und unterhaltende Berufe (945)
  - URL pattern: `https://www.bibb.de/dokumente/pdf/BHG-Dossier_BP_W8_<n>_<main group name>.pdf`. The full URLs are
    in the script and in the `source_projection` column.
- Level used: **3-digit** for all groups. The script checks that each set of six transcribed numbers appears, in
  order, in the PDF text.
- The QuBe data portal (bibb.de/de/qube_datenportal.php) is an interactive app. Its data comes through POST requests,
  which the fetch tool does not make, so it was not used.

## History (support): BA employment statistics

- Source: Bundesagentur fuer Arbeit, "Beschaeftigte nach Berufen (KldB 2010) (Quartalszahlen)", sheet
  "SVB - Tabelle I", column "Insgesamt". These are employees subject to social insurance, counted at the place of
  work, on **30 June 2021 to 2025**, for Germany (`bo-heft-d-0`) and Bayern (`bo-heft-09-0`). The files are
  `jobs_ba_bo_{d,09}_YYYY06`.
- URL: `https://statistik.arbeitsagentur.de/Statistikdaten/Detail/<YYYY06>/iiia6/beschaeftigung-sozbe-bo-heft/bo-heft-<d|09>-0-<YYYY06>-xlsx.xlsx?__blob=publicationFile&v=1`.
- The window starts in 2021 on purpose. The BA revised the KldB 2010 in January 2021, and the BA says earlier
  three-digit figures are "only partly comparable".

## How the programme values are computed

- "projected change %" is the mapping-weighted average of each group's change in demand from 2023 to 2035. QuBe
  publishes no 2035 value, so the 2035 value is the midpoint of 2030 and 2040. "projected change to 2030 %" uses the
  published 2030 value, and "projected change to 2040 %" is added.
- "employment trend %/yr" is the mapping-weighted average of each group's compound yearly change from June 2021 to
  June 2025. The Bavaria trend is computed the same way.
- Checks: the weights sum to 1 for all 32 programmes. One programme (Softwaretechnik | BA) was recomputed by hand.
  Three values were spot-checked against the source files (QuBe 434: 367 / 400 / 437; BA Germany 2025, group 431:
  311,667; BA Bayern 2021, group 263: 94,605).

## Limits

- **No published 2035 value.** The 2035 value is a straight-line midpoint between 2030 and 2040. The base year is 2023.
  The first graduates (about 2032) fall between the published years.
- **Rounding.** QuBe numbers are rounded to 1,000 persons. For small groups the change is uncertain by several
  percentage points. Group 411 Mathematik und Statistik (12,000) is the worst case: its +4 % to 2035 could be anywhere
  from about -4 % to +13 %. 923 Verlags- und Medienwirtschaft (37,000; -2.7 %, about -5 % to 0 %), 922
  Oeffentlichkeitsarbeit (46,000) and 414 Physik (49,000; +4.1 %, about +2 % to +6 %) also have wide bands.
- **What QuBe counts.** QuBe counts all employed people in an occupation, at all skill levels, including the
  self-employed and civil servants. It does not count graduate jobs only, and the dossiers do not split the
  three-digit groups by skill level. The projection is a baseline that continues current trends; it is not a
  forecast of shocks such as AI adoption.
- **Supply.** "supply" is QuBe's Erwerbspersonen for the occupation group, as in Tabelle 2. In that table, supply is
  close to demand (ratio 0.98 to 1.17), so it says little about shortages. The dossiers give adjusted vacancy search
  times as the shortage measure, and these were not used.
- **Germany only for the projection.** No three-digit QuBe projection for Bayern was used. Bayern appears only in the
  history.
- **Short history.** The history has five June values (four yearly steps), and the trend uses only the first and last
  value. It covers employees subject to social insurance only, so civil servants and the self-employed are missing.
  The BA counts and the QuBe counts are therefore not on the same base.
- **Physik (414) for Quantum Engineering.** The group covers all physics jobs, not quantum technology. Its German
  history (-0.2 %/yr) and its Bavarian history (+3.3 %/yr) point in different directions.
- **Programmes that look the same.** Programmes with the same groups and weights get identical values: the BA/MA
  pairs, and Data Science BA/MA versus Business Analytics & Data Science. This measure cannot tell them apart.
- The programme value is a weighted average of the group percentages, not the change of a weighted sum of jobs. Large
  and small groups count only by their mapping weight.
