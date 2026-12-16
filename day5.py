# Day 5: clean and check the job postings dataset (data/jobs.csv)

# os lets us check the size of a file
import os

# re = "regular expressions", used to find and replace text patterns
import re

import pandas as pd

# Show all columns when printing (instead of hiding some with "...")
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

INPUT_FILE = "data/jobs.csv"
OUTPUT_FILE = "data/jobs_clean.csv"

# Descriptions shorter than this (after cleaning) are too short to be useful
MIN_LENGTH = 200


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# Function: clean one description and return the cleaned text.
def clean_text(text):
    # Step 1: make it lowercase
    text = text.lower()
    # Step 2: remove web links (anything starting with http or www, up to the next space)
    text = re.sub(r"http\S+|www\S+", " ", text)
    # Step 3: replace newlines and tabs with a space
    text = re.sub(r"[\n\r\t]", " ", text)
    # Step 4: replace several spaces in a row with one space
    text = re.sub(r" +", " ", text)
    # Step 5: remove spaces at the start and end
    text = text.strip()
    return text


# ---- Step 1: load ----
heading("1. Load data/jobs.csv")
df = pd.read_csv(INPUT_FILE)
print("Shape:", df.shape)


# ---- Step 2: description length ----
heading("2. Description length (number of characters)")
# str.len() counts the characters in each description
df["desc_length"] = df["description"].str.len()
# describe() shows count, mean, min, max and more
print(df["desc_length"].describe())


# ---- Step 3: 5 shortest descriptions ----
heading("3. The 5 shortest descriptions")
# Sort from shortest to longest, then take the first 5 rows
shortest = df.sort_values("desc_length").head(5)
print(shortest[["title", "role", "desc_length"]])


# ---- Step 4: unique titles per role ----
heading("4. Unique job titles for each role")
for role in df["role"].unique():
    # unique() gives each title only once
    titles = df[df["role"] == role]["title"].unique()
    print()
    print(role, "-", len(titles), "unique titles:")
    for title in titles:
        print("  -", title)


# ---- Step 5: 1 random description per role ----
heading("5. One random description per role (first 300 characters)")
for role in df["role"].unique():
    # Pick 1 random row for this role (random_state=42 gives the same pick every time)
    row = df[df["role"] == role].sample(n=1, random_state=42)
    # .iloc[0] takes the first (and only) value
    description = row["description"].iloc[0]
    print()
    print("---", role, "---")
    # [:300] takes the first 300 characters
    print(description[:300])


# ---- Step 6: clean the text ----
heading("6. Clean descriptions into desc_clean")
# Run clean_text on every description
df["desc_clean"] = df["description"].apply(clean_text)
print(df[["role", "desc_clean"]].head())


# ---- Step 7: remove too-short descriptions ----
heading("7. Remove rows where desc_clean has fewer than " + str(MIN_LENGTH) + " characters")
# Count postings per role before removing
counts_before = df["role"].value_counts()
# Keep only rows with a long enough cleaned description
df = df[df["desc_clean"].str.len() >= MIN_LENGTH]
# Count postings per role after removing
counts_after = df["role"].value_counts()
# Removed = before - after (fill_value=0 handles a role that lost all its rows)
removed = counts_before.subtract(counts_after, fill_value=0)
print("Rows removed per role:")
print(removed)


# ---- Step 8: remove search-rating gig jobs ----
heading("8. Remove 'online data analyst' gig jobs")
# True for titles that contain "online data analyst" (case=False ignores capital letters)
is_gig = df["title"].str.contains("online data analyst", case=False)
# sum() counts the Trues = number of rows we are removing
print("Rows removed:", is_gig.sum())
# Keep only the rows that are NOT gig jobs (~ means "not")
df = df[~is_gig]


# ---- Step 9: postings per role after cleaning ----
heading("9. Postings per role after cleaning")
print(df["role"].value_counts())


# ---- Step 10: save ----
heading("10. Save to " + OUTPUT_FILE)
# index=False means don't save pandas' row numbers as an extra column
df.to_csv(OUTPUT_FILE, index=False)
# File size in bytes, converted to megabytes
size_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024)
print("Final shape:", df.shape)
print("File size:", round(size_mb, 2), "MB")
