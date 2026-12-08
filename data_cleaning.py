import pandas as pd

# 1. Read data
df = pd.read_csv("crime_dirty.csv", dtype=str)

print("Before cleaning:", df.shape)

# 2. Remove extra spaces and unwanted characters
df.columns = df.columns.str.strip()

for col in df.columns:
    df[col] = df[col].str.strip()
    df[col] = df[col].str.replace(
        r"[\x00-\x1f\x7f]", "", regex=True
    )

# 3. Replace empty strings
df = df.replace(r"^\s*$", pd.NA, regex=True)

# 4. Remove blank rows
df = df.dropna(how="all")

# 5. Standardize text
df["INCIDENT_NUMBER"] = df["INCIDENT_NUMBER"].str.upper()
df["DISTRICT"] = df["DISTRICT"].str.upper()
df["OFFENSE_DESCRIPTION"] = df["OFFENSE_DESCRIPTION"].str.upper()

df["OFFENSE_CODE_GROUP"] = df["OFFENSE_CODE_GROUP"].str.title()
df["DAY_OF_WEEK"] = df["DAY_OF_WEEK"].str.title()
df["UCR_PART"] = df["UCR_PART"].str.title()
df["STREET"] = df["STREET"].str.title()

# 6. Handle missing text values
columns = [
    "DISTRICT",
    "REPORTING_AREA",
    "OFFENSE_CODE_GROUP",
    "OFFENSE_DESCRIPTION",
    "UCR_PART",
    "STREET"
]

for col in columns:
    df[col] = df[col].fillna("Unknown")

# 7. Standardize shooting values
df["SHOOTING"] = df["SHOOTING"].str.upper()
df["SHOOTING"] = df["SHOOTING"].replace({
    "Y": "Yes",
    "YES": "Yes",
    "N": "No",
    "NO": "No"
})

df["SHOOTING"] = df["SHOOTING"].fillna("Unknown")

# 8. Convert numeric data types
for col in ["YEAR", "MONTH", "HOUR"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df[col] = df[col].where(df[col] % 1 == 0)
    df[col] = df[col].astype("Int64")

# 9. Convert date and time
df["OCCURRED_ON_DATE"] = pd.to_datetime(
    df["OCCURRED_ON_DATE"],
    format="mixed",
    errors="coerce"
)

# 10. Correct invalid months
invalid_month = ~df["MONTH"].between(1, 12).fillna(False)

df.loc[invalid_month, "MONTH"] = (
    df.loc[invalid_month, "OCCURRED_ON_DATE"]
    .dt.month.astype("Int64")
)

# 11. Correct invalid hours
invalid_hour = ~df["HOUR"].between(0, 23).fillna(False)

df.loc[invalid_hour, "HOUR"] = (
    df.loc[invalid_hour, "OCCURRED_ON_DATE"]
    .dt.hour.astype("Int64")
)

# 12. Extract date and time
df["Date"] = df["OCCURRED_ON_DATE"].dt.date
df["Time"] = df["OCCURRED_ON_DATE"].dt.time

# 13. Clean geographic coordinates
df["Lat"] = pd.to_numeric(df["Lat"], errors="coerce")
df["Long"] = pd.to_numeric(df["Long"], errors="coerce")

invalid_location = (
    ~df["Lat"].between(-90, 90)
    | ~df["Long"].between(-180, 180)
    | ((df["Lat"] == -1) & (df["Long"] == -1))
    | ((df["Lat"] == 0) & (df["Long"] == 0))
)

df.loc[invalid_location, ["Lat", "Long"]] = float("nan")

# 14. Correct location column
df["Location"] = pd.NA

valid_location = df["Lat"].notna() & df["Long"].notna()

df.loc[valid_location, "Location"] = (
    "("
    + df.loc[valid_location, "Lat"].astype(str)
    + ", "
    + df.loc[valid_location, "Long"].astype(str)
    + ")"
)

# 15. Remove duplicate rows
df = df.drop_duplicates()

# 16. Reset index
df = df.reset_index(drop=True)

# 17. Check data after cleaning
print("After cleaning:", df.shape)

print("\nDuplicates:", df.duplicated().sum())

print("\nMissing values:")
print(df.isna().sum())

print("\nData types:")
print(df.dtypes)

print("\nMonth range:")
print(df["MONTH"].min(), df["MONTH"].max())

print("\nHour range:")
print(df["HOUR"].min(), df["HOUR"].max())

print("\nCleaned data:")
print(df.head())

# 18. Save cleaned data
df.to_csv("crime_cleaned.csv", index=False)

print("\nCleaning completed successfully")