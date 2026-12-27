# Day 15: test the learning plan in the Streamlit app (app.py) with Streamlit's AppTest, like day14.py.
# The expected answers were written by hand from day13.py's results.

import logging

from streamlit.testing.v1 import AppTest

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


heading("Tests (expected answers written by hand from day13.py)")

# Test 1: the app loads with no errors, and the form has the hours box with a default of 10
app = AppTest.from_file("app.py", default_timeout=30)
app.run()
hours_box = app.number_input[0]
# form_id is the key of the form the box is in ("skills_form" in app.py)
check("the app loads with no errors, and the form has the hours box with a default of 10",
      [len(app.exception), hours_box.label, hours_box.form_id, hours_box.value],
      [0, "Hours you can study per week", "skills_form", 10])

# Test 2: the Java Developer example from day13.py (22 steps, 470 hours, 47 weeks; step 1 is agile, week 1)
app = run_app("Java Developer", "java, git, sql", 10)
# The totals line is the text with "in total:" in it
totals_line = ""
for text in app.markdown:
    if "in total:" in text.value:
        totals_line = text.value
# The first table is part 1's missing skills, the second one is the learning plan
plan_table = app.dataframe[1].value
first_step = plan_table.iloc[0]
check("Java Developer at 10 hours: the totals line, 22 rows, and step 1 is agile, finished by week 1",
      [totals_line, len(plan_table), first_step["skill"], int(first_step["finish week"])],
      ["22 steps, 470 hours in total: about 47 weeks at 10 hours a week.", 22, "agile", 1])

# Test 3: the Data Analyst example from day13.py (data analysis is step 2, finished by week 6)
app = run_app("Data Analyst", "Python, Excel, SQL", 15)
plan_table = app.dataframe[1].value
# Find the "data analysis" row and read its finish week
week = "not in the plan"
for index, row in plan_table.iterrows():
    if row["skill"] == "data analysis":
        week = int(row["finish week"])
check("Data Analyst at 15 hours: data analysis is finished by week 6", week, 6)

# Test 4: a Java Developer student with all 20 top skills (the same list as day13.py's test 4)
java_20 = ("java, agile, spring boot, spring, ci/cd, aws, microservices, sql, angular, git, "
           "jenkins, rest api, java ee, oracle, javascript, apache kafka, kubernetes, scrum, devops, jira")
app = run_app("Java Developer", java_20, 10)
# Look for the learning plan's success message
message_shown = False
for message in app.success:
    if message.value == "No learning plan needed: you already have all of this role's top skills.":
        message_shown = True
# No tables at all: nothing is missing (part 1), and the plan shows the message instead of its table
check("all 20 top skills: the success message, no plan table, and 0 errors",
      [message_shown, len(app.dataframe), len(app.exception)], [True, 0, 0])

# Test 5: the Java Developer example has 22 step expanders, and the first one has a link
app = run_app("Java Developer", "java, git, sql", 10)
# Only the main page (app.main), not the sidebar: its first expander is part 1's score explanation, then the steps
step_expanders = app.main.expander[1:]
titles_ok = True
for expander in step_expanders:
    if not expander.label.startswith("Step"):
        titles_ok = False
# A markdown link looks like [name](url), so "](https://" means a link that starts with https://
link_found = False
for text in step_expanders[0].markdown:
    if "](https://" in text.value:
        link_found = True
check("Java example: 22 step expanders, each title starts with Step, and the first has an https:// link",
      [len(step_expanders), titles_ok, link_found], [22, True, True])

print()
# count(True) counts how many tests passed
print("Passed", results.count(True), "of", len(results), "tests")
