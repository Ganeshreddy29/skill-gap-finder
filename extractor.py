# extractor.py: find skills in job description text.
# Other files can use it with:  from extractor import extract_skills

# json reads skills.json, os builds the file path, re does the pattern matching
import json
import os
import re


# Find skills.json in the same folder as this file, so it works from any folder
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))
SKILLS_FILE = os.path.join(THIS_FOLDER, "skills.json")

# Load skills.json into a dictionary: main skill -> {"category": ..., "aliases": [...]}
with open(SKILLS_FILE, "r", encoding="utf-8") as file:
    skills = json.load(file)

# Build alias_to_skill: every alias -> its main skill (like day6.py)
alias_to_skill = {}
for skill in skills:
    for alias in skills[skill]["aliases"]:
        alias_to_skill[alias] = skill


# Function: build a regex pattern that only matches a word as a WHOLE word.
#
# Why not \b? \b only works between a letter/digit and a non-letter.
# "c++" ends with "+", so \b after it never matches, and "c++" would never be found.
# The same happens with "c#" (ends with #) and ".net" (starts with .).
#
# So instead we say it in our own words:
#   (?<![a-z0-9])  = the character BEFORE the word is not a letter or digit
#   (?![a-z0-9])   = the character AFTER the word is not a letter or digit
# This stops "java" matching inside "javascript" and "ml" inside "html",
# and still works for c++, c# and .net.
def make_pattern(word):
    # re.escape makes symbols like "+", "." and "#" count as normal characters
    return r"(?<![a-z0-9])" + re.escape(word) + r"(?![a-z0-9])"


# One pattern for every alias
alias_patterns = {}
for alias in alias_to_skill:
    alias_patterns[alias] = make_pattern(alias)

# All aliases sorted from longest to shortest (len = number of characters).
# Longer aliases are checked first, so "c++" is found before "c",
# and "node.js" before "js".
aliases_longest_first = sorted(alias_to_skill, key=len, reverse=True)


# Function: return a sorted list of the main skills found in the text, with no repeats.
def extract_skills(text):
    # Not text (for example an empty cell in a table)? Then there are no skills
    if not isinstance(text, str):
        return []

    # Lowercase so "Python" and "python" are the same
    text = text.lower()
    # Turn newlines, tabs and double spaces into one space, so "machine\nlearning" still matches
    text = re.sub(r"\s+", " ", text)

    # A set keeps each main skill only once
    found = set()
    for alias in aliases_longest_first:
        pattern = alias_patterns[alias]
        # Is this alias in the text as a whole word?
        if re.search(pattern, text):
            # Save the main skill name, not the alias (for example "sklearn" -> "scikit-learn")
            found.add(alias_to_skill[alias])
            # Blank out the match, so a shorter alias inside it can't match again
            # (for example the "c" inside "c++", or the "js" inside "node.js")
            text = re.sub(pattern, " ", text)

    # Return the skills as a sorted list
    return sorted(found)


# Quick examples: this part runs only when we start this file directly (python3 extractor.py)
if __name__ == "__main__":
    examples = [
        "Looking for a Java Developer with Spring Boot, SQL and REST APIs.",
        "Frontend role: React.js, HTML5, CSS and some JavaScript.",
        "ML Engineer: Python, PyTorch, scikit-learn, Docker and AWS.",
        "Experience with C++, C# and .NET is a plus.",
    ]
    for example in examples:
        print(example)
        print("  ->", extract_skills(example))
