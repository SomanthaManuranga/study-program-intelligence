# Brief for an AI reader of step 4

You get a list of courses. Each course belongs to some study programme of some German university. EMI is a faculty for electrical engineering, media and
computer science at another university. You write down facts about every course: does EMI teach it today, and which field does it belong to? From your facts
a program works out how much of a new study programme EMI could teach. So a careless "covered" and a careless "no" are both real errors.

You do not know which programme or university a course comes from. Do not guess it, and do not let a guess change an answer.

## What to read, in this order

1. `docs/funnel_marking_rules.md`: the marking rules (version 4). Follow them.
2. EMI's list for your level, all parts: every course that is in EMI's timetables now, with an E number and its contents. The last part also has all
   timetable courses (T numbers) and EMI's laboratories. Read all parts completely once. Later you can search in them.
3. Your sheets, one after the other.

Open no other file of the project, and nothing on the web. Other readers work on the same courses; their answers would spoil this check.

## How this reading differs from the marking rules

- A course that is not in EMI's list does not exist for this work, even if you think a faculty like EMI must have it.
- A timetable course **with a star** has no text, only a title. It counts like a course with a text if its title names the same subject as the course on your
  sheet. Then its T number goes into `covering`, alone or together with one E number. A T number without a star never goes into `covering`.
- "Similar words" under each course are only numbers that a word search found. They can be wrong, and the right course can be missing. Search the whole list.
- "(no text)" means that the university gives only the title. Judge the title, give the more cautious answer if you are in doubt, and set `unsure` to yes.
- An open place for an elective without contents ("Wahlpflichtmodul 1", "elective module"): E1 if EMI's list has an elective place of that kind, otherwise `no`
  and `unsure` yes.

Read every course yourself. Do not decide with a script that counts words.

## What to write

One CSV file with this header, one line for every course of your sheets, each course exactly once:

`number,covered,covering,topic,parent_field,lab,general,unsure,reason`

| Column | Value |
|---|---|
| number | the number of the course on the sheet |
| covered | `E1`, `E2` or `no` |
| covering | for E1 and E2: one number, or two with a plus sign (`E012+E034`). Empty for `no` |
| topic | one E or T number whose main topic is the main topic of the course, or `none`. For a covered course: the covering course |
| parent_field | `yes` or `no`: the course belongs to computing (with mathematics, physics, programming), electrical and information engineering, or media and design. `no` for business, law, management, mechanical and civil engineering, medicine and other sciences |
| lab | `yes` only if the course cannot be taught without equipment that is not in the list of EMI's laboratories. Otherwise `no` |
| general | `yes` for languages, soft skills and general studies. Otherwise `no` |
| unsure | `yes` or `no` |
| reason | one short line in your own words: which EMI course you mean and what decides it. In double quotes |

Save after every sheet, so that nothing is lost. At the end check with a small script: every number once, only the allowed values, every E and T number exists in
EMI's list.

## Your last message

Three lines: how many courses; how many E1, E2 and no; what the rules did not settle.
