# app.py: Skill Gap Finder web app (part 1).
# A student picks a role, types their skills, and sees their match score and skill gap.
# Start it with:  streamlit run app.py

import pandas as pd
import streamlit as st

# Reuse match_skills from matcher.py, so the app and the scripts always give the same answers
from matcher import match_skills


# The 4 roles (from day4.py)
ROLES = ["Data Analyst", "Java Developer", "ML Engineer", "Web Developer"]


# Function: show the results for one role and the skills the student typed
def show_results(role, skills_text):
    # match_skills splits the text at the commas and does all the matching
    result = match_skills(role, skills_text)
    # Number of top skills compared (20)
    total_top = len(result["have"]) + len(result["missing"])

    st.write("Based on **" + str(result["total_postings"]) + "** real job postings for " + role + ".")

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
    submitted = st.form_submit_button("Find my skill gap")

# Only after the button is clicked
if submitted:
    # Nothing typed (or only commas and spaces)? Show a friendly warning instead of results
    if skills_text.replace(",", "").strip() == "":
        st.warning("Please type at least one skill, for example: python, sql, excel")
    else:
        show_results(role, skills_text)

# The data credit, always at the bottom
st.divider()
st.caption('Data: Kaggle dataset "LinkedIn Job Postings (2023-2024)" by Arsh Koneru, licensed under '
           "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).")
