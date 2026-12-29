# Build log

How the Skill Gap Finder was built, one day at a time: first the progress checklist, then what each day's script does. For a short overview of the project, see the [README](../README.md).

## Progress

- [x] Day 1: Python basics, Git and GitHub setup
- [x] Day 2: Sets, dictionaries, file reading, a first skill finder
- [x] Day 3: pandas basics, loading and cleaning a CSV
- [x] Day 4: collect job postings data
- [x] Day 5: clean and check the dataset
- [x] Day 6: build the skills list (skills.json)
- [x] Day 7: skill extractor with word boundaries
- [x] Day 8: check extractor accuracy
- [x] Day 9: role profiles (skill demand per role)
- [x] Day 10: charts and separating soft skills
- [x] Day 11: match score and skill gap
- [x] Day 12: learning roadmap data (roadmap.json)
- [x] Day 13: roadmap generator
- [x] Day 14: Streamlit app (part 1)
- [x] Day 15: Streamlit app (part 2): learning plan
- [x] Day 16: Streamlit app (part 3): polish
- [x] Day 17: deploy (requirements.txt + Streamlit Community Cloud)
- [x] Day 18: README, diagram and screenshots

## What Day 1 does

`day1.py` is a first practice script in plain Python. It has:

- a **list** of 5 skills, printed one by one with a loop
- `has_skill()`, which checks if a skill is in the list (capital letters are ignored)
- `match_percent()`, which gives the percent of a job's required skills that are in the list

It ends with a small example: 3 of 4 required skills are in the list, so the match is 75.0%.

## What Day 2 does

`day2.py` reads a job posting from `sample_posting.txt` and finds which known skills are mentioned in it. It uses:

- a **set** of known skills
- a **dictionary** of short names (for example, "ml" means "machine learning")
- **file reading** to load the posting

Known issue: "java" is wrongly found inside "javascript". This will be fixed on Day 7.

## What Day 3 does

`day3.py` loads 15 sample job postings from `jobs_sample.csv` into a pandas DataFrame and cleans them:

- shows the first rows, the shape and the missing values
- fills missing locations with "Unknown"
- removes duplicate rows
- counts postings per role and filters Data Analyst postings
- adds a lowercase description column and counts postings that mention SQL

## What Day 4 does

`day4.py` builds a small dataset of real job postings from the big Kaggle file:

- loads only the needed columns from `data/raw/postings.csv`
- drops rows with an empty title or description
- gives each posting a role (Data Analyst, ML Engineer, Java Developer, Web Developer) by matching keywords in the job title, without counting "JavaScript" jobs as Java
- removes duplicate postings
- keeps at most 60 random postings per role (`random_state=42`)
- saves the result to `data/jobs.csv` (240 postings, about 0.7 MB)

## What Day 5 does

`day5.py` checks and cleans `data/jobs.csv`:

- looks at description lengths, the shortest descriptions, the unique titles per role and one sample description per role
- cleans each description with `clean_text()` (lowercase, remove web links, newlines and extra spaces) into a new `desc_clean` column
- removes postings whose cleaned description is shorter than 200 characters
- removes "Online Data Analyst" search-rating gig jobs, which are not real analyst jobs
- saves the result to `data/jobs_clean.csv` (235 postings)

## What Day 6 does

`skills.json` is the list of skills the project looks for: 153 skills in 10 categories (programming, databases, data analysis, ML/AI, web frontend, web backend, Java ecosystem, cloud/DevOps, tools, soft skills). Each skill has a category and a list of aliases, which are other ways to write it (for example "powerbi" for "power bi").

`day6.py` loads `skills.json` and checks it:

- counts the skills, and the skills in each category
- checks that every skill name and alias is lowercase
- builds `alias_to_skill`, which maps every alias to its main skill, and checks that no alias belongs to two skills
- tests `get_main_skill()`, which turns an alias like "sklearn" into its main skill ("scikit-learn")

## What Day 7 does

`extractor.py` is a reusable module. Its function `extract_skills(text)` returns the skills from `skills.json` that appear in a text. It matches each alias only as a whole word, so "java" is no longer found inside "javascript" (the Day 2 bug), and it also works for skills with symbols like "c++", "c#" and ".net". Longer aliases are checked first, so "c" is not found inside "c++". Run `python3 extractor.py` to see a few examples.

`day7.py` uses `extract_skills()`:

- shows the old "in" check next to the new extractor for a few sentences
- runs 13 hand-written tests and prints PASS or FAIL for each
- finds the skills in all 235 postings in `data/jobs_clean.csv`, and prints the average number of skills per posting and the top 15 skills
- saves the result to `data/jobs_skills.csv`, with the skills stored as text like "python;sql;excel"

## What Day 8 does

`data/hand_tagged.json` holds 20 postings (5 per role, picked with `random_state=42`) and the skills each one really asks for. These labels were drafted by careful reading of each description with AI assistance, not by running the extractor. The file also lists the labeling rules, and real skills that are missing from `skills.json`.

`day8.py` compares what `extract_skills()` finds with these labels:

- shows, for each posting, the false positives (found but not really asked for) and the misses (asked for but not found)
- prints precision (correct / all found) and recall (correct / all real)
- prints the most common false positives and misses
- reviews risky short words (c, r, go, ai, excel, spring, react, spark, bootstrap, rag, sas) across all 235 postings, with examples

Results on the 20 hand-tagged postings:

| | Precision | Recall |
|---|---|---|
| Before fixes | 91.4% | 84.5% |
| After fixes | 92.5% | 86.0% |

Fixes made to `skills.json`: the aliases "c" and "go" were removed, because they mostly matched normal text (for example "c-suite" and "go above and beyond"). C and Go are now found through safer phrases like "c programming" and "golang". A few safe aliases were added: "statistical modeling", "unit test", "problem solver", "object oriented design" and "predictive models". The fixes were chosen while looking at these same 20 postings, so the after numbers are a little optimistic.

## What Day 9 does

`day9.py` builds a "role profile" for each of the 4 roles: what percent of that role's postings ask for each skill.

- loads `data/jobs_skills.csv` and turns the skills text back into a list
- counts postings per role
- uses `explode` to give each (posting, skill) pair its own row, then `groupby` to count the postings per role and skill (each posting counts once per skill)
- adds `total_postings`, `percent` (rounded to 1 decimal) and the skill's category from `skills.json`
- prints the top 10 skills per role
- saves the result to `data/role_profiles.csv` (330 rows: role, skill, category, postings_with_skill, total_postings, percent)
- runs 3 checks: every percent is between 0 and 100, total_postings matches the postings per role, and no role has an empty profile

## What Day 10 does

`day10.py` separates soft skills (like communication) from technical skills, and charts each role's top technical skills:

- loads `data/role_profiles.csv`
- splits it into technical skills (291 rows) and soft skills (39 rows), saved as `data/role_profiles_tech.csv` and `data/role_profiles_soft.csv`
- prints the top 10 technical skills and the top 5 soft skills for each role
- saves one horizontal bar chart per role in the `charts` folder (made with matplotlib)

![Data Analyst: top 10 technical skills](../charts/data_analyst.png)
![Java Developer: top 10 technical skills](../charts/java_developer.png)
![ML Engineer: top 10 technical skills](../charts/ml_engineer.png)
![Web Developer: top 10 technical skills](../charts/web_developer.png)

## What Day 11 does

`matcher.py` is a reusable module. Its function `match_skills(role, user_skills)` compares a user's skills with the top 20 technical skills of a role (from `data/role_profiles_tech.csv`) and returns one dictionary with:

- the recognised skills and the not recognised words. It reuses `alias_to_skill` from `extractor.py`, so "PowerBI", "ML" and "sklearn" become "power bi", "machine learning" and "scikit-learn". Capital letters and extra spaces are ignored. Main skill names also work, so "C" and "Go" are recognised even though their short aliases were removed on Day 8.
- the top 20 skills the user has, and recognised skills that are not in the top 20
- a **weighted score**: the sum of the percents of the skills they have, divided by the sum of the percents of all 20 skills, times 100. Skills that more postings ask for count more.
- a **simple score**: the number of skills they have, out of 20
- the missing skills, from most wanted to least, each with a priority: High (40% or more), Medium (20% to 40%) or Low (below 20%)
- the top 3 soft skills of the role

When two skills have the same percent, the one first in A to Z order comes first. This decides the 20th skill for ML Engineer and Web Developer. An unknown role raises a `ValueError`. Run `python3 matcher.py` to see a quick example.

`day11.py` uses `match_skills()`:

- prints the results for 3 example students (Data Analyst, Java Developer, ML Engineer)
- runs 13 tests with expected answers written by hand and prints PASS or FAIL for each

## What Day 12 does

`roadmap.json` holds learning roadmap data for 59 skills: the 56 skills that `matcher.py` can show as missing (the top 20 technical skills of the 4 roles, joined without repeats), plus 3 extra entries (json, linux, docker) that are only there as prerequisites. Each entry has:

- `level`: 1 = foundation (no prerequisites), 2 = needs a level 1 skill, 3 = needs a level 2 skill
- `hours`: about how long a beginner needs to learn the basics
- `prerequisites`: only the direct ones (spring boot needs spring, and spring needs java, so java is not listed under spring boot)
- `resources`: 1 or 2 free resources (official documentation or well-known free learning sites)
- `practice`: a mini-project idea to put on GitHub

**Note:** the levels, hours, prerequisites, resources and practice ideas were drafted with AI assistance. They are rough estimates, not measured facts. Every link was opened and checked on 23 December 2026, but websites can change.

`day12.py` checks `roadmap.json`:

- every skill `matcher.py` can show as missing has an entry
- every key is a main skill name in `skills.json`
- every entry has all 5 fields with the right types
- every prerequisite has its own entry and a lower level, which also makes loops (A needs B, B needs A) impossible
- an extra check: levels match the prerequisites, at most 3 prerequisites, practice ideas of at most 15 words, and no YouTube links

If every check passes, it also prints the skills per level, the 5 skills with the most hours, the total hours per role and the entry for spring boot:

| Role | Top 20 skills | With prerequisites outside the top 20 |
|---|---|---|
| Data Analyst | 516 hours | 576 hours |
| Java Developer | 482 hours | 555 hours |
| ML Engineer | 656 hours | 701 hours |
| Web Developer | 536 hours | 539 hours |

## What Day 13 does

`roadmap.py` is a reusable module. Its function `build_roadmap(role, user_skills, hours_per_week=10)` turns a student's skill gap into a step-by-step learning plan:

- uses `match_skills()` to find the missing top-20 skills
- adds the prerequisites the student does not have yet, and their prerequisites too, but never a skill the student already has
- puts the most wanted skills first: it goes through the missing skills from highest percent to lowest (ties A to Z). Just before each skill, it adds the prerequisites the student still needs, and their prerequisites too, lowest level first (same level: higher percent first, then A to Z; prerequisites outside the top 20 count as 0%). A skill that was already added as a prerequisite is not added again, and a top-20 skill added early this way (for example spring, before spring boot) keeps its own priority. Because every prerequisite has a lower level than the skill that needs it (the Day 12 rule), it always comes before that skill.
- gives each step its hours, priority (or "Prerequisite"), a reason (for example "Missing: wanted in 46.7% of postings" or "Needed before: spring boot"), resources, a practice idea, and the week to finish it by (the running total of hours divided by the hours per week, rounded up)
- raises a `ValueError` if `hours_per_week` is not a positive number, or if the role is unknown

Run `python3 roadmap.py` to see a quick example.

`day13.py` uses `build_roadmap()`:

- prints the plans for 2 example students: a Java Developer with java, git and sql at 10 hours a week (22 steps, 470 hours, about 47 weeks), and a Data Analyst with Python, Excel and SQL at 15 hours a week (18 steps, 491 hours, about 33 weeks)
- runs 10 tests with expected answers written by hand and prints PASS or FAIL for each

## What Day 14 does

`app.py` is the first part of the Streamlit web app. A student picks a role from a dropdown, types their skills separated by commas, and clicks "Find my skill gap". The app uses `match_skills()` from `matcher.py`, so it always gives the same answers as the scripts. It shows:

- how many real job postings the role is based on, and any words that were not recognised
- the weighted score and the simple score side by side
- the skills the student has, and their recognised skills that are not in the role's top 20 (these don't change the score)
- a table of the missing skills (skill, wanted in % of postings, priority), most wanted first
- the role's top 3 soft skills, and a short explanation of how the scores are worked out

If no skills are typed, it shows a friendly warning instead.

`day14.py` tests the app without opening a browser, using Streamlit's `AppTest`. It runs 5 tests with expected answers written by hand (the app loads, the same scores as `day11.py`, the "not recognised" note, the warning for no skills, and the missing skills table) and prints PASS or FAIL for each. It hides one harmless warning ("missing ScriptRunContext") that Streamlit prints every time `AppTest` starts the app.

## What Day 15 does

`app.py` now also shows a learning plan. The form has a new number box, "Hours you can study per week" (whole numbers from 1 to 40, default 10). When the button is clicked, the app calls `build_roadmap()` from `roadmap.py` once and uses its `match` part (the `match_skills()` result) for the Day 14 results, instead of calling `match_skills()` a second time. Below the Day 14 results, the "Your learning plan" section shows:

- the totals, for example "22 steps, 470 hours in total: about 47 weeks at 10 hours a week."
- a table of the steps (step, skill, priority, hours, finish week, reason)
- one expander per step, for example "Step 1: agile (finish by week 1)", with the reason, the free resources as clickable links, and the practice idea
- a short note that the roadmap data were drafted with AI assistance and are rough estimates

If there is nothing to learn, it shows a success message instead of the plan.

`day15.py` tests the app with `AppTest`, like `day14.py`. It runs 5 tests with expected answers written by hand from `day13.py`'s results (the hours box and its default, the Java Developer plan's totals and first step, the finish week of data analysis in the Data Analyst plan, the success message for a student with all 20 top skills, and the step expanders with their links) and prints PASS or FAIL for each. `day14.py` still passes without any changes.

## What Day 16 does

`app.py` gets 4 small improvements:

- **One success message:** a student with all 20 top skills now sees one green box (the learning plan's). The message under "Skills to learn" is plain text.
- **The role's chart:** under the "Skills to learn" table, the app shows the role's chart from `day10.py` (for example `charts/data_analyst.png`) with a short caption. The file is found from the folder of `app.py`, so it works from any folder.
- **A download button:** "Download my plan (CSV)", under the learning plan table, saves the plan with the same 6 columns as the table. The CSV text comes from `plan_to_csv(plan)`. Clicking the button does not rerun the app, so the results stay on the page.
- **A sidebar:** what the app does, how to use it in 3 steps, all 153 skills the app recognises grouped by their 10 categories (from `skills.json`, through `extractor.py`), and a link to this GitHub repository.

The page is now built by a function, `main()`, which runs only when Streamlit runs `app.py`. So other files can import `plan_to_csv()` and `chart_path()` from `app.py` without building the page.

`day16.py` tests the app with `AppTest`, like `day15.py`. It runs 5 tests with expected answers written by hand (the app loads and the sidebar has the GitHub link, exactly 1 success message for a student with all 20 top skills, the chart file exists for all 4 roles, `plan_to_csv()` for the Java Developer example, and the sidebar's skills list) and prints PASS or FAIL for each. `day14.py` and `day15.py` still pass, and no expected answer was changed. One line of `day15.py` (plus its comment) now looks for the step expanders only on the main page (`app.main.expander`), because the new sidebar expanders were counted too.

## What Day 17 does

Day 17 gets the app ready to deploy on Streamlit Community Cloud.

`requirements.txt` lists the packages the server must install. It has only the 2 that `app.py`, `roadmap.py`, `matcher.py` and `extractor.py` import: pandas and streamlit (their other imports, like `json` and `os`, are built into Python). Each one is pinned to the version the app was tested with, for example `streamlit==1.50.0`. Packages that only the day scripts use, like matplotlib, are left out.

`day17.py` is a deploy check. It prints PASS or FAIL for 4 checks:

- `requirements.txt` exists, and each package in it matches the installed version
- every file the app needs is tracked by git (`git ls-files`): the 4 Python files, `skills.json`, `roadmap.json`, `data/role_profiles_tech.csv`, `data/role_profiles_soft.csv` and the 4 charts
- nothing from `data/raw` is tracked by git
- `day14.py`, `day15.py` and `day16.py` still pass (it runs them and reads their "Passed X of Y" lines)

It also prints the Python version. The app was tested with Python 3.13.5.

## What Day 18 does

The README is now a short overview for visitors, with a diagram and screenshots of the live app. The progress checklist and the "What Day N does" sections moved from the README to this file. The old README had no Day 1 section, so that one was written on Day 18 from `day1.py`.

`day18.py` checks the README. It prints PASS or FAIL for 5 checks:

- the README has the live link
- every image in the README exists in the project
- every link in the README to a project file points to a file that exists
- this file has every "What Day N does" section from Day 1 to Day 17
- the README has a Mermaid block (the diagram)

## How to run the day scripts

```
python3 day1.py
python3 day2.py
python3 day3.py
python3 day4.py
python3 day5.py
python3 day6.py
python3 day7.py
python3 day8.py
python3 day9.py
python3 day10.py
python3 day11.py
python3 day12.py
python3 day13.py
python3 day14.py
python3 day15.py
python3 day16.py
python3 day17.py
python3 day18.py
```

The raw file (`data/raw/postings.csv`, about 500 MB) is not included in this repository because of its size. To run `day4.py`, download it from Kaggle and place it at `data/raw/postings.csv`.

`day10.py` also needs matplotlib (`python3 -m pip install matplotlib`).
