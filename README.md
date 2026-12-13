# Skill Gap Finder for Placements

A Python + pandas + Streamlit app that compares your skills with company job requirements and shows which skills you are missing for placements.

## Progress

- [x] Day 1: Python basics, Git and GitHub setup
- [x] Day 2: Sets, dictionaries, file reading, a first skill finder
- [ ] Day 3: pandas basics

## What Day 2 does

`day2.py` reads a job posting from `sample_posting.txt` and finds which known skills are mentioned in it. It uses:

- a **set** of known skills
- a **dictionary** of short names (for example, "ml" means "machine learning")
- **file reading** to load the posting

Known issue: "java" is wrongly found inside "javascript". This will be fixed on Day 7.

## How to run

```
python3 day2.py
```