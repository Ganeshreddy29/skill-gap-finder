# Day 13: use the roadmap generator (roadmap.py) to make step-by-step learning plans

# Import our own function, and the roadmap.json data it loaded, from roadmap.py
from roadmap import build_roadmap, roadmap_data


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# Function: print one student's plan neatly
def print_plan(user_skills, plan):
    match = plan["match"]
    print("Role:", plan["role"], "|", plan["hours_per_week"], "hours a week")
    print("Typed:          ", user_skills)
    print("Recognised:     ", match["recognised"])
    print("Weighted score: ", str(match["weighted_score"]) + "%")
    print("Simple score:   ", str(match["simple_score"]) + "%")
    print()
    # rjust and ljust add spaces, so the columns line up
    print("Step".rjust(4), "Skill".ljust(22), "Level".rjust(5), "Hours".rjust(5), "Priority".ljust(12), "Week".rjust(4), " Reason")
    for step in plan["steps"]:
        print(str(step["step"]).rjust(4), step["skill"].ljust(22), str(step["level"]).rjust(5),
              str(step["hours"]).rjust(5), step["priority"].ljust(12), str(step["week"]).rjust(4), " " + step["reason"])
    print()
    print("Total:", plan["total_hours"], "hours, about", plan["total_weeks"], "weeks at", plan["hours_per_week"], "hours a week")


# ---- Step 1: plans for 2 example students ----
# Each student is: (role, skills they typed, hours they can study per week)
students = [
    ("Java Developer", ["java", "git", "sql"], 10),
    ("Data Analyst", ["Python", "Excel", "SQL"], 15),
]
number = 1
for role, user_skills, hours_per_week in students:
    heading("1." + str(number) + " Example student: " + role)
    plan = build_roadmap(role, user_skills, hours_per_week)
    print_plan(user_skills, plan)
    number = number + 1


# ---- Step 2: tests with expected answers written by hand ----
heading("2. Tests (expected answers written by hand)")

# Each test adds True (passed) or False (failed) to this list
results = []


# Small helper function: compare what we got with what we expected
def check(name, got, expected):
    if got == expected:
        print("PASS:", name)
        results.append(True)
    else:
        print("FAIL:", name)
        print("      expected:", expected)
        print("      got:     ", got)
        results.append(False)


# Function: True if every prerequisite of every step comes earlier in the plan,
# or the student already has it
def prerequisites_come_first(plan):
    have = plan["match"]["recognised"]
    # The skills of the steps we have already gone past
    earlier = []
    for step in plan["steps"]:
        for prereq in roadmap_data[step["skill"]]["prerequisites"]:
            if prereq not in earlier and prereq not in have:
                return False
        earlier.append(step["skill"])
    return True


# Function: the skill names of a plan's steps, in order
def plan_skills(plan):
    names = []
    for step in plan["steps"]:
        names.append(step["skill"])
    return names


ROLES = ["Data Analyst", "Java Developer", "ML Engineer", "Web Developer"]

# Test 1: prerequisites come first, in the 2 example plans and in the 4 plans for a student with no skills
plans = [build_roadmap("Java Developer", ["java", "git", "sql"], 10),
         build_roadmap("Data Analyst", ["Python", "Excel", "SQL"], 15)]
for role in ROLES:
    plans.append(build_roadmap(role, []))
got = []
for plan in plans:
    got.append(prerequisites_come_first(plan))
check("every prerequisite comes before the step that needs it (6 plans)",
      got, [True, True, True, True, True, True])

# Test 2: no skill the student has appears in the plan.
# linux and json are prerequisites in a Java Developer plan, so they must be left out here.
plan = build_roadmap("Java Developer", ["java", "git", "sql", "linux", "json"])
in_plan_and_known = []
for skill in plan_skills(plan):
    if skill in plan["match"]["recognised"]:
        in_plan_and_known.append(skill)
check("no skill the student has is in the plan", in_plan_and_known, [])

# Test 3: no skills -> the total hours match day12.py's "with extra prerequisites" numbers
totals = []
for role in ROLES:
    totals.append(build_roadmap(role, [])["total_hours"])
check("no skills: total hours are 576, 555, 701, 539", totals, [576, 555, 701, 539])

# Test 4: all top 20 Java Developer skills (copied by hand from role_profiles_tech.csv) -> nothing to learn
java_20 = ["java", "agile", "spring boot", "spring", "ci/cd",
           "aws", "microservices", "sql", "angular", "git",
           "jenkins", "rest api", "java ee", "oracle", "javascript",
           "apache kafka", "kubernetes", "scrum", "devops", "jira"]
plan = build_roadmap("Java Developer", java_20)
check("all top 20 skills: no steps, 0 hours, 0 weeks",
      [len(plan["steps"]), plan["total_hours"], plan["total_weeks"]], [0, 0, 0])

# Tests 5 to 7: one example worked out by hand.
# Java Developer with every top-20 skill except spring boot, kubernetes and jira, at 8 hours a week.
#   Missing, highest percent first: spring boot (41.7%, 40 h), kubernetes (20.0%, 30 h), jira (16.7%, 5 h)
#   spring boot needs spring: the student has it, so spring boot comes first
#   kubernetes needs docker (level 2, 15 h), and docker needs linux (level 1, 20 h):
#     add them lowest level first (linux, docker), then kubernetes
#   jira needs agile: the student has it, so jira comes last
#   Order: spring boot, linux, docker, kubernetes, jira
#   Running total: 40, 60, 75, 105, 110 hours
#   Weeks: 40/8 = 5 -> 5, 60/8 = 7.5 -> 8, 75/8 = 9.4 -> 10, 105/8 = 13.1 -> 14, 110/8 = 13.75 -> 14
almost_all = []
for skill in java_20:
    if skill not in ["spring boot", "kubernetes", "jira"]:
        almost_all.append(skill)
plan = build_roadmap("Java Developer", almost_all, hours_per_week=8)
weeks = []
reasons = []
for step in plan["steps"]:
    weeks.append(step["week"])
    reasons.append(step["reason"])
check("hand example: order of the steps",
      plan_skills(plan), ["spring boot", "linux", "docker", "kubernetes", "jira"])
check("hand example: weeks 5, 8, 10, 14, 14 and totals 110 hours, 14 weeks",
      [weeks, plan["total_hours"], plan["total_weeks"]], [[5, 8, 10, 14, 14], 110, 14])
check("hand example: reasons",
      reasons, ["Missing: wanted in 41.7% of postings",
                "Needed before: docker",
                "Needed before: kubernetes",
                "Missing: wanted in 20.0% of postings",
                "Missing: wanted in 16.7% of postings"])

# Test 8: the Java Developer example from step 1, worked out by hand:
# 17 missing skills (397 hours) + 5 prerequisites: docker 15, linux 20, typescript 20, html 15, json 3 (73 hours)
# = 470 hours; 470 / 10 = 47 weeks; 22 steps
plan = build_roadmap("Java Developer", ["java", "git", "sql"], 10)
check("Java Developer example: 22 steps, 470 hours, 47 weeks",
      [len(plan["steps"]), plan["total_hours"], plan["total_weeks"]], [22, 470, 47])

# Test 9: hours_per_week that is not a positive number raises ValueError
got = []
for bad_hours in [0, -5, "10"]:
    # try/except catches the error, so the program does not stop
    try:
        build_roadmap("Java Developer", ["java"], hours_per_week=bad_hours)
        got.append("no error")
    except ValueError:
        got.append("ValueError")
check("hours_per_week 0, -5 and \"10\" raise ValueError", got, ["ValueError", "ValueError", "ValueError"])

# Test 10: an unknown role still raises ValueError (from matcher.py)
try:
    build_roadmap("Astronaut", ["python"])
    got = "no error"
except ValueError:
    got = "ValueError"
check("unknown role raises ValueError", got, "ValueError")

print()
# count(True) counts how many tests passed
print("Passed", results.count(True), "of", len(results), "tests")
