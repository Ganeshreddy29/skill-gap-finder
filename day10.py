# Day 10: separate soft skills from technical skills,
# and make one bar chart per role of its top 10 technical skills

import os

import matplotlib
# "Agg" draws charts straight to files, so no chart windows open
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


INPUT_FILE = "data/role_profiles.csv"
TECH_FILE = "data/role_profiles_tech.csv"
SOFT_FILE = "data/role_profiles_soft.csv"
CHARTS_FOLDER = "charts"

# One plain color for all bars, and colors for text and grid lines
BAR_COLOR = "#257de0"
TEXT_COLOR = "#191919"
LIGHT_TEXT_COLOR = "#666666"
GRID_COLOR = "#e5e5e5"


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ---- Step 1: load the role profiles ----
heading("1. Load " + INPUT_FILE)
profile = pd.read_csv(INPUT_FILE)
print("Shape:", profile.shape)
print(profile.head())


# ---- Step 2: split into technical and soft skills ----
heading("2. Split into technical and soft skills")
# True for rows whose category is "soft_skills"
is_soft = profile["category"] == "soft_skills"
# ~ means "not", so tech keeps every row that is NOT a soft skill
tech = profile[~is_soft]
soft = profile[is_soft]
print("Technical rows:", len(tech))
print("Soft rows:", len(soft))


# ---- Step 3: save both files ----
heading("3. Save the two files")
# index=False means don't save pandas' row numbers as an extra column
tech.to_csv(TECH_FILE, index=False)
soft.to_csv(SOFT_FILE, index=False)
print("Saved", TECH_FILE, "with", len(tech), "rows")
print("Saved", SOFT_FILE, "with", len(soft), "rows")


# ---- Step 4: top technical and soft skills per role ----
heading("4. Top 10 technical and top 5 soft skills per role")
# unique() gives each role once (A to Z, because day9.py sorted the file)
roles = profile["role"].unique()
for role in roles:
    # The rows are already sorted by percent (high to low), so head() gives the top ones
    role_tech = tech[tech["role"] == role].head(10)
    role_soft = soft[soft["role"] == role].head(5)
    print()
    print(role, "- top 10 technical skills")
    print(role_tech[["skill", "category", "percent"]].to_string(index=False))
    print()
    print(role, "- top 5 soft skills")
    print(role_soft[["skill", "percent"]].to_string(index=False))


# ---- Step 5: one chart per role ----
heading("5. Make one chart per role")
# Create the charts folder; exist_ok=True means no error if it is already there
os.makedirs(CHARTS_FOLDER, exist_ok=True)

saved_files = []
for role in roles:
    role_tech = tech[tech["role"] == role].head(10)
    # Every row of a role has the same total_postings, so take the first one
    total = role_tech["total_postings"].iloc[0]

    # Make an empty figure (8 wide, 5 tall, in inches)
    fig, ax = plt.subplots(figsize=(8, 5))
    # Draw one horizontal bar per skill
    bars = ax.barh(role_tech["skill"], role_tech["percent"], color=BAR_COLOR, height=0.6)
    # barh draws the first row at the bottom, so flip it to put the highest at the top
    ax.invert_yaxis()
    # Write the percent at the end of each bar, e.g. "63.8%"
    ax.bar_label(bars, fmt="%.1f%%", padding=4, color=TEXT_COLOR, fontsize=9)

    # x-axis from 0 to 100, with a label
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of postings", color=LIGHT_TEXT_COLOR)
    # Title like "Data Analyst: top 10 technical skills (58 postings)"
    ax.set_title(role + ": top 10 technical skills (" + str(total) + " postings)",
                 color=TEXT_COLOR, loc="left", fontsize=12)

    # Light vertical grid lines behind the bars
    ax.grid(axis="x", color=GRID_COLOR)
    ax.set_axisbelow(True)
    # Hide the box lines on the top, right and left; keep the bottom one
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(LIGHT_TEXT_COLOR)
    # Grey tick labels, and no small tick marks next to the skill names
    ax.tick_params(colors=LIGHT_TEXT_COLOR)
    ax.tick_params(axis="y", length=0, labelcolor=TEXT_COLOR)

    # File name from the role, e.g. "Data Analyst" -> "charts/data_analyst.png"
    file_name = CHARTS_FOLDER + "/" + role.lower().replace(" ", "_") + ".png"
    # bbox_inches="tight" trims extra white space around the chart
    fig.savefig(file_name, dpi=150, bbox_inches="tight")
    # Close the figure to free memory
    plt.close(fig)
    saved_files.append(file_name)
    print("Made chart for", role)


# ---- Step 6: list the chart files ----
heading("6. Chart files saved")
for file_name in saved_files:
    print(file_name)
