# Day 6: load and check the skills list (skills.json)

# json lets us read a .json file into a Python dictionary
import json


SKILLS_FILE = "skills.json"


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ---- Step 1: load skills.json ----
heading("1. Load skills.json")
# Open the file and turn the JSON text into a Python dictionary
with open(SKILLS_FILE, "r", encoding="utf-8") as file:
    skills = json.load(file)
# Each key is one main skill, so the number of keys = number of skills
print("Number of skills:", len(skills))


# ---- Step 2: skills per category ----
heading("2. Skills per category")
# Dictionary to count skills: category name -> number of skills
category_counts = {}
for skill in skills:
    # Each skill's value is a small dictionary with "category" and "aliases"
    category = skills[skill]["category"]
    # First time we see this category, start its count at 0
    if category not in category_counts:
        category_counts[category] = 0
    # Add 1 to this category's count
    category_counts[category] = category_counts[category] + 1

# Print each category and how many skills it has
for category in category_counts:
    print("-", category + ":", category_counts[category])


# ---- Step 3: check everything is lowercase ----
heading("3. Check that every skill name and alias is lowercase")
# List to collect anything that is not lowercase
not_lowercase = []
for skill in skills:
    # A text is lowercase if it is the same as its .lower() version
    if skill != skill.lower():
        not_lowercase.append(skill)
    # Check every alias of this skill too
    for alias in skills[skill]["aliases"]:
        if alias != alias.lower():
            not_lowercase.append(alias)

if len(not_lowercase) == 0:
    print("All skill names and aliases are lowercase.")
else:
    print("Not lowercase:", not_lowercase)


# ---- Step 4: build alias_to_skill and find duplicate aliases ----
heading("4. Build alias_to_skill and look for duplicate aliases")
# Dictionary: alias -> main skill name (for example "sklearn" -> "scikit-learn")
alias_to_skill = {}
# List to collect aliases that appear under two different skills
duplicates = []
for skill in skills:
    for alias in skills[skill]["aliases"]:
        # Already added under a DIFFERENT skill? Then it is a duplicate
        if alias in alias_to_skill and alias_to_skill[alias] != skill:
            duplicates.append(alias + " (under " + alias_to_skill[alias] + " and " + skill + ")")
        else:
            # Otherwise, remember which main skill this alias belongs to
            alias_to_skill[alias] = skill

if len(duplicates) == 0:
    print("No alias appears under two skills.")
else:
    print("Aliases under two skills:")
    for duplicate in duplicates:
        print("-", duplicate)


# ---- Step 5: total number of aliases ----
heading("5. Total number of aliases")
# Each key in alias_to_skill is one alias
print("Total aliases:", len(alias_to_skill))


# ---- Step 6: get_main_skill ----
heading("6. Test get_main_skill()")


# Function: return the main skill name for an alias, or None if it is not in our list.
def get_main_skill(word):
    # Lowercase and remove outside spaces, so "PowerBI " also works
    word = word.lower().strip()
    # Look the word up in the alias dictionary
    if word in alias_to_skill:
        return alias_to_skill[word]
    # Not found
    return None


# Words to test (the last one is not a skill on purpose)
test_words = ["ml", "powerbi", "sklearn", "js", "photoshopping"]
for word in test_words:
    print(word, "->", get_main_skill(word))
