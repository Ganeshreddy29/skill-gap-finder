# Day 14: test the Streamlit app (app.py) without opening a browser, using Streamlit's AppTest

import logging

from streamlit.testing.v1 import AppTest

# AppTest prints a harmless warning ("missing ScriptRunContext") every time it starts the app.
# Streamlit itself says it can be ignored, so we hide only that one message source.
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
def run_app(role, skills_text):
    # default_timeout = how many seconds each run of the app may take
    app = AppTest.from_file("app.py", default_timeout=30)
    app.run()
    # Fill in the form: pick the role and type the skills
    app.selectbox[0].select(role)
    app.text_input[0].input(skills_text)
    # Click "Find my skill gap" (the only button), then run the app again to see the results
    app.button[0].click()
    app.run()
    return app


heading("Tests (expected answers written by hand)")

# Test 1: the app loads with no errors
app = AppTest.from_file("app.py", default_timeout=30)
app.run()
check("the app loads with no errors", len(app.exception), 0)

# Test 2: the same scores as day11.py for this student
app = run_app("Data Analyst", "Python, Excel, SQL")
scores = []
for metric in app.metric:
    scores.append(metric.value)
check("Data Analyst with Python, Excel, SQL: weighted 33.5%, simple 15.0%", scores, ["33.5%", "15.0%"])

# Test 3: an unknown word is shown in the "not recognised" note
app = run_app("ML Engineer", "python, sklearn, ML, photoshopping")
shown = False
for note in app.info:
    if "photoshopping" in note.value:
        shown = True
check("photoshopping is shown as not recognised", shown, True)

# Test 4: clicking the button with no skills shows a warning, and no error
app = run_app("Data Analyst", "")
check("no skills: 1 warning and 0 errors", [len(app.warning), len(app.exception)], [1, 0])

# Test 5: Java Developer with java, git, sql: 17 missing skills, the first is agile (High)
app = run_app("Java Developer", "java, git, sql")
table = app.dataframe[0].value
check("Java Developer: 17 missing skills, first is agile with priority High",
      [len(table), table.iloc[0]["skill"], table.iloc[0]["priority"]], [17, "agile", "High"])

print()
# count(True) counts how many tests passed
print("Passed", results.count(True), "of", len(results), "tests")
