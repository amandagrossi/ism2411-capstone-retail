"""
ISM2411 Capstone — Retail Store Sales
Author: Amanda Grossi Ferreira

Initial dataset inspection only.
AI disclosure: Codex assisted with project setup and pandas inspection syntax.
"""

import pandas as pd


# Load the raw capstone dataset from the project's data folder.
df = pd.read_csv("data/capstone_retail.csv")

# Inspect the dataset before making any cleaning decisions.
print("Rows and columns:", df.shape)
print("\nFirst five rows:")
print(df.head())

print("\nColumn information:")
df.info()

print("\nMissing values by column:")
print(df.isnull().sum())

print("\nSummary statistics:")
print(df.describe(include="all"))


# ── 2. CLEAN ────────────────────────────────────────────────────────────────

# Standardize column names so they are easier to use consistently in Python.
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
)

print("\nStandardized column names:")
print(df.columns.tolist())

# Remove exact duplicate order rows so they are not counted twice.
duplicate_count = df.duplicated().sum()
df = df.drop_duplicates().copy()
print("Exact duplicate rows removed:", duplicate_count)
print("Rows remaining after duplicate removal:", len(df))

# Convert valid order dates to datetime. "mixed" accepts the alternate date
# formats in the file, while errors="coerce" marks junk and blanks as NaT.
raw_order_date = df["order_date"].copy()
df["order_date"] = pd.to_datetime(
    df["order_date"], format="mixed", errors="coerce"
)

invalid_date_mask = df["order_date"].isna()
print("\nUnusable order dates:", invalid_date_mask.sum())
print("Original values that could not be parsed:")
print(raw_order_date[invalid_date_mask].value_counts(dropna=False))

# Orders without a usable date cannot support reliable time-based analysis.
# Remove only those rows and report the remaining size for documentation.
df = df.dropna(subset=["order_date"]).copy()
print("Rows remaining after date cleaning:", len(df))

# Convert prices such as "$1,299.00" and "-$45.00" from text to numbers.
# Negative prices are preserved because they represent returned merchandise.
raw_unit_price = df["unit_price"].copy()
clean_unit_price = (
    df["unit_price"]
    .astype("string")
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["unit_price"] = pd.to_numeric(clean_unit_price, errors="coerce")

failed_price_mask = df["unit_price"].isna()
print("\nUnit prices that failed conversion:", failed_price_mask.sum())
if failed_price_mask.any():
    print(raw_unit_price[failed_price_mask].value_counts(dropna=False))

print("Negative unit prices retained as returns:", (df["unit_price"] < 0).sum())
print("Unit price data type:", df["unit_price"].dtype)

# Normalize category spacing and capitalization before looking for typos.
df["product_category"] = (
    df["product_category"]
    .astype("string")
    .str.strip()
    .str.title()
)

print("\nProduct categories after spacing and capitalization cleanup:")
print(df["product_category"].value_counts(dropna=False).sort_index())

# Correct the two remaining misspellings revealed by the frequency table.
df["product_category"] = df["product_category"].replace(
    {
        "Electronix": "Electronics",
        "Furnitu Re": "Furniture",
    }
)

print("\nFinal cleaned product categories:")
print(df["product_category"].value_counts(dropna=False).sort_index())

# Preserve orders with an unknown region without guessing a geographic value.
missing_region_count = df["region"].isna().sum()
df["region"] = df["region"].fillna("Unknown")
print("\nMissing regions labeled Unknown:", missing_region_count)

# A sale cannot have zero units, and 9,999 is an obvious data-entry error.
# Mark these impossible quantities as missing before calculating the median.
invalid_quantity_mask = (
    (df["quantity_sold"] <= 0) | (df["quantity_sold"] == 9999)
)
invalid_quantity_count = invalid_quantity_mask.sum()
df.loc[invalid_quantity_mask, "quantity_sold"] = pd.NA

# Use the median valid quantity because it is resistant to extreme values and
# preserves orders whose quantity was missing or invalid.
quantity_fill_value = df["quantity_sold"].median()
missing_quantity_count = df["quantity_sold"].isna().sum()
df["quantity_sold"] = (
    df["quantity_sold"]
    .fillna(quantity_fill_value)
    .astype("Int64")
)

print("Impossible quantities replaced:", invalid_quantity_count)
print("Missing/invalid quantities filled:", missing_quantity_count)
print("Quantity fill value (median):", quantity_fill_value)
print("Remaining missing values:")
print(df.isna().sum())

# Calculate line revenue after price and quantity have been cleaned. Negative
# revenue is retained because it represents a merchandise return.
df["revenue"] = df["unit_price"] * df["quantity_sold"]
print("\nCalculated revenue column created.")
print("Negative-revenue return rows:", (df["revenue"] < 0).sum())

# Save the fully cleaned dataset for the later analysis milestone.
CLEAN_DATA_FILE = "data/clean_data.csv"
df.to_csv(CLEAN_DATA_FILE, index=False)
print("Cleaned shape:", df.shape)
print("Saved cleaned data to:", CLEAN_DATA_FILE)


# ── 3. BUSINESS QUESTIONS AND ANALYSIS ─────────────────────────────────
# Stop here until you personally choose 3–5 business questions and receive
# your instructor's feedback, as required by the capstone AI-use policy.
