# Day 18: check the README, the first thing people see on the GitHub page.
# It checks the live link, the images, the links to project files, the build log and the diagram.

import os
# re finds the images and links in the README's text
import re


# The folder of this file, so the checks work from any folder
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))
README_FILE = os.path.join(THIS_FOLDER, "README.md")
BUILD_LOG_FILE = os.path.join(THIS_FOLDER, "docs", "build_log.md")

# The address of the live app
LIVE_LINK = "https://skill-gap-finder.streamlit.app"

# The build log must have a section for every day, from Day 1 to this day
LAST_DAY = 17

# How an image and a link look in the README: ![text](path) and [text](address).
# The round brackets without a \ keep only the path or the address
IMAGE_PATTERN = r"!\[[^\]]*\]\(([^)]+)\)"
LINK_PATTERN = r"\[[^\]]*\]\(([^)]+)\)"


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# Each check adds a pair (check name, True or False) to this list
results = []


# Small helper function: print the problems a check found, and save the result (like day17.py)
def report(name, problems):
    if len(problems) == 0:
        print("No problems found.")
    for problem in problems:
        print("  problem:", problem)
    # The check passes only when there are no problems
    results.append((name, len(problems) == 0))


# Function: is there a file or folder at this path in the project?
# os.path.exists is not enough: a Mac ignores capital letters in file names, but GitHub does not.
# So we look for each part of the path in the list of names in its folder.
def exists_in_project(path):
    folder = THIS_FOLDER
    # normpath removes extra parts, for example "./docs/" -> "docs"
    for part in os.path.normpath(path).split("/"):
        if not os.path.isdir(folder) or part not in os.listdir(folder):
            return False
        folder = os.path.join(folder, part)
    return True


# ---- Read the README and find its images and links ----
with open(README_FILE, encoding="utf-8") as file:
    readme = file.read()

# Leave out the code blocks (between ``` and ```), because links inside them can't be clicked.
# DOTALL lets .*? go over many lines
text = re.sub(r"```.*?```", "", readme, flags=re.DOTALL)
images = re.findall(IMAGE_PATTERN, text)
# An image also looks like a link, so take the images out before looking for links
links = re.findall(LINK_PATTERN, re.sub(IMAGE_PATTERN, "", text))


# ---- Check 1: the README has the live link ----
heading("1. The README has the live link")
problems = []
if LIVE_LINK not in links:
    problems.append("there is no link to " + LIVE_LINK)
report("the README has the live link", problems)


# ---- Check 2: every image in the README exists in the project ----
heading("2. Every image in the README exists in the project")
problems = []
for path in images:
    print("image:", path)
    if not exists_in_project(path):
        problems.append(path + " was not found")
# With no images there is nothing to check, so that does not pass
if len(images) == 0:
    problems.append("the README has no images")
report("every image in the README exists in the project", problems)


# ---- Check 3: every link to a project file points to a file that exists ----
heading("3. Every link to a project file points to a file that exists")
problems = []
file_links = 0
for link in links:
    # Skip web addresses, and links to a part of the README itself (like #features)
    if link.startswith("http://") or link.startswith("https://") or link.startswith("#"):
        continue
    file_links = file_links + 1
    # Keep only the file, for example "docs/build_log.md#progress" -> "docs/build_log.md"
    path = link.split("#")[0]
    if not exists_in_project(path):
        problems.append(link + " was not found")
print("Links to project files:", file_links)
if file_links == 0:
    problems.append("the README has no links to project files")
report("every link in the README to a project file points to a file that exists", problems)


# ---- Check 4: the build log has a section for every day ----
heading("4. docs/build_log.md has every section from Day 1 to Day " + str(LAST_DAY))
problems = []
if not os.path.exists(BUILD_LOG_FILE):
    problems.append("docs/build_log.md was not found")
else:
    with open(BUILD_LOG_FILE, encoding="utf-8") as file:
        log_lines = file.read().splitlines()
    # range stops before its second number, so + 1 includes the last day
    for day in range(1, LAST_DAY + 1):
        # The whole line must match, so "Day 1" is never mixed up with "Day 10"
        section = "## What Day " + str(day) + " does"
        if section not in log_lines:
            problems.append("there is no section '" + section + "'")
    print("Sections found:", LAST_DAY - len(problems), "of", LAST_DAY)
report("docs/build_log.md exists and has every 'What Day N does' section from Day 1 to Day " + str(LAST_DAY), problems)


# ---- Check 5: the README has a Mermaid block ----
heading("5. The README has a Mermaid block")
problems = []
# A Mermaid block starts with ```mermaid and ends with ```
blocks = re.findall(r"```mermaid\n(.*?)```", readme, flags=re.DOTALL)
print("Mermaid blocks:", len(blocks))
if len(blocks) == 0:
    problems.append("there is no ```mermaid block")
for block in blocks:
    # strip() removes spaces and empty lines, so an empty block gives ""
    if block.strip() == "":
        problems.append("a Mermaid block is empty")
report("the README has a Mermaid block", problems)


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
