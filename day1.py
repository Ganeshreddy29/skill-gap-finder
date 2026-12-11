# Day 1: Python basics for the Skill Gap Finder project


# A list of 5 skills that I have
my_skills = ["Python", "SQL", "Java", "Git", "DSA"]

# Loop through the list and print each skill one by one
print("My skills:")
for skill in my_skills:
    print("-", skill)


# Function: check if one skill is in my list of skills.
# Returns True if I have it, otherwise False.
def has_skill(skill, my_skills):
    # Go through each of my skills and compare it with the skill we are looking for
    for my_skill in my_skills:
        # .lower() makes the check ignore capital letters ("python" == "Python")
        if my_skill.lower() == skill.lower():
            return True
    # If the loop finished without finding it, I don't have the skill
    return False


# Function: find what percent of the required skills I have.
# Returns a number from 0 to 100.
def match_percent(my_skills, required_skills):
    # If no skills are required, avoid dividing by zero
    if len(required_skills) == 0:
        return 0

    # Count how many required skills I have
    matched = 0
    for skill in required_skills:
        if has_skill(skill, my_skills):
            matched = matched + 1

    # Percent = (matched / total) * 100
    percent = (matched / len(required_skills)) * 100
    # Round to 2 decimal places so it looks clean
    return round(percent, 2)


# ---------------- Test section ----------------

print()  # empty line for spacing

# Test has_skill with one skill I have and one I don't
print("Do I have Python?", has_skill("Python", my_skills))
print("Do I have Docker?", has_skill("Docker", my_skills))

# Skills a company might ask for
required_skills = ["Python", "SQL", "Machine Learning", "Git"]

# Test match_percent
print("Required skills:", required_skills)
print("Match percent:", match_percent(my_skills, required_skills), "%")
