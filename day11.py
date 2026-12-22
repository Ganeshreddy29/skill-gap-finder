# Day 11: use the matcher (matcher.py) to give students a match score and a skill gap

# Import our own function from matcher.py
from matcher import match_skills


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# Function: print one student's result neatly
def print_result(user_skills, result):
    # Number of top skills compared (20)
    total = len(result["have"]) + len(result["missing"])
    print("Role:", result["role"], "(" + str(result["total_postings"]) + " postings)")
    print("Typed:          ", user_skills)
    print("Recognised:     ", result["recognised"])
    print("Not recognised: ", result["not_recognised"])
    print()
    print("Weighted score: ", str(result["weighted_score"]) + "%")
    print("Simple score:   ", str(result["simple_score"]) + "%", "(" + str(len(result["have"])) + " of " + str(total) + " top skills)")
    print()
    print("You have:       ", result["have"])
    print("Not in top " + str(total) + ":  ", result["other_skills"])
    print()
    print("Missing skills (most wanted first):")
    for item in result["missing"]:
        # ljust adds spaces after the text, so the columns line up
        print("  " + item["priority"].ljust(8) + item["skill"].ljust(30) + str(item["percent"]) + "%")
    print()
    print("Top 3 soft skills:", result["top_soft_skills"])


# ---- Steps 1 to 3: three example students ----
# Each student is a pair: (role, skills they typed)
students = [
    ("Data Analyst", ["Python", "Excel", "SQL"]),
    ("Java Developer", ["java", "git", "sql"]),
    ("ML Engineer", ["python", "sklearn", "ML", "photoshopping"]),
]
step = 1
for role, user_skills in students:
    heading(str(step) + ". Example student: " + role)
    result = match_skills(role, user_skills)
    print_result(user_skills, result)
    step = step + 1


# ---- Step 4: tests with expected answers written by hand ----
heading("4. Tests (expected answers written by hand)")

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


# Test 1: all top 20 Data Analyst skills (copied by hand from role_profiles_tech.csv) -> 100
all_20 = ["sql", "data analysis", "excel", "statistics", "tableau",
          "power bi", "python", "data visualization", "data warehousing", "r",
          "sas", "agile", "data cleaning", "javascript", "predictive modeling",
          "azure", "data modeling", "etl", "git", "java"]
result = match_skills("Data Analyst", all_20)
check("all top 20 skills gives 100 and 100",
      [result["weighted_score"], result["simple_score"]], [100.0, 100.0])

# Test 2: no skills -> 0, and all 20 skills are missing
result = match_skills("Data Analyst", [])
check("no skills gives 0 and 0, with 20 missing",
      [result["weighted_score"], result["simple_score"], len(result["missing"])], [0.0, 0.0, 20])

# Test 3: aliases become the main skill name
result = match_skills("Data Analyst", ["powerbi", "ML", "sklearn"])
check("aliases powerbi, ML, sklearn are recognised",
      result["recognised"], ["power bi", "machine learning", "scikit-learn"])

# Test 4: capital letters and extra spaces are ignored
result = match_skills("Data Analyst", ["  PYTHON ", "Power   BI", "SQL"])
check("capital letters and extra spaces are ignored",
      result["recognised"], ["python", "power bi", "sql"])

# Test 5: an unknown word goes to not recognised
result = match_skills("Data Analyst", ["photoshopping"])
check("unknown word goes to not recognised",
      [result["recognised"], result["not_recognised"]], [[], ["photoshopping"]])

# Test 6: an unknown role raises ValueError
# try/except catches the error, so the program does not stop
try:
    match_skills("Astronaut", ["python"])
    got = "no error"
except ValueError:
    got = "ValueError"
check("unknown role raises ValueError", got, "ValueError")

# Test 7: simple score: 3 of 20 skills = 15.0
result = match_skills("Data Analyst", ["python", "excel", "sql"])
check("simple score for 3 of 20 skills is 15.0", result["simple_score"], 15.0)

# Test 8: weighted score: sql only = 63.8 / 406.9 * 100 = 15.68 -> 15.7
result = match_skills("Data Analyst", ["sql"])
check("weighted score for sql only is 15.7", result["weighted_score"], 15.7)

# Test 9: priority edges for Java Developer: spring 40.0, apache kafka 20.0, devops 18.3
result = match_skills("Java Developer", [])
# Build a dictionary: missing skill -> its priority
priorities = {}
for item in result["missing"]:
    priorities[item["skill"]] = item["priority"]
check("priority: 40.0 is High, 20.0 is Medium, 18.3 is Low",
      [priorities["spring"], priorities["apache kafka"], priorities["devops"]], ["High", "Medium", "Low"])

# Test 10: missing skills go from highest percent to lowest
percents = []
for item in result["missing"]:
    percents.append(item["percent"])
check("missing skills are sorted from highest to lowest percent",
      percents == sorted(percents, reverse=True), True)

# Test 11: top 3 soft skills of Data Analyst (from day10.py's output)
result = match_skills("Data Analyst", [])
check("top 3 soft skills of Data Analyst",
      result["top_soft_skills"], ["communication", "attention to detail", "problem solving"])

# Test 12: the same skill typed 3 times counts only once (1 of 20 = 5.0)
result = match_skills("Data Analyst", ["sql", "SQL", " Sql "])
check("the same skill typed 3 times counts once",
      [result["recognised"], result["simple_score"]], [["sql"], 5.0])

# Test 13: main names "c" and "go" work, even though they are not in their own alias lists
result = match_skills("ML Engineer", ["C", "Go"])
check("main skill names C and Go are recognised", result["recognised"], ["c", "go"])

print()
# count(True) counts how many tests passed
print("Passed", results.count(True), "of", len(results), "tests")
