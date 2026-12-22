# matcher.py: compare a user's skills with a role's profile,
# and give a match score and a skill gap.
# Other files can use it with:  from matcher import match_skills

import os

import pandas as pd

# Reuse the alias dictionary and the skills dictionary from extractor.py
from extractor import alias_to_skill, skills


# Find the data files from the folder of this file, so it works from any folder
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))
TECH_FILE = os.path.join(THIS_FOLDER, "data", "role_profiles_tech.csv")
SOFT_FILE = os.path.join(THIS_FOLDER, "data", "role_profiles_soft.csv")

# How many top technical skills of a role we compare with
TOP_N = 20

# Load the technical and soft skill profiles (made by day10.py)
tech = pd.read_csv(TECH_FILE)
soft = pd.read_csv(SOFT_FILE)

# Lookup for user input: every alias -> its main skill.
# dict() makes a copy, so extractor's own dictionary is not changed.
skill_lookup = dict(alias_to_skill)
# Also add every main skill name, because "c" and "go" are not in their own alias lists
for skill in skills:
    skill_lookup[skill] = skill


# Function: clean one word the user typed
def clean_word(word):
    # lower() ignores capital letters; split() + join() turns extra spaces into one space
    return " ".join(word.lower().split())


# Function: how important is a missing skill, based on its percent
def get_priority(percent):
    if percent >= 40:
        return "High"
    elif percent >= 20:
        return "Medium"
    else:
        return "Low"


# Function: compare the user's skills with the top technical skills of one role
def match_skills(role, user_skills):
    # Stop with a clear message if the role is not in the data
    roles = list(tech["role"].unique())
    if role not in roles:
        raise ValueError("Unknown role: '" + role + "'. Choose one of: " + ", ".join(roles))

    # Allow one text like "python, sql" too: split it at the commas
    if isinstance(user_skills, str):
        user_skills = user_skills.split(",")

    # This role's technical skills, highest percent first (same percent: A to Z)
    role_tech = tech[tech["role"] == role]
    role_tech = role_tech.sort_values(["percent", "skill"], ascending=[False, True])
    # Keep only the top 20
    top = role_tech.head(TOP_N)

    # ---- Split the user's words into recognised skills and not recognised words ----
    recognised = []
    not_recognised = []
    for word in user_skills:
        word = clean_word(word)
        # Skip empty words, like "" or "   "
        if word == "":
            continue
        if word in skill_lookup:
            # Turn the alias into the main skill name, e.g. "sklearn" -> "scikit-learn"
            skill = skill_lookup[word]
            # Keep each skill only once
            if skill not in recognised:
                recognised.append(skill)
        else:
            if word not in not_recognised:
                not_recognised.append(word)

    # ---- Compare with the top 20 ----
    # True for each top-20 row whose skill the user has
    has_skill = top["skill"].isin(recognised)
    have_rows = top[has_skill]
    # ~ means "not": the top-20 rows the user does not have
    missing_rows = top[~has_skill]
    have = list(have_rows["skill"])

    # Recognised skills that are not in this role's top 20 (they don't change the score)
    top_names = list(top["skill"])
    other_skills = []
    for skill in recognised:
        if skill not in top_names:
            other_skills.append(skill)

    # ---- Scores ----
    # Weighted: skills that more postings ask for count more
    have_sum = float(have_rows["percent"].sum())
    top_sum = float(top["percent"].sum())
    weighted_score = round(have_sum / top_sum * 100, 1)
    # Simple: every top skill counts the same
    simple_score = round(len(have_rows) / len(top) * 100, 1)

    # ---- Missing skills with a priority ----
    # missing_rows is already sorted from highest percent to lowest
    missing = []
    for index, row in missing_rows.iterrows():
        # float() turns pandas' number type into a normal Python number
        percent = float(row["percent"])
        missing.append({"skill": row["skill"], "percent": percent, "priority": get_priority(percent)})

    # ---- Top 3 soft skills of this role ----
    role_soft = soft[soft["role"] == role]
    role_soft = role_soft.sort_values(["percent", "skill"], ascending=[False, True])
    top_soft_skills = list(role_soft["skill"].head(3))

    # Every role row has the same total_postings, so take the first one
    total_postings = int(top["total_postings"].iloc[0])

    # Return everything in one dictionary
    return {
        "role": role,
        "total_postings": total_postings,
        "recognised": recognised,
        "not_recognised": not_recognised,
        "have": have,
        "missing": missing,
        "other_skills": other_skills,
        "weighted_score": weighted_score,
        "simple_score": simple_score,
        "top_soft_skills": top_soft_skills,
    }


# Quick example: this part runs only when we start this file directly (python3 matcher.py)
if __name__ == "__main__":
    result = match_skills("Data Analyst", ["Python", "PowerBI", "sql", "juggling"])
    print("Role:", result["role"])
    print("Recognised:", result["recognised"])
    print("Not recognised:", result["not_recognised"])
    print("Have:", result["have"])
    print("Weighted score:", result["weighted_score"])
    print("Simple score:", result["simple_score"])
    # [:3] means only the first 3 items
    print("Top 3 missing:", result["missing"][:3])
    print("Top soft skills:", result["top_soft_skills"])
