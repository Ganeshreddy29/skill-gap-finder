# Day 4: collect job postings for our 4 roles from the big Kaggle dataset
# Dataset: "LinkedIn Job Postings (2023-2024)" by Arsh Koneru (Kaggle, CC BY-SA 4.0)

# os lets us check the size of a file
import os

import pandas as pd


# Where the big raw file is, and where we save our small file
RAW_FILE = "data/raw/postings.csv"
OUTPUT_FILE = "data/jobs.csv"

# The only columns we need (reading fewer columns is faster and uses less memory)
COLUMNS = ["job_id", "title", "company_name", "location", "description"]

# Most postings we keep for each role
MAX_PER_ROLE = 60

# Each role and the keywords to look for in the lowercase job title
role_keywords = {
    "Data Analyst": ["data analyst"],
    "ML Engineer": ["machine learning engineer", "ml engineer"],
    "Java Developer": ["java developer", "java engineer", "java software"],
    "Web Developer": [
        "web developer",
        "frontend developer",
        "front end developer",
        "front-end developer",
    ],
}


# Function: return the role for a lowercase job title, or None if no role matches.
def get_role(title):
    # Check each role and its keywords
    for role in role_keywords:
        for keyword in role_keywords[role]:
            # Is the keyword somewhere in the title?
            if keyword in title:
                # Safety check: never count "javascript" titles as Java Developer
                if role == "Java Developer" and "javascript" in title:
                    continue
                return role
    # No keyword matched
    return None


# ---- Load the raw data ----
print("Loading", RAW_FILE, "(this can take a little while)...")
# usecols = only read the columns we listed
df = pd.read_csv(RAW_FILE, usecols=COLUMNS)

# Shape = (rows, columns)
print("Shape:", df.shape)
print()
print("Missing values per column:")
print(df.isnull().sum())

# ---- Drop rows with no title or no description ----
df = df.dropna(subset=["title", "description"])
print()
print("Rows after dropping empty title/description:", len(df))

# ---- Add a role column ----
# Lowercase every title, then run get_role on each one
df["role"] = df["title"].str.lower().apply(get_role)

# Keep only rows that got one of our 4 roles (role is not None)
df = df[df["role"].notnull()]
print("Rows that match one of the 4 roles:", len(df))

# ---- Remove duplicates ----
# Two rows count as the same posting if title, company and description are the same
df = df.drop_duplicates(subset=["title", "company_name", "description"])
print("Rows after removing duplicates:", len(df))

# ---- Postings per role ----
print()
print("Postings per role (before limiting):")
print(df["role"].value_counts())

# ---- Keep at most 60 postings per role ----
# List to collect the smaller table for each role
parts = []
for role in role_keywords:
    # All rows for this role
    role_rows = df[df["role"] == role]
    # If there are too many, pick 60 at random (random_state=42 gives the same pick every time)
    if len(role_rows) > MAX_PER_ROLE:
        role_rows = role_rows.sample(n=MAX_PER_ROLE, random_state=42)
    parts.append(role_rows)

# Join the 4 smaller tables back into one table
jobs = pd.concat(parts)

# ---- Save the result ----
# index=False means don't save pandas' row numbers as an extra column
jobs.to_csv(OUTPUT_FILE, index=False)

# File size in bytes, converted to megabytes
size_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024)

print()
print("Postings per role (saved):")
print(jobs["role"].value_counts())
print()
print("Saved to", OUTPUT_FILE)
print("Final shape:", jobs.shape)
print("File size:", round(size_mb, 2), "MB")
