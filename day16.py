# Day 16: test the polished Streamlit app (app.py) with Streamlit's AppTest, like day15.py.
# The expected answers were written by hand.

import logging
import os

from streamlit.testing.v1 import AppTest

# Import 2 small functions from app.py. This does not build the page:
# app.py only builds it when Streamlit runs it (see the last lines of app.py)
from app import chart_path, plan_to_csv
from roadmap import build_roadmap

# AppTest prints a harmless warning ("missing ScriptRunContext") every time it starts the app.
# Like in day14.py, we hide only that one message source.
# Real errors inside the app are still caught by app.exception in the tests below.


# Function: a log filter that hides every message it sees (returning False means "don't show it")
def hide_message(record):
    return False


# A filter keeps working even when Streamlit changes its log settings during a run
logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").addFilter(hide_message)


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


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


# Function: start the app, fill in the form, click the button, and return the finished app
def run_app(role, skills_text, hours_per_week):
    # default_timeout = how many seconds each run of the app may take
    app = AppTest.from_file("app.py", default_timeout=30)
    app.run()
    # Fill in the form: the role, the skills and the hours per week
    app.selectbox[0].select(role)
    app.text_input[0].input(skills_text)
    app.number_input[0].set_value(hours_per_week)
    # Click "Find my skill gap" (the only button), then run the app again to see the results
    app.button[0].click()
    app.run()
    return app


heading("Tests (expected answers written by hand)")

# Test 1: the app loads with no errors, and the sidebar has the GitHub link
app = AppTest.from_file("app.py", default_timeout=30)
app.run()
link_found = False
# app.sidebar = only the sidebar. A markdown link looks like [name](url)
for text in app.sidebar.markdown:
    if "](https://github.com/Ganeshreddy29/skill-gap-finder)" in text.value:
        link_found = True
check("the app loads with no errors, and the sidebar has the GitHub link",
      [len(app.exception), link_found], [0, True])

# Test 2: a Java Developer student with all 20 top skills (the list from day13.py's test 4)
java_20 = ("java, agile, spring boot, spring, ci/cd, aws, microservices, sql, angular, git, "
           "jenkins, rest api, java ee, oracle, javascript, apache kafka, kubernetes, scrum, devops, jira")
app = run_app("Java Developer", java_20, 10)
check("all 20 top skills: exactly 1 success message, and 0 errors",
      [len(app.success), len(app.exception)], [1, 0])

# Test 3: the chart file the app uses (chart_path from app.py) exists for all 4 roles
found = []
for role in ["Data Analyst", "Java Developer", "ML Engineer", "Web Developer"]:
    found.append(os.path.exists(chart_path(role)))
check("the chart file exists for all 4 roles", found, [True, True, True, True])

# Test 4: plan_to_csv for the Java Developer example from day13.py
plan = build_roadmap("Java Developer", "java, git, sql", 10)
# splitlines() gives one item per line of the CSV text
lines = plan_to_csv(plan).splitlines()
# lines[0] is the header row; lines[1] is step 1. Its first 2 values (before the 2nd comma) are step and skill
check("plan_to_csv for Java Developer with java, git, sql at 10 hours: a header row, 22 rows, row 1 is step 1, agile",
      [lines[0], len(lines) - 1, lines[1].split(",")[:2]],
      ["step,skill,priority,hours,finish week,reason", 22, ["1", "agile"]])

# Test 5: the sidebar's skills list has python and scikit-learn, and shows all 10 categories
app = AppTest.from_file("app.py", default_timeout=30)
app.run()
categories = []
skills_shown = []
# Each sidebar expander is one category. The text inside it is its skills, like "bash, c, c#"
for expander in app.sidebar.expander:
    categories.append(expander.label)
    for text in expander.markdown:
        # split(", ") turns "bash, c, c#" into ["bash", "c", "c#"]
        for name in text.value.split(", "):
            skills_shown.append(name)
check("the sidebar lists python and scikit-learn, and shows all 10 categories",
      ["python" in skills_shown, "scikit-learn" in skills_shown, categories],
      [True, True, ["Programming", "Databases", "Data analysis", "ML/AI", "Web frontend",
                    "Web backend", "Java ecosystem", "Cloud/DevOps", "Tools", "Soft skills"]])

print()
# count(True) counts how many tests passed
print("Passed", results.count(True), "of", len(results), "tests")
