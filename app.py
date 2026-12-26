# app.py: Skill Gap Finder web app (parts 1 and 2).
# A student picks a role, types their skills and how many hours they can study per week,
# and sees their match score, their skill gap and a step-by-step learning plan.
# Start it with:  streamlit run app.py

import pandas as pd
import streamlit as st

# Reuse build_roadmap from roadmap.py. It calls match_skills (matcher.py) itself,
# so the app and the scripts always give the same answers.
from roadmap import build_roadmap


# The 4 roles (from day4.py)
ROLES = ["Data Analyst", "Java Developer", "ML Engineer", "Web Developer"]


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
        st.success("You have all of this role's top skills!")
    else:
        # One row per missing skill, with the columns: skill, percent, priority
        table = pd.DataFrame(result["missing"])
        table = table.rename(columns={"percent": "wanted in (% of postings)"})
        # hide_index=True hides the row numbers; the format shows one decimal, like 40.0
        st.dataframe(table, hide_index=True, column_config={
            "wanted in (% of postings)": st.column_config.NumberColumn(format="%.1f"),
        })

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

        # A table with one row per step: keep only these 6 columns, in this order
        table = pd.DataFrame(steps)
        table = table[["step", "skill", "priority", "hours", "week", "reason"]]
        table = table.rename(columns={"week": "finish week"})
        # hide_index=True hides the row numbers
        st.dataframe(table, hide_index=True)

        # Under the table: one expander per step with the details, hidden until it is clicked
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


# ---- The page ----
# The browser tab title
st.set_page_config(page_title="Skill Gap Finder")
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
