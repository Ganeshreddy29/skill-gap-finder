# Day 2: lists, sets, dictionaries, and reading files


# A set of skills we know how to look for (all lowercase).
# A set has no duplicates.
known_skills = {
    "python",
    "sql",
    "excel",
    "power bi",
    "statistics",
    "git",
    "java",
    "machine learning",
    "docker",
    "tableau",
}

# A dictionary that maps short names (keys) to full names (values)
aliases = {
    "ml": "machine learning",
    "js": "javascript",
}


# Function: read a text file and return all its text in lowercase.
def read_file(filename):
    # "with open" opens the file and closes it automatically when done
    with open(filename, "r", encoding="utf-8") as file:
        text = file.read()
    # Lowercase so "Python" and "python" match the same way
    return text.lower()


# Function: return a list of known skills found in the text, with no repeats.
#
# KNOWN PROBLEM (to fix on Day 7):
# We check "is this skill somewhere inside the text?". That also matches
# parts of bigger words. So "java" is wrongly found inside "javascript",
# even if the posting never asks for Java. The same could happen with
# "ml" inside "html". Left unfixed on purpose for now.
def find_skills(text, known_skills):
    # Empty list to collect the skills we find
    found = []

    # Step 1: check every known skill
    for skill in known_skills:
        # "in" checks if the skill appears anywhere in the text
        if skill in text:
            # Only add it if it's not already in the list (no repeats)
            if skill not in found:
                found.append(skill)

    # Step 2: check short names using the aliases dictionary
    for short_name in aliases:
        if short_name in text:
            # Look up the full name, e.g. "ml" -> "machine learning"
            full_name = aliases[short_name]
            if full_name not in found:
                found.append(full_name)

    # Sort alphabetically so the output is in the same order every time
    found.sort()
    return found


# Main section: runs only when we start this file directly (python3 day2.py)
if __name__ == "__main__":
    # Read the job posting
    posting_text = read_file("sample_posting.txt")

    # Find the skills in it
    skills = find_skills(posting_text, known_skills)

    # Print the results; ", ".join(...) puts commas between the skills
    print("Skills found:", ", ".join(skills))
    print("Number of skills found:", len(skills))

    # Show the known bug from the comment above find_skills
    if "java" in skills and "javascript" in posting_text:
        print()
        print("BUG: 'java' was found only because the posting says 'javascript'.")
