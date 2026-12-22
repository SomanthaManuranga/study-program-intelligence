# Programme to occupation-group mapping: the rule

Written before the mapping was made and before any employment or projection number was looked at.

## Purpose

The future job market of each programme is measured with the BIBB-IAB qualification and occupation projections
(QuBe). QuBe projects labour demand and supply by the 144 occupation groups (Berufsgruppen, 3-digit codes) of the
German Classification of Occupations KldB 2010 (BIBB project page https://www.bibb.de/de/11733.php). This rule fixes
which occupation groups stand for each programme, so that the groups cannot be chosen after seeing the numbers.

## Sources (classification lists only)

1. Occupation groups: Federal Employment Agency (BA), "Systematisches Verzeichnis KldB 2010 - ueberarbeitete
   Fassung 2020" (xlsx), sheet "Systematik_Langbezeichnungen", level KldB2010_3: 144 groups
   (https://statistik.arbeitsagentur.de/DE/Statischer-Content/Grundlagen/Klassifikationen/Klassifikation-der-Berufe/KldB2010-Fassung2020/Systematik-Verzeichnisse/Generische-Publikationen/Systematisches-Verzeichnis-KldB-2020.xlsx?__blob=publicationFile&v=1).
   Extract: data/interim/joint/kldb2010_berufsgruppen_3.csv (and the 4-digit subgroups).
2. Occupation titles: BA "Berufs- und Taetigkeitsverzeichnis" (alphabetical list of about 18,900 occupation titles,
   each with its 5-digit KldB code; the same titles BERUFENET uses)
   (https://statistik.arbeitsagentur.de/DE/Statischer-Content/Grundlagen/Klassifikationen/Klassifikation-der-Berufe/KldB2010-Fassung2020/Systematik-Verzeichnisse/Generische-Publikationen/Alphabetisches-Verzeichnis-Berufsbenennungen.xlsx?__blob=publicationFile&v=1).
   Extract: data/interim/joint/kldb2010_berufsbenennungen.csv.
   BERUFENET pages themselves are rendered by JavaScript; the fetched page holds no text, so the title list is used.

## Rule

1. A programme maps to the 1 to 3 occupation groups in which its graduates typically work.
2. The main group is the group of the programme's own graduate title in the BA title list (for example
   "Ingenieur/in - Automatisierungstechnik", "Informatiker/in (Hochschule) - Softwaretechnik"). Graduate titles are
   read at degree level (5th digit 3 or 4, specialist or expert), not trainee or technician titles.
3. Further groups (at most two) are added only if a typical graduate job of the programme, named as a title in the BA
   list, lies in another group. Each added group names its title in the reason.
4. Cross-cutting groups that every engineering or IT graduate can enter are not used: 711 management, 713 business
   organisation and strategy (incl. consulting), 714 office, 715 human resources, 721-723 finance and accounting,
   611-612 purchasing, sales and trade, 842-844 teaching and university teaching.
   Groups 271 (technical research and development) and 273 (technical production planning, quality assurance) are
   also cross-cutting and are used only when the BA list puts the programme's own graduate title there
   (for example "Berechnungsingenieur/in" in 271, "Ingenieur/in - Systems Engineering" in 273).
5. Weights by number of groups, main group first: one group 1.0; two groups 0.6 / 0.4; three groups 0.5 / 0.3 / 0.2.
   The order of the further groups follows how central the job is to the programme's content, judged from the group
   and title names.
6. A bachelor and a master of the same kind get the same groups and weights unless the BA list gives the master's
   graduates a different title. The reason says when groups are shared.
7. Every title quoted in a reason is checked against the BA list by code; a title that is not in the list is not used.

## Output

docs/joint_occupations.csv: programme, kldb3, occupation_group (BA long name), weight, reason, source (URL of the list
used). Titles used per programme, with their 5-digit codes: data/interim/joint/occ_titles_used.csv.
