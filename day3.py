# Day 3: pandas basics - loading and cleaning a CSV of job postings

# Import pandas and give it the short name "pd" (everyone does this)
import pandas as pd

# Show all columns when printing (instead of hiding some with "...")
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)


# Small helper function: print a heading so each step is easy to see
def heading(title):
    print()
    print("=" * 50)
    print(title)
    print("=" * 50)


# ---- Step 1: load the CSV ----
heading("1. Load jobs_sample.csv")
# read_csv turns the CSV file into a DataFrame (a table with rows and columns)
df = pd.read_csv("jobs_sample.csv")
print("Loaded", len(df), "rows")


# ---- Step 2: first 5 rows and shape ----
heading("2. First 5 rows and shape")
# head() shows the first 5 rows
print(df.head())
# shape is (number of rows, number of columns)
print("Shape:", df.shape)


# ---- Step 3: missing values ----
heading("3. Missing values in each column")
# isnull() marks empty cells as True; sum() counts the Trues per column
print(df.isnull().sum())


# ---- Step 4: fill missing locations ----
heading("4. Fill missing locations with 'Unknown'")
# fillna replaces empty cells in the location column with "Unknown"
df["location"] = df["location"].fillna("Unknown")
# Show the rows that were filled
print(df[df["location"] == "Unknown"][["job_id", "title", "location"]])


# ---- Step 5: remove duplicates ----
heading("5. Remove duplicate rows")
# Remember the row count before removing duplicates
rows_before = len(df)
# drop_duplicates removes rows that are exact copies of an earlier row
df = df.drop_duplicates()
print("Rows before:", rows_before)
print("Rows left:", len(df))


# ---- Step 6: postings per role ----
heading("6. Number of postings per role")
# value_counts counts how many times each role appears
print(df["role"].value_counts())


# ---- Step 7: only Data Analyst postings ----
heading("7. Data Analyst postings (titles)")
# Keep only the rows where role is "Data Analyst"
analyst_jobs = df[df["role"] == "Data Analyst"]
# Print each title on its own line
for title in analyst_jobs["title"]:
    print("-", title)


# ---- Step 8: lowercase description column ----
heading("8. Add desc_lower column")
# str.lower() makes every description lowercase and saves it in a new column
df["desc_lower"] = df["description"].str.lower()
print(df[["job_id", "desc_lower"]].head())


# ---- Step 9: count postings that mention SQL ----
heading("9. Postings that mention 'sql'")
# str.contains gives True/False for each row; sum() counts the Trues
# Note: "mysql" also counts, because it contains "sql"
sql_count = df["desc_lower"].str.contains("sql").sum()
print("Postings mentioning sql:", sql_count)
