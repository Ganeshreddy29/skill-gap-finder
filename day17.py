# Day 17: check that the app is ready to deploy on Streamlit Community Cloud.
# It checks requirements.txt, the files git tracks, and that the app tests from Days 14 to 16 still pass.

import os
import platform
import subprocess
import sys
# version() gives the version of an installed package, for example "1.50.0"
from importlib.metadata import PackageNotFoundError, version


# The folder of this file, so the checks work from any folder
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))
REQUIREMENTS_FILE = os.path.join(THIS_FOLDER, "requirements.txt")

# The files the app needs on the server: the 4 Python files, the data they load, and the 4 charts
NEEDED_FILES = [
    "app.py",
    "roadmap.py",
    "matcher.py",
    "extractor.py",
    "skills.json",
    "roadmap.json",
    "data/role_profiles_tech.csv",
    "data/role_profiles_soft.csv",
    "charts/data_analyst.png",
    "charts/java_developer.png",
    "charts/ml_engineer.png",
    "charts/web_developer.png",
]

# The app tests from Days 14, 15 and 16
TEST_SCRIPTS = ["day14.py", "day15.py", "day16.py"]


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# Each check adds a pair (check name, True or False) to this list
results = []


# Small helper function: print the problems a check found, and save the result (like day12.py)
def report(name, problems):
    if len(problems) == 0:
        print("No problems found.")
    for problem in problems:
        print("  problem:", problem)
    # The check passes only when there are no problems
    results.append((name, len(problems) == 0))


# Function: the list of files git tracks (committed, or added with git add)
def tracked_files():
    # git ls-files prints one file path per line.
    # check=True stops with an error if git fails, so an empty list never looks like a real answer
    run = subprocess.run(["git", "ls-files"], cwd=THIS_FOLDER, capture_output=True, text=True, check=True)
    return run.stdout.splitlines()


# The Python version on this laptop (pick the same one when you deploy)
print("Python on this laptop:", platform.python_version())


# ---- Check 1: requirements.txt exists and matches the installed versions ----
heading("1. requirements.txt matches the installed versions")
problems = []
if not os.path.exists(REQUIREMENTS_FILE):
    problems.append("requirements.txt was not found")
else:
    # One package per line, for example "streamlit==1.50.0"
    with open(REQUIREMENTS_FILE, encoding="utf-8") as file:
        lines = file.read().splitlines()
    packages = 0
    for line in lines:
        line = line.strip()
        # Skip empty lines and comments
        if line == "" or line.startswith("#"):
            continue
        packages = packages + 1
        # Every package must be pinned to one version with ==
        if "==" not in line:
            problems.append(line + " has no pinned version (it should look like streamlit==1.50.0)")
            continue
        # "streamlit==1.50.0" -> "streamlit" and "1.50.0" (the 1 means: split only at the first ==)
        name, pinned = line.split("==", 1)
        name = name.strip()
        pinned = pinned.strip()
        # The version installed on this laptop
        try:
            installed = version(name)
        except PackageNotFoundError:
            problems.append(name + " is not installed on this laptop")
            continue
        print(name + ": " + pinned + " in requirements.txt, " + installed + " installed")
        if pinned != installed:
            problems.append(name + " is " + pinned + " in requirements.txt, but " + installed + " is installed")
    # An empty file pins nothing, so it does not pass
    if packages == 0:
        problems.append("requirements.txt has no packages")
report("requirements.txt exists, and each package matches the installed version", problems)


# ---- Check 2: every file the app needs is tracked by git ----
heading("2. Every file the app needs is tracked by git")
tracked = tracked_files()
problems = []
for path in NEEDED_FILES:
    # A file git does not track is not pushed to GitHub, so the server would not have it
    if path not in tracked:
        problems.append(path + " is not tracked by git")
print("Needed files tracked by git:", len(NEEDED_FILES) - len(problems), "of", len(NEEDED_FILES))
report("every file the app needs is tracked by git", problems)


# ---- Check 3: nothing from data/raw is tracked by git ----
heading("3. Nothing from data/raw is tracked by git")
problems = []
for path in tracked:
    # data/raw holds the big Kaggle file (about 500 MB), which must stay on this laptop
    if path.startswith("data/raw/"):
        problems.append(path + " is tracked by git")
print("Files tracked by git:", len(tracked))
report("nothing from data/raw is tracked by git", problems)


# ---- Check 4: the app tests from Days 14 to 16 still pass ----
heading("4. day14.py, day15.py and day16.py still pass")
problems = []
for script in TEST_SCRIPTS:
    print("Running", script, "...")
    # sys.executable is the same python3 that runs this file. capture_output keeps what the script prints
    run = subprocess.run([sys.executable, script], cwd=THIS_FOLDER, capture_output=True, text=True)
    # Find the line that starts with "Passed", for example "Passed 5 of 5 tests"
    passed_line = ""
    for line in run.stdout.splitlines():
        if line.startswith("Passed"):
            passed_line = line
    # No "Passed" line means the script stopped early, so show its error message
    if passed_line == "":
        print(run.stderr)
        problems.append(script + " stopped before its 'Passed X of Y' line (its error is printed above)")
        continue
    print("  " + passed_line)
    # "Passed 5 of 5 tests" -> ["Passed", "5", "of", "5", "tests"]: words 1 and 3 must be the same
    words = passed_line.split()
    if words[1] != words[3]:
        problems.append(script + ": " + passed_line)
report("python3 day14.py, day15.py and day16.py all still pass", problems)


# ---- Results: PASS or FAIL for each check ----
heading("Check results")
passed = 0
for name, ok in results:
    if ok:
        print("PASS:", name)
        passed = passed + 1
    else:
        print("FAIL:", name)
print()
print("Passed", passed, "of", len(results), "checks")
