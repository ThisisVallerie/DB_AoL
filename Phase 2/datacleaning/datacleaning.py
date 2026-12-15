import pandas as pd
from pathlib import Path


# 1. LOAD DATA
folder = Path(__file__).parent

input_path = folder / "online_retail_data.csv"
output_path = folder / "final_retail_data.csv"

df = pd.read_csv(input_path)
df.rename(columns={"Customer ID": "CustomerID"}, inplace=True)

original_count = len(df)

print("Total original rows:", original_count)


# 2. BASIC TEXT CLEANING
# Country:
# - trim leading/trailing spaces
# - standardize capitalization
df["Country"] = (
    df["Country"]
    .astype("string")
    .str.strip()
    .str.title()
)

# Fix abbreviations affected by .str.title()
country_corrections = {
    "Usa": "USA",
    "Rsa": "RSA"
}

df["Country"] = df["Country"].replace(country_corrections)


# Description:
# - trim leading/trailing spaces
# - otherwise keep original content
df["Description"] = (
    df["Description"]
    .astype("string")
    .str.strip()
)

# Invoice:
# - trim spaces
df["Invoice"] = (
    df["Invoice"]
    .astype("string")
    .str.strip()
)


# 3. LABEL + CHECK ROWS TO DELETE
# Rule 1:
# Quantity = 0
# → neither sale nor return
quantity_zero = df["Quantity"] == 0


# Rule 2:
# Price <= 0 AND Customer ID missing
# → likely internal adjustment / non-customer record
invalid_price_customer = (
    (df["Price"] <= 0)
    &
    (df["CustomerID"].isna())
)


# Combine all delete conditions
delete_rows = (
    quantity_zero
    |
    invalid_price_customer
)


# Temporary label for inspection
df["CleaningDecision"] = "Keep"

df.loc[
    delete_rows,
    "CleaningDecision"
] = "Delete"


# Count rows BEFORE deletion
deleted_count = delete_rows.sum()

deleted_percentage = (
    deleted_count / original_count
) * 100


print("\n===== DELETE CHECK =====")
print("Rows marked for deletion:", deleted_count)
print(f"Deletion percentage: {deleted_percentage:.2f}%")


# Check 10% limit
if deleted_percentage > 10:
    raise ValueError(
        "Cleaning stopped: rows marked for deletion exceed 10% of the original dataset."
    )
else:
    print("Deletion is within the 10% limit.")


# 4. DELETE INVALID ROWS

df = df[df["CleaningDecision"] != "Delete"].copy()

df = df.drop(columns=["CleaningDecision"])


# 5. HANDLE CANCELLATIONS / RETURNS

# Every Quantity < 0 is considered
# a cancellation / return
negative_quantity = df["Quantity"] < 0


# Add C in front of Invoice if it does not
# already start with C
needs_c_prefix = (
    negative_quantity
    &
    ~df["Invoice"].str.upper().str.startswith("C", na=False)
)

df.loc[
    needs_c_prefix,
    "Invoice"
] = (
    "C"
    + df.loc[
        needs_c_prefix,
        "Invoice"
    ]
)


# Append "(Cancellation/ Return)"
# to Description for ALL negative quantities
cancel_tag = "(Cancellation/ Return)"

needs_cancel_tag = (
    negative_quantity
    &
    ~df["Description"].fillna("").str.contains(
        r"\(Cancellation/ Return\)",
        regex=True
    )
)


# If Description exists
has_description = (
    needs_cancel_tag
    &
    df["Description"].notna()
)

df.loc[
    has_description,
    "Description"
] = (
    df.loc[
        has_description,
        "Description"
    ]
    + " "
    + cancel_tag
)


# If Description is NULL
no_description = (
    needs_cancel_tag
    &
    df["Description"].isna()
)

df.loc[
    no_description,
    "Description"
] = cancel_tag


# 6. HANDLE FREEBIES

# Price = 0 AND Customer ID exists
# → treat as freebie / promotional item
freebie = (
    (df["Price"] == 0)
    &
    (df["CustomerID"].notna())
)

freebie_tag = "(Freebie)"

needs_freebie_tag = (
    freebie
    &
    ~df["Description"].fillna("").str.contains(
        r"\(Freebie\)",
        regex=True
    )
)


# Description already exists
has_description = (
    needs_freebie_tag
    &
    df["Description"].notna()
)

df.loc[
    has_description,
    "Description"
] = (
    df.loc[
        has_description,
        "Description"
    ]
    + " "
    + freebie_tag
)


# Description is NULL
no_description = (
    needs_freebie_tag
    &
    df["Description"].isna()
)

df.loc[
    no_description,
    "Description"
] = freebie_tag


# 7. FILL MISSING CUSTOMER IDs

# All retained rows with missing Customer ID
# will use Customer ID 26096

missing_customer_count = (
    df["CustomerID"].isna().sum()
)

df["CustomerID"] = (
    df["CustomerID"]
    .fillna(26096)
)


# 8. CLEAN CUSTOMER ID FORMAT

# Convert values like 26096.0 → 26096
df["CustomerID"] = (
    df["CustomerID"]
    .astype("Int64")
)


# 9. FORMAT INVOICE DATE FOR MYSQL

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

invalid_dates = df["InvoiceDate"].isna().sum()

print("\nInvalid InvoiceDate values:", invalid_dates)

df["InvoiceDate"] = df["InvoiceDate"].dt.strftime(
    "%Y-%m-%d %H:%M:%S"
)


# 10. FINAL SUMMARY

final_count = len(df)

print("\n===== CLEANING SUMMARY =====")

print("Original rows:", original_count)
print("Deleted rows:", deleted_count)
print("Final rows:", final_count)

print(
    f"Deleted percentage: "
    f"{deleted_percentage:.2f}%"
)

print(
    "Missing Customer IDs replaced with 26096:",
    missing_customer_count
)

print(
    "Invoices given C prefix:",
    needs_c_prefix.sum()
)

print(
    "Cancellation/Return rows:",
    negative_quantity.sum()
)

print(
    "Freebie rows:",
    freebie.sum()
)


# 11. EXPORT FINAL DATA

df.to_csv(
    output_path,
    index=False
)

print("\nCleaning finished.")
print("Final file:", output_path)