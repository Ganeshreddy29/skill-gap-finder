# app.py: Skill Gap Finder web app (parts 1, 2 and 3).
# A student picks a role, types their skills and how many hours they can study per week,
# and sees their match score, their skill gap and a step-by-step learning plan.
# Start it with:  streamlit run app.py

import os

import pandas as pd
import streamlit as st

# Reuse the skills dictionary (loaded from skills.json) for the sidebar's list of skills
from extractor import skills
# Reuse build_roadmap from roadmap.py. It calls match_skills (matcher.py) itself,
# so the app and the scripts always give the same answers.
from roadmap import build_roadmap


# The 4 roles (from day4.py)
ROLES = ["Data Analyst", "Java Developer", "ML Engineer", "Web Developer"]

# The folder of this file (app.py), so the charts are found from any folder
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))

# Nice names for the 10 categories in skills.json (the same names as in docs/build_log.md)
CATEGORY_NAMES = {
    "programming": "Programming",
    "databases": "Databases",
    "data_analysis": "Data analysis",
    "ml_ai": "ML/AI",
    "web_frontend": "Web frontend",
    "web_backend": "Web backend",
    "java_ecosystem": "Java ecosystem",
    "cloud_devops": "Cloud/DevOps",
    "tools": "Tools",
    "soft_skills": "Soft skills",
}


# Function: the file of a role's chart from day10.py, for example "Data Analyst" -> charts/data_analyst.png
def chart_path(role):
    # The same file name rule as day10.py: lowercase, and spaces become "_"
    file_name = role.lower().replace(" ", "_") + ".png"
    return os.path.join(THIS_FOLDER, "charts", file_name)


# Function: the skills grouped by category: category -> its skill names, A to Z
def skills_by_category():
    groups = {}
    for skill in skills:
        category = skills[skill]["category"]
        # The first skill of a category starts an empty list for it
        if category not in groups:
            groups[category] = []
        groups[category].append(skill)
    # Sort each list A to Z, so a skill is easy to find
    for category in groups:
        groups[category] = sorted(groups[category])
    return groups


# Function: the sidebar: what the app does, how to use it, the skills it knows, and the GitHub link
def show_sidebar():
    # Everything inside "with st.sidebar:" goes in the sidebar on the left
    with st.sidebar:
        st.subheader("What this app does")
        st.write("It compares your skills with what real job postings for 4 roles ask for. "
                 "It shows your match score, the skills you are missing, and a step-by-step plan to learn them.")

        st.subheader("How to use it")
        # "\n" starts a new line, so the 3 steps show as a numbered list
        st.write("1. Pick a job role.\n"
                 "2. Type your skills, separated by commas.\n"
                 "3. Set your study hours per week, then click **Find my skill gap**.")

        st.subheader("Skills the app recognises")
        groups = skills_by_category()
        st.write(str(len(skills)) + " skills in " + str(len(groups)) + " categories. Capital letters don't matter, "
                 "and other ways to write a skill work too, like sklearn or powerbi.")
        # One expander per category, with its skills inside
        for category in groups:
            # get() keeps the category's own name if it has no nice name in CATEGORY_NAMES
            with st.expander(CATEGORY_NAMES.get(category, category)):
                st.write(", ".join(groups[category]))

        st.subheader("Source code")
        st.write("[skill-gap-finder on GitHub](https://github.com/Ganeshreddy29/skill-gap-finder)")


# Function: show the part 1 results (scores and skill gap).
# result is the dictionary from match_skills (the "match" part of build_roadmap's result).
def show_results(result):
    # Number of top skills compared (20)
    total_top = len(result["have"]) + len(result["missing"])

    st.write("Based on **" + str(result["total_postings"]) + "** real job postings for " + result["role"] + ".")

    # Words that did not match any skill
    if len(result["not_recognised"]) > 0:
        st.info("Not recognised: " + ", ".join(result["not_recognised"])
                + ". Check the spelling, or the skill may not be in our list yet.")

    # The two scores side by side
    left, right = st.columns(2)
    left.metric("Weighted score", str(result["weighted_score"]) + "%")
    right.metric("Simple score", str(result["simple_score"]) + "%")
    right.caption(str(len(result["have"])) + " of " + str(total_top) + " top skills")

    # Skills the student already has
    st.subheader("Skills you have")
    if len(result["have"]) > 0:
        st.write(", ".join(result["have"]))
    else:
        st.write("None of this role's top " + str(total_top) + " skills yet.")
    # Recognised skills that are not in this role's top 20
    if len(result["other_skills"]) > 0:
        st.write("Your other skills: " + ", ".join(result["other_skills"]) + ". They are not in this role's top "
                 + str(total_top) + ", so they don't change the score.")

    # Missing skills, most wanted first (match_skills already sorts them)
    st.subheader("Skills to learn")
    if len(result["missing"]) == 0:
        # Plain text, not a green box: the learning plan below shows the one success message
        st.write("You have all of this role's top skills!")
    else:
        # One row per missing skill, with the columns: skill, percent, priority
        table = pd.DataFrame(result["missing"])
        table = table.rename(columns={"percent": "wanted in (% of postings)"})
        # hide_index=True hides the row numbers; the format shows one decimal, like 40.0
        st.dataframe(table, hide_index=True, column_config={
            "wanted in (% of postings)": st.column_config.NumberColumn(format="%.1f"),
        })

    # The role's chart from day10.py, with a short caption under it
    st.image(chart_path(result["role"]),
             caption="Top 10 technical skills for " + result["role"] + ": the percent of job postings that ask for each one.")

    # The role's top 3 soft skills
    st.subheader("Top soft skills for this role")
    st.write(", ".join(result["top_soft_skills"]))

    # A short explanation of the two scores, hidden until it is clicked
    with st.expander("How is the score worked out?"):
        st.write("The **simple score** is the share of this role's top 20 technical skills that you have. "
                 "The **weighted score** gives more weight to skills that more postings ask for, "
                 "so a skill wanted in 60% of postings counts more than one wanted in 5%.")


# Function: a number with a word, like "1 step" or "22 steps" (adds an "s" when the number is not 1)
def count_text(number, word):
    if number == 1:
        return "1 " + word
    return str(number) + " " + word + "s"


# Function: the plan as a table with 6 columns (used on the page and in the CSV, so they always match)
def make_plan_table(plan):
    # columns= keeps only these 6 columns of each step, in this order
    table = pd.DataFrame(plan["steps"], columns=["step", "skill", "priority", "hours", "week", "reason"])
    return table.rename(columns={"week": "finish week"})


# Function: the plan as CSV text, with the same 6 columns as the plan table
def plan_to_csv(plan):
    # index=False: don't add pandas' row numbers as an extra column
    return make_plan_table(plan).to_csv(index=False)


# Function: show the learning plan (part 2). plan is the dictionary from build_roadmap.
def show_plan(plan):
    st.subheader("Your learning plan")
    steps = plan["steps"]

    # Nothing to learn? Show a success message instead of the plan
    if len(steps) == 0:
        st.success("No learning plan needed: you already have all of this role's top skills.")
    else:
        # The totals, for example: "22 steps, 470 hours in total: about 47 weeks at 10 hours a week."
        st.write(count_text(len(steps), "step") + ", " + count_text(plan["total_hours"], "hour")
                 + " in total: about " + count_text(plan["total_weeks"], "week")
                 + " at " + count_text(plan["hours_per_week"], "hour") + " a week.")

        # The plan table; hide_index=True hides the row numbers
        st.dataframe(make_plan_table(plan), hide_index=True)

        # Under the table: a button that saves the plan as a CSV file.
        # on_click="ignore": clicking it does not rerun the app, so the results stay on the page
        st.download_button("Download my plan (CSV)", data=plan_to_csv(plan), file_name="my_learning_plan.csv",
                           mime="text/csv", on_click="ignore")

        # One expander per step with the details, hidden until it is clicked
        for step in steps:
            title = "Step " + str(step["step"]) + ": " + step["skill"] + " (finish by week " + str(step["week"]) + ")"
            with st.expander(title):
                st.write("**Reason:** " + step["reason"])
                # Each free resource as a markdown link, [name](url), so it can be clicked
                links = []
                for resource in step["resources"]:
                    links.append("- [" + resource["name"] + "](" + resource["url"] + ")")
                # "\n" starts a new line, so the links show as a bullet list
                st.write("**Free resources:**\n" + "\n".join(links))
                st.write("**Practice idea:** " + step["practice"])

        # The roadmap data (roadmap.json) are estimates, so say so (as the README does)
        st.caption("Note: the hours, levels, prerequisites, resources and practice ideas were drafted "
                   "with AI assistance. They are rough estimates, not measured facts.")


# Function: build the whole page
def main():
    # The browser tab title
    st.set_page_config(page_title="Skill Gap Finder")
    show_sidebar()
    st.title("Skill Gap Finder")
    st.write("See which skills you are missing for a job role. The results come from real LinkedIn job postings (2023-2024).")

    # A form: the page only updates when the button is clicked
    with st.form("skills_form"):
        # A dropdown, so a student can never type a wrong role
        role = st.selectbox("Job role", ROLES)
        skills_text = st.text_input("Your skills, separated by commas", placeholder="python, sql, excel")
        # Whole numbers from 1 to 40 (all the numbers are ints, so the box gives back an int)
        hours_per_week = st.number_input("Hours you can study per week", min_value=1, max_value=40, value=10, step=1)
        submitted = st.form_submit_button("Find my skill gap")

    # Only after the button is clicked
    if submitted:
        # Nothing typed (or only commas and spaces)? Show a friendly warning instead of results
        if skills_text.replace(",", "").strip() == "":
            st.warning("Please type at least one skill, for example: python, sql, excel")
        else:
            # Build the plan once. build_roadmap splits the text at the commas (through match_skills)
            plan = build_roadmap(role, skills_text, hours_per_week)
            # Part 1 uses the plan's "match" part, so match_skills is not called a second time
            show_results(plan["match"])
            show_plan(plan)

    # The data credit, always at the bottom
    st.divider()
    st.caption('Data: Kaggle dataset "LinkedIn Job Postings (2023-2024)" by Arsh Koneru, licensed under '
               "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).")


# Streamlit runs app.py as "__main__" (with streamlit run, and in AppTest), so the page is built.
# When another file imports a function from app.py (day16.py does), the page is not built.
if __name__ == "__main__":
    main()
