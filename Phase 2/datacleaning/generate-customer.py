import pandas as pd
import random
from pathlib import Path

# 1. SETUP
folder = Path(__file__).parent

input_path = folder / "final_retail_data.csv"
output_path = folder / "customer_data.csv"

random.seed(42)

df = pd.read_csv(input_path)

# Clean column names
df.columns = df.columns.str.strip()

print(df.columns.tolist())


# 2. COUNTRY ID MAPPING
country_map = {
    "United Kingdom": 1,
    "France": 2,
    "USA": 3,
    "Belgium": 4,
    "Australia": 5,
    "Eire": 6,
    "Germany": 7,
    "Portugal": 8,
    "Japan": 9,
    "Denmark": 10,
    "Nigeria": 11,
    "Netherlands": 12,
    "Poland": 13,
    "Spain": 14,
    "Channel Islands": 15,
    "Italy": 16,
    "Cyprus": 17,
    "Greece": 18,
    "Norway": 19,
    "Austria": 20,
    "Sweden": 21,
    "United Arab Emirates": 22,
    "Finland": 23,
    "Switzerland": 24,
    "Unspecified": 25,
    "Malta": 26,
    "Bahrain": 27,
    "RSA": 28,
    "Bermuda": 29,
    "Hong Kong": 30,
    "Singapore": 31,
    "Thailand": 32,
    "Israel": 33,
    "Lithuania": 34,
    "West Indies": 35,
    "Lebanon": 36,
    "Korea": 37,
    "Brazil": 38,
    "Canada": 39,
    "Iceland": 40,
    "Saudi Arabia": 41,
    "Czech Republic": 42,
    "European Community": 43
}


# 3. DUMMY NAME DATA
first_names = [
    "Liam", "Noah", "Ethan", "Lucas", "Oliver",
    "Emma", "Olivia", "Sophia", "Ava", "Mia",
    "Daniel", "James", "Henry", "Leo", "Ryan",
    "Grace", "Chloe", "Ella", "Lily", "Sofia",
    "Kezia", "Vallerie"
]

last_names = [
    "Smith", "Brown", "Wilson", "Taylor", "Lee",
    "Martin", "Clark", "Walker", "Hall", "Young",
    "Lewis", "King", "Wright", "Green", "Baker",
    "Adams", "Hill", "Scott", "Turner", "Parker",
    "Jayanthi", "Anne", "Eileen"
]


# 4. GET ONE COUNTRY PER CUSTOMER

# If the same customer appears many times,
# use their most frequently occurring country.

customer_country = (
    df.groupby("CustomerID")["Country"]
    .agg(lambda x: x.mode().iloc[0])
    .reset_index()
)


# 5. MAP COUNTRY TO COUNTRY ID

customer_country["countryId"] = (
    customer_country["Country"]
    .map(country_map)
)


# Check for countries that failed to map
missing_country = customer_country[
    customer_country["countryId"].isna()
]

if len(missing_country) > 0:
    print("\nWARNING: Some countries could not be mapped:")
    print(missing_country)

    raise ValueError(
        "Customer generation stopped because some countries have no countryId."
    )


# 6. GENERATE CUSTOMER NAME + EMAIL

def generate_customer(row):

    customer_id = int(row["CustomerID"])

    # Special required dummy customer
    if customer_id == 26096:
        name = "dummy"
        email = "dummy26096@example.com"

    else:
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)

        name = f"{first_name} {last_name}"

        email = (
            f"{first_name.lower()}."
            f"{last_name.lower()}"
            f"{customer_id}@example.com"
        )

    return pd.Series([
        name,
        email
    ])


customer_country[
    ["customerName", "email"]
] = customer_country.apply(
    generate_customer,
    axis=1
)


# 7. PREPARE FINAL CUSTOMER DATA

customer_data = customer_country[
    [
        "CustomerID",
        "countryId",
        "customerName",
        "email"
    ]
].copy()

customer_data["CustomerID"] = (
    customer_data["CustomerID"]
    .astype(int)
)

customer_data["countryId"] = (
    customer_data["countryId"]
    .astype(int)
)


# 8. SUMMARY

print("\n===== CUSTOMER DATA SUMMARY =====")

print(
    "Total customers:",
    len(customer_data)
)

print("\nSample:")
print(customer_data.head(10))


# Check special customer
dummy_customer = customer_data[
    customer_data["CustomerID"] == 26096
]

print("\nCustomer 26096:")
print(dummy_customer)


# 9. EXPORT

customer_data.to_csv(
    output_path,
    index=False
)

print("\nCustomer generation finished.")
print("Output:", output_path)