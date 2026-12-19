# Day 8: measure how accurate extractor.py is, using 20 hand-tagged postings

import json
import re

import pandas as pd

# Our own extractor: the function, the skills dictionary, the alias dictionary and the pattern builder
from extractor import alias_to_skill, extract_skills, make_pattern, skills


HAND_TAGGED_FILE = "data/hand_tagged.json"
JOBS_FILE = "data/jobs_clean.csv"

# Short or everyday words that might match normal English
RISKY_ALIASES = ["c", "r", "go", "ai", "excel", "spring", "react", "spark", "bootstrap", "rag", "sas"]

# How many characters to show on each side of a match in the risky alias review
CONTEXT = 40


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ---- Step 1: load the hand-tagged postings ----
heading("1. Load hand-tagged postings")
with open(HAND_TAGGED_FILE, "r", encoding="utf-8") as file:
    hand_tagged = json.load(file)
# The list of postings is stored under the key "postings"
postings = hand_tagged["postings"]
print("Hand-tagged postings:", len(postings))

# Check that every true skill is a main skill name in skills.json
unknown = []
for posting in postings:
    for skill in posting["true_skills"]:
        if skill not in skills:
            unknown.append(skill)
if len(unknown) == 0:
    print("All true skills are main skill names in skills.json.")
else:
    print("Not main skill names in skills.json:", unknown)

# Load all cleaned postings; set_index lets us look up a row by its job_id
df = pd.read_csv(JOBS_FILE).set_index("job_id")


# ---- Step 2: compare found vs true for each posting ----
heading("2. Found vs true skills for each posting")
# Running totals for all postings together
total_found = 0
total_true = 0
total_correct = 0
# Lists that collect every false positive and every miss (for step 4)
all_false_positives = []
all_missed = []

for posting in postings:
    # Look up the cleaned description of this posting by its job_id
    text = df.loc[posting["job_id"], "desc_clean"]
    # Skills the extractor found, and the real skills (as sets, so we can compare them)
    found = set(extract_skills(text))
    true = set(posting["true_skills"])

    # & = in both sets: found AND real
    correct = found & true
    # - = in the first set but not the second
    false_positives = found - true
    missed = true - found

    # Add this posting's numbers to the totals
    total_found = total_found + len(found)
    total_true = total_true + len(true)
    total_correct = total_correct + len(correct)
    # extend adds every item of a list to the end of another list
    all_false_positives.extend(false_positives)
    all_missed.extend(missed)

    print()
    # [:45] keeps long titles short
    print("[" + posting["role"] + "]", posting["title"][:45], "(job", str(posting["job_id"]) + ")")
    print("  correct:", len(correct), "| false positives:", sorted(false_positives), "| missed:", sorted(missed))


# ---- Step 3: precision and recall ----
heading("3. Precision and recall (all 20 postings together)")
# Precision: of all the skills the extractor found, how many were real?
precision = total_correct / total_found * 100
# Recall: of all the real skills, how many did the extractor find?
recall = total_correct / total_true * 100
print("Skills found by the extractor:", total_found)
print("Real skills (hand-tagged):    ", total_true)
print("Correct:                      ", total_correct)
print("Precision:", round(precision, 1), "%")
print("Recall:   ", round(recall, 1), "%")


# ---- Step 4: most common mistakes ----
heading("4. Most common false positives and misses")
print("False positives (found, but not really asked for):")
# value_counts counts how often each skill appears in the list
print(pd.Series(all_false_positives).value_counts().head(10).to_string())
print()
print("Misses (really asked for, but not found):")
print(pd.Series(all_missed).value_counts().head(10).to_string())


# ---- Step 5: risky alias review on all postings ----
heading("5. Risky alias review (all " + str(len(df)) + " postings)")
for word in RISKY_ALIASES:
    # Same whole-word pattern the extractor uses
    pattern = make_pattern(word)
    count = 0
    examples = []
    for text in df["desc_clean"]:
        # re.search returns a match object (or None if there is no match)
        match = re.search(pattern, text)
        if match:
            count = count + 1
            # Keep the text around the first 3 matches
            if len(examples) < 3:
                # match.start() and match.end() are where the match begins and ends
                start = max(0, match.start() - CONTEXT)
                end = match.end() + CONTEXT
                examples.append(text[start:end])

    # Is this word (still) an alias in skills.json?
    if word in alias_to_skill:
        status = "alias of '" + alias_to_skill[word] + "'"
    else:
        status = "not an alias any more"

    print()
    print("'" + word + "' matches", count, "postings (" + status + ")")
    for example in examples:
        print("    ..." + example + "...")
