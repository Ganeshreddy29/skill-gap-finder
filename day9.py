# Day 9: build a "role profile" for each role:
# what percent of that role's postings ask for each skill

import json

import pandas as pd


INPUT_FILE = "data/jobs_skills.csv"
SKILLS_FILE = "skills.json"
OUTPUT_FILE = "data/role_profiles.csv"


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# Function: turn text like "python;sql;excel" back into a list of skills
def text_to_list(text):
    # An empty cell gives an empty list (not [""])
    if text == "":
        return []
    return text.split(";")


# ---- Step 1: load the postings and rebuild the skill lists ----
heading("1. Load " + INPUT_FILE)
df = pd.read_csv(INPUT_FILE)
# Empty skills cells are read as NaN, so replace them with empty text first
df["skills"] = df["skills"].fillna("")
# Turn each text back into a list in a new column
df["skills_list"] = df["skills"].apply(text_to_list)
print("Postings:", len(df))
print(df[["role", "skills_list"]].head())


# ---- Step 2: postings per role ----
heading("2. Number of postings per role")
# value_counts counts how many rows have each role
role_counts = df["role"].value_counts()
print(role_counts)


# ---- Step 3: one row per (posting, skill) pair ----
heading("3. Explode: one row per (posting, skill)")
# explode puts each skill of a list on its own row (the other columns are copied)
pairs = df[["job_id", "role", "skills_list"]].explode("skills_list")
# Postings with no skills give one empty (NaN) row, so drop those rows
pairs = pairs.dropna(subset=["skills_list"])
# Rename the column to "skill", since each row now holds one skill
pairs = pairs.rename(columns={"skills_list": "skill"})
print("Rows after explode:", len(pairs))
print(pairs.head())


# ---- Step 4: count postings per role and skill ----
heading("4. Count postings per (role, skill)")
# nunique counts different job_ids, so each posting is counted only once per skill
profile = pairs.groupby(["role", "skill"])["job_id"].nunique().reset_index()
profile = profile.rename(columns={"job_id": "postings_with_skill"})
print(profile.head())


# ---- Step 5: total postings and percent ----
heading("5. Add total_postings and percent")
# map looks up each row's role in role_counts (from step 2)
profile["total_postings"] = profile["role"].map(role_counts)
# Percent of that role's postings that mention the skill, rounded to 1 decimal
profile["percent"] = (profile["postings_with_skill"] / profile["total_postings"] * 100).round(1)
print(profile.head())


# ---- Step 6: add each skill's category ----
heading("6. Add the category from " + SKILLS_FILE)
with open(SKILLS_FILE) as f:
    skills_data = json.load(f)
# Build a dictionary: skill -> category, e.g. "python" -> "programming"
skill_to_category = {}
for skill, info in skills_data.items():
    skill_to_category[skill] = info["category"]
# map looks up each row's skill in the dictionary
profile["category"] = profile["skill"].map(skill_to_category)
print("Skills without a category:", profile["category"].isna().sum())
print(profile.head())


# ---- Step 7: sort and show the top 10 skills per role ----
heading("7. Top 10 skills per role")
# Sort by role (A to Z), then percent (high to low)
profile = profile.sort_values(["role", "percent"], ascending=[True, False])
# unique() keeps the sorted order, so the roles come A to Z
for role in profile["role"].unique():
    print()
    print(role, "(" + str(role_counts[role]) + " postings)")
    # Keep only this role's rows; they are already sorted, so head(10) is the top 10
    role_rows = profile[profile["role"] == role]
    print(role_rows[["skill", "category", "postings_with_skill", "percent"]].head(10).to_string(index=False))


# ---- Step 8: save ----
heading("8. Save to " + OUTPUT_FILE)
# Put the columns in the wanted order
profile = profile[["role", "skill", "category", "postings_with_skill", "total_postings", "percent"]]
# index=False means don't save pandas' row numbers as an extra column
profile.to_csv(OUTPUT_FILE, index=False)
print("Saved shape:", profile.shape)


# ---- Step 9: quick checks ----
heading("9. Quick checks")


# Small helper function: print PASS or FAIL for one check
def check(name, ok):
    if ok:
        print("PASS:", name)
    else:
        print("FAIL:", name)


# Check 1: between() is True when 0 <= percent <= 100; all() needs every row to be True
check("every percent is between 0 and 100", profile["percent"].between(0, 100).all())

# Check 2: each row's total_postings must equal the count for its role from step 2
check("total_postings matches postings per role",
      (profile["total_postings"] == profile["role"].map(role_counts)).all())

# Check 3: every role from step 2 must have at least one row in the profile
roles_in_profile = set(profile["role"])
check("no role has an empty profile", set(role_counts.index) == roles_in_profile)
