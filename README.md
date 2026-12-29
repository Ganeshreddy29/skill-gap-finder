# Skill Gap Finder

A web app that compares your skills with real job postings, shows which skills you are missing, and builds a step-by-step plan to learn them.

**Try it live: [skill-gap-finder.streamlit.app](https://skill-gap-finder.streamlit.app)**

## Screenshots

Example: a Data Analyst student who knows SQL, Excel and Python. The weighted score is 33.5%, and the simple score is 15.0% (3 of the role's top 20 skills).

![The app showing the match scores and the table of skills to learn](docs/images/app_scores.png)

Their learning plan, at 10 hours a week:

![The app showing the learning plan table](docs/images/app_plan.png)

## Features

- **Match score:** pick one of 4 roles (Data Analyst, Java Developer, ML Engineer or Web Developer) and type your skills. Skills that more postings ask for count more.
- **Skill gap:** your missing skills, most wanted first, each with a High, Medium or Low priority.
- **Learning plan:** steps in the right order, with hours, a finish week, free resources and a practice idea for each one.
- **Flexible input:** the app knows 153 skills and other ways to write them, like "powerbi" or "sklearn".
- **Chart and download:** see the role's top 10 technical skills, and save your plan as a CSV file.

## How it works

```mermaid
flowchart TD
    raw["Raw Kaggle postings<br/>data/raw/postings.csv"]
    clean["Pick 4 roles and clean the text<br/>day4.py, day5.py"]
    extract["Find the skills in each posting<br/>day7.py, extractor.py"]
    profiles["Build the role profiles<br/>day9.py, day10.py"]
    match["Match score and skill gap<br/>matcher.py"]
    plan["Learning plan<br/>roadmap.py"]
    app["Streamlit app<br/>app.py"]
    cloud["Live on Streamlit<br/>Community Cloud"]
    skills[("Skills list<br/>skills.json")]
    roadmap[("Roadmap data<br/>roadmap.json")]

    raw --> clean
    clean -->|data/jobs_clean.csv| extract
    skills --> extract
    extract -->|data/jobs_skills.csv| profiles
    profiles -->|data/role_profiles_tech.csv<br/>data/role_profiles_soft.csv| match
    match --> plan
    roadmap --> plan
    plan --> app
    app --> cloud
```

The day scripts run once and turn the raw postings (about 500 MB, not in this repository) into small CSV files. A role profile is the percent of a role's postings that ask for each skill. When you use the app, `matcher.py` compares your skills with the role's top 20 technical skills. Then `roadmap.py` puts the missing ones in learning order, with prerequisites first.

## Tech stack

- **Python** and **pandas**: cleaning the data and building the role profiles
- **Regex**: finding skills as whole words, so "java" is not found inside "javascript"
- **matplotlib**: the charts
- **Streamlit** and **Streamlit Community Cloud**: the web app and its hosting
- **git** and **GitHub**: version control

## Results

The skill extractor was compared with a small hand-checked set of 20 postings (5 per role):

| Precision | Recall |
|---|---|
| 92.5% | 86.0% |

So 92.5% of the skills it found were really asked for, and it found 86.0% of the skills that were asked for. The set is small, and some fixes were chosen while looking at these same postings, so the numbers may be a bit optimistic.

## Honest notes

- The hand-checked labels and the roadmap data (levels, hours, prerequisites, resources and practice ideas) were drafted with AI assistance. The hours are rough estimates, not measured facts.
- The data is from 2023-2024 job postings, so what companies ask for may have changed.
- It covers 4 roles, with 57 to 60 postings each (235 in total).

## Run it locally

```
git clone https://github.com/Ganeshreddy29/skill-gap-finder.git
cd skill-gap-finder
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

The app opens in your browser (usually at http://localhost:8501). Press Ctrl+C in the terminal to stop it. It was tested with Python 3.13.5.

To run the tests:

```
python3 day14.py
python3 day15.py
python3 day16.py
python3 day17.py
```

`day14.py` to `day16.py` test the app without opening a browser. `day17.py` runs those three again and checks that the app is ready to deploy.

## Project structure

- [app.py](app.py): the Streamlit app
- [matcher.py](matcher.py): the match score and the skill gap
- [roadmap.py](roadmap.py): the learning plan
- [extractor.py](extractor.py): finds skills in text
- [skills.json](skills.json): 153 skills in 10 categories, with other ways to write them
- [roadmap.json](roadmap.json): hours, prerequisites, free resources and practice ideas for 59 skills
- [requirements.txt](requirements.txt): the packages the app needs
- [data/](data): the cleaned postings, the role profiles and the hand-checked labels
- [charts/](charts): one chart per role
- [docs/](docs): the build log and the screenshots
- `day1.py` to `day18.py`: one script per day, for the data steps, the checks and the tests

## Future ideas

- Add more roles
- Try spaCy for better skill extraction
- Use newer job postings
- Check the extractor on a bigger hand-checked set

## Data credit

The job postings come from the Kaggle dataset ["LinkedIn Job Postings (2023-2024)"](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings) by Arsh Koneru, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The CSV files in `data/` were made from a small part of it.

## Build log

This project was built one day at a time. The full log is in [docs/build_log.md](docs/build_log.md).
