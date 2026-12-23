# Day 12: check the learning roadmap data (roadmap.json)

import json

import pandas as pd

# Reuse the skills dictionary from extractor.py, and match_skills from matcher.py
from extractor import skills
from matcher import match_skills


ROADMAP_FILE = "roadmap.json"
# The 4 roles (from day4.py)
ROLES = ["Data Analyst", "Java Developer", "ML Engineer", "Web Developer"]
# The 5 fields every roadmap entry must have
FIELDS = ["level", "hours", "prerequisites", "resources", "practice"]


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# Each check adds a pair (check name, True or False) to this list
results = []


# Small helper function: print the problems a check found, and save the result
def report(name, problems):
    if len(problems) == 0:
        print("No problems found.")
    for problem in problems:
        print("  problem:", problem)
    # The check passes only when there are no problems
    results.append((name, len(problems) == 0))


# ---- Step 1: load roadmap.json ----
heading("1. Load " + ROADMAP_FILE)
with open(ROADMAP_FILE, encoding="utf-8") as file:
    roadmap = json.load(file)
print("Skills in roadmap.json:", len(roadmap))


# ---- Step 2: every top-20 skill has an entry ----
heading("2. Every top-20 skill has an entry")
# match_skills(role, []) returns all 20 top skills as "missing", in matcher.py's order
top20 = {}
for role in ROLES:
    result = match_skills(role, [])
    names = []
    for item in result["missing"]:
        names.append(item["skill"])
    top20[role] = names

# Join the 4 lists into one set (a set keeps each skill only once)
needed = set()
for role in ROLES:
    needed.update(top20[role])
print("Skills that need a roadmap:", len(needed))

# Entries that are not top-20 skills were added only as prerequisites
extra_entries = []
for skill in roadmap:
    if skill not in needed:
        extra_entries.append(skill)
print("Extra entries (prerequisites only):", sorted(extra_entries))

problems = []
# sorted() goes through the skills A to Z
for skill in sorted(needed):
    if skill not in roadmap:
        problems.append("no entry for '" + skill + "'")
report("every top-20 skill has an entry", problems)


# ---- Step 3: every key is a main skill in skills.json ----
heading("3. Every key is a main skill name in skills.json")
problems = []
for skill in roadmap:
    if skill not in skills:
        problems.append("'" + skill + "' is not a main skill in skills.json")
report("every key is a main skill name in skills.json", problems)


# ---- Step 4: every entry has all 5 fields with the right types ----
heading("4. Every entry has all 5 fields with the right types")
problems = []
for skill, entry in roadmap.items():
    # First find any missing fields
    missing_fields = []
    for field in FIELDS:
        if field not in entry:
            missing_fields.append(field)
    if len(missing_fields) > 0:
        problems.append(skill + ": missing " + ", ".join(missing_fields))
        # Skip the type checks for this entry, and go on to the next one
        continue

    # level: the whole number 1, 2 or 3 (type() == int rejects 1.0 and "1")
    if type(entry["level"]) != int or entry["level"] not in [1, 2, 3]:
        problems.append(skill + ": level must be 1, 2 or 3")
    # hours: a whole number above 0
    if type(entry["hours"]) != int or entry["hours"] <= 0:
        problems.append(skill + ": hours must be a positive whole number")
    # prerequisites: a list
    if type(entry["prerequisites"]) != list:
        problems.append(skill + ": prerequisites must be a list")
    # resources: a list of 1 or 2 items, each with a name and a url starting with https://
    resources = entry["resources"]
    if type(resources) != list or len(resources) not in [1, 2]:
        problems.append(skill + ": resources must be a list of 1 or 2 items")
    else:
        for resource in resources:
            if type(resource) != dict or "name" not in resource or "url" not in resource:
                problems.append(skill + ": every resource needs a name and a url")
            elif not str(resource["url"]).startswith("https://"):
                problems.append(skill + ": url does not start with https:// (" + str(resource["url"]) + ")")
    # practice: text that is not empty
    if type(entry["practice"]) != str or entry["practice"].strip() == "":
        problems.append(skill + ": practice must be text")
report("every entry has all 5 fields with the right types", problems)


# ---- Step 5: every prerequisite has its own entry and a lower level ----
heading("5. Every prerequisite has its own entry and a lower level")
# This rule also makes loops impossible. A loop like "A needs B, B needs A" would need
# B's level to be lower than A's AND A's level to be lower than B's, which can't both be true.
# Longer loops (A needs B, B needs C, C needs A) fail the same way: the level goes down
# at every step, so it can never come back to where it started.
problems = []
for skill, entry in roadmap.items():
    # get() gives a default value if the field is missing (step 4 already reports that)
    for prereq in entry.get("prerequisites", []):
        if prereq not in roadmap:
            problems.append(skill + ": prerequisite '" + prereq + "' has no entry")
        elif roadmap[prereq].get("level", 0) >= entry.get("level", 0):
            problems.append(skill + " (level " + str(entry.get("level")) + ") needs '" + prereq
                            + "' (level " + str(roadmap[prereq].get("level")) + "), which is not lower")
report("every prerequisite has its own entry and a lower level", problems)


# ---- Step 5b: extra check for the other rules of roadmap.json ----
heading("5b. Extra check: the other rules for roadmap.json")
problems = []
for skill, entry in roadmap.items():
    prereqs = entry.get("prerequisites", [])
    level = entry.get("level")

    # At most 3 prerequisites
    if len(prereqs) > 3:
        problems.append(skill + ": more than 3 prerequisites")

    # Level 1 = no prerequisites. Level 2 or 3 = 1 more than its highest prerequisite.
    if len(prereqs) == 0 and level != 1:
        problems.append(skill + ": has no prerequisites, so its level must be 1")
    prereq_levels = []
    for prereq in prereqs:
        if prereq in roadmap:
            prereq_levels.append(roadmap[prereq].get("level", 0))
    if len(prereq_levels) > 0 and level != max(prereq_levels) + 1:
        problems.append(skill + ": level should be " + str(max(prereq_levels) + 1)
                        + " (1 more than its highest prerequisite)")

    # practice: at most 15 words (split() cuts the text into words)
    if len(str(entry.get("practice", "")).split()) > 15:
        problems.append(skill + ": practice has more than 15 words")

    # No YouTube links
    for resource in entry.get("resources", []):
        # Skip resources that are not a {name, url} dictionary (step 4 already reports those)
        if type(resource) != dict:
            continue
        url = str(resource.get("url", ""))
        if "youtube.com" in url or "youtu.be" in url:
            problems.append(skill + ": YouTube link " + url)
report("levels match prerequisites, at most 3 prerequisites, practice at most 15 words, no YouTube links", problems)


# ---- Steps 6 to 8 use the data, so they only run when every check passed ----
all_passed = True
for name, ok in results:
    if not ok:
        all_passed = False

if all_passed:
    # ---- Step 6: skills per level, and the 5 skills with the most hours ----
    heading("6. Skills per level, and the 5 skills with the most hours")
    # One row per skill: the index is the skill name, and the columns are the 5 fields
    table = pd.DataFrame.from_dict(roadmap, orient="index")
    # Move the skill names from the index into a normal column called "skill"
    table = table.rename_axis("skill").reset_index()

    # value_counts counts the skills at each level; sort_index puts levels in order 1, 2, 3
    print(table["level"].value_counts().sort_index())
    print()

    # Most hours first; same hours: A to Z
    top5 = table.sort_values(["hours", "skill"], ascending=[False, True]).head(5)
    print(top5[["skill", "level", "hours"]].to_string(index=False))
    # Say so if other skills have the same hours as the 5th one
    fifth_hours = top5["hours"].iloc[-1]
    same_hours = (table["hours"] == fifth_hours).sum() - (top5["hours"] == fifth_hours).sum()
    if same_hours > 0:
        print("Note:", same_hours, "more skills also have", fifth_hours, "hours")

    # ---- Step 7: total hours per role ----
    heading("7. Total hours to learn each role's top 20 skills")
    for role in ROLES:
        # Add up the hours of the role's 20 top skills
        total = 0
        for skill in top20[role]:
            total = total + roadmap[skill]["hours"]

        # Also find prerequisites outside the top 20, and their prerequisites.
        # The loop also visits skills that are added during the loop,
        # so prerequisites of prerequisites are found too.
        to_learn = list(top20[role])
        for skill in to_learn:
            for prereq in roadmap[skill]["prerequisites"]:
                if prereq not in to_learn:
                    to_learn.append(prereq)
        # The skills after the first 20 are the extra prerequisites
        extra = to_learn[len(top20[role]):]
        extra_hours = 0
        for skill in extra:
            extra_hours = extra_hours + roadmap[skill]["hours"]

        print(role)
        print("  top 20 skills only:      ", total, "hours")
        print("  with extra prerequisites:", total + extra_hours, "hours", extra)

    # ---- Step 8: one full example entry ----
    heading("8. Example entry: spring boot")
    # indent=2 prints the entry over several lines, like in roadmap.json
    print(json.dumps(roadmap["spring boot"], indent=2))
else:
    print()
    print("Some checks failed, so steps 6 to 8 are skipped. Fix roadmap.json and run again.")


# ---- Step 9: PASS or FAIL for each check ----
heading("9. Check results")
passed = 0
for name, ok in results:
    if ok:
        print("PASS:", name)
        passed = passed + 1
    else:
        print("FAIL:", name)
print()
print("Passed", passed, "of", len(results), "checks")
