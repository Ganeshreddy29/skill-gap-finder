# roadmap.py: turn a student's skill gap into a step-by-step learning plan.
# Other files can use it with:  from roadmap import build_roadmap

# json reads roadmap.json, math gives ceil (round up), os builds the file path
import json
import math
import os

# Reuse match_skills from matcher.py (missing skills, percents, priorities)
from matcher import match_skills


# Find roadmap.json in the same folder as this file, so it works from any folder
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))
ROADMAP_FILE = os.path.join(THIS_FOLDER, "roadmap.json")

# Load roadmap.json into a dictionary: skill -> {"level", "hours", "prerequisites", "resources", "practice"}
with open(ROADMAP_FILE, "r", encoding="utf-8") as file:
    roadmap_data = json.load(file)


# Function: the sort order for a group of prerequisites: level (lowest first),
# then percent (high first), then skill (A to Z).
# The minus sign turns "high percent first" into "small number first", so one sort does all three.
def step_order(step):
    return (step["level"], -step["percent"], step["skill"])


# Function: make one step dictionary
# ("step", "week" and the reason of a prerequisite are filled in at the end)
def make_step(skill, percent, priority):
    entry = roadmap_data[skill]
    if priority == "Prerequisite":
        reason = ""
    else:
        reason = "Missing: wanted in " + str(percent) + "% of postings"
    return {
        "step": 0,
        "skill": skill,
        "level": entry["level"],
        "hours": entry["hours"],
        "percent": percent,
        "priority": priority,
        "reason": reason,
        "resources": entry["resources"],
        "practice": entry["practice"],
        "week": 0,
    }


# Function: the prerequisites of a skill that are still needed, and their prerequisites too.
# Leaves out skills the student has and skills already in the plan.
def needed_prerequisites(skill, have, planned):
    found = []
    # Start with the skill's own prerequisites. The loop also visits the ones
    # added during the loop, so prerequisites of prerequisites are found too.
    to_check = list(roadmap_data[skill]["prerequisites"])
    for prereq in to_check:
        if prereq in have or prereq in planned or prereq in found:
            continue
        found.append(prereq)
        # Also check this prerequisite's own prerequisites
        for next_prereq in roadmap_data[prereq]["prerequisites"]:
            to_check.append(next_prereq)
    return found


# Function: build a step-by-step learning plan for one student
def build_roadmap(role, user_skills, hours_per_week=10):
    # Stop with a clear message if hours_per_week is not a positive number
    # (type() == int or float rejects text like "10", and also True and False)
    if type(hours_per_week) not in [int, float] or hours_per_week <= 0:
        raise ValueError("hours_per_week must be a positive number, not " + repr(hours_per_week))

    # Missing top-20 skills (with percent and priority) and recognised skills.
    # An unknown role raises a ValueError inside match_skills.
    match = match_skills(role, user_skills)
    have = match["recognised"]

    # Remember the percent and priority of every missing top-20 skill
    percent_of = {}
    priority_of = {}
    for item in match["missing"]:
        percent_of[item["skill"]] = item["percent"]
        priority_of[item["skill"]] = item["priority"]

    # ---- Build the plan ----
    # Why every prerequisite still comes before the skill that needs it:
    # when a skill is added, each of its prerequisites is either a skill the student has,
    # a skill already in the plan (so it was added earlier), or one of the prerequisites
    # added just before it. Those are sorted lowest level first, and a prerequisite always
    # has a LOWER level than the skill that needs it (the Day 12 rule), so inside that group
    # each prerequisite also comes after its own prerequisites.
    steps = []
    # The names of the skills already in the plan
    planned = []
    # match_skills gives the missing skills from highest percent to lowest (ties A to Z)
    for item in match["missing"]:
        skill = item["skill"]
        # Already added earlier as a prerequisite of another skill? Then don't add it again
        if skill in planned:
            continue

        # First: the prerequisites still needed (and theirs), lowest level first.
        # get() gives percent 0 and "Prerequisite" to skills that are not in the top 20.
        prereq_steps = []
        for prereq in needed_prerequisites(skill, have, planned):
            prereq_steps.append(make_step(prereq, percent_of.get(prereq, 0), priority_of.get(prereq, "Prerequisite")))
        prereq_steps = sorted(prereq_steps, key=step_order)
        for step in prereq_steps:
            steps.append(step)
            planned.append(step["skill"])

        # Then: the skill itself
        steps.append(make_step(skill, item["percent"], item["priority"]))
        planned.append(skill)

    # ---- Reasons for the extra prerequisites ----
    for step in steps:
        if step["priority"] == "Prerequisite":
            # Find every skill in the plan that needs this one
            needed_by = []
            for other in steps:
                if step["skill"] in roadmap_data[other["skill"]]["prerequisites"]:
                    needed_by.append(other["skill"])
            step["reason"] = "Needed before: " + ", ".join(needed_by)

    # ---- Step numbers and weeks ----
    running_total = 0
    number = 1
    for step in steps:
        step["step"] = number
        # Keep a running total of hours
        running_total = running_total + step["hours"]
        # The week this step should be finished by: total hours so far / hours per week, rounded up
        step["week"] = math.ceil(running_total / hours_per_week)
        number = number + 1

    # Return everything in one dictionary
    return {
        "role": role,
        "hours_per_week": hours_per_week,
        "match": match,
        "steps": steps,
        "total_hours": running_total,
        "total_weeks": math.ceil(running_total / hours_per_week),
    }


# Quick example: this part runs only when we start this file directly (python3 roadmap.py)
if __name__ == "__main__":
    plan = build_roadmap("Web Developer", ["HTML", "CSS", "JavaScript"], hours_per_week=10)
    for step in plan["steps"][:5]:
        print(step["step"], step["skill"], "- level", step["level"], "-", step["hours"], "hours -", step["reason"])
    print("Total:", plan["total_hours"], "hours, about", plan["total_weeks"], "weeks")
