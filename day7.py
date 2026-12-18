# Day 7: use the skill extractor (extractor.py) on test sentences and real job postings

import pandas as pd

# Import our own function (and the alias dictionary) from extractor.py
from extractor import extract_skills, alias_to_skill


INPUT_FILE = "data/jobs_clean.csv"
OUTPUT_FILE = "data/jobs_skills.csv"


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# Function: the OLD Day 2 way. It only checks if the alias text is anywhere
# inside the text, so it also finds "java" inside "javascript".
def old_find_skills(text):
    text = text.lower()
    found = []
    for alias in alias_to_skill:
        # Simple "in" check: no word boundaries
        if alias in text:
            skill = alias_to_skill[alias]
            if skill not in found:
                found.append(skill)
    return sorted(found)


# ---- Step 1: old result vs new result ----
heading("1. Day 2 bug check: old 'in' check vs new extractor")
sentences = [
    "we use javascript daily",
    "strong html and css skills",
    "experience with c++ and .net",
    "knowledge of r and sql",
]
for sentence in sentences:
    print()
    print("Text:", sentence)
    print("  old:", old_find_skills(sentence))
    print("  new:", extract_skills(sentence))


# ---- Step 2: tests with expected answers written by hand ----
heading("2. Tests (expected skills written by hand)")
# Each test is a pair: (sentence, list of skills that SHOULD be found)
tests = [
    # javascript vs java
    ("we need a javascript developer", ["javascript"]),
    ("java and javascript are different", ["java", "javascript"]),
    # html vs ml
    ("build pages with html and css", ["html", "css"]),
    ("experience in ml and html", ["machine learning", "html"]),
    # c++, c# and .net (symbols at the start or end of the skill)
    ("strong c++ skills required", ["c++"]),
    ("we use c# for backend services", ["c#"]),
    ("experience with .net and asp.net core", [".net"]),
    # skill at the very start, and at the very end, of the sentence
    ("python is required", ["python"]),
    ("the main tool is sql", ["sql"]),
    # alias -> main skill
    ("dashboards in powerbi", ["power bi"]),
    # "js" inside "node.js" / "react.js" should not count as javascript
    ("node.js and react.js experience", ["node.js", "react"]),
    # "sql" inside "no-sql" should not count as sql
    ("experience with no-sql databases", ["nosql"]),
    # capital letters and punctuation
    ("Must know Python, SQL and Excel.", ["python", "sql", "excel"]),
]

# Count how many tests pass
passed = 0
# "for sentence, expected in tests" takes the two parts of each pair
for sentence, expected in tests:
    result = extract_skills(sentence)
    # extract_skills returns a sorted list, so sort the expected list too before comparing
    if result == sorted(expected):
        print("PASS:", sentence)
        passed = passed + 1
    else:
        print("FAIL:", sentence)
        print("      expected:", sorted(expected))
        print("      got:     ", result)

print()
print("Passed", passed, "of", len(tests), "tests")


# ---- Step 3: run the extractor on every posting ----
heading("3. Extract skills from every posting")
df = pd.read_csv(INPUT_FILE)
# Run extract_skills on each cleaned description; each cell becomes a list of skills
df["skills"] = df["desc_clean"].apply(extract_skills)
print("Postings:", len(df))
print(df[["title", "skills"]].head())


# ---- Step 4: number of skills per posting ----
heading("4. Number of skills per posting")
# len gives the number of skills in each list
df["num_skills"] = df["skills"].apply(len)
print("Average skills per posting:", round(df["num_skills"].mean(), 1))
# (df["num_skills"] == 0) is True for postings with no skills; sum() counts the Trues
print("Postings with 0 skills:", (df["num_skills"] == 0).sum())


# ---- Step 5: top 15 skills ----
heading("5. Top 15 skills (number of postings that mention each skill)")
# explode puts each skill of a list on its own row, then value_counts counts them
top_skills = df["skills"].explode().value_counts().head(15)
print(top_skills)


# ---- Step 6: save ----
heading("6. Save to " + OUTPUT_FILE)
# Make a copy, so df keeps the skills as lists
df_to_save = df.copy()
# Turn each list into one text with ";" between skills, e.g. "python;sql;excel"
df_to_save["skills"] = df_to_save["skills"].str.join(";")
# index=False means don't save pandas' row numbers as an extra column
df_to_save.to_csv(OUTPUT_FILE, index=False)
print("Saved shape:", df_to_save.shape)
