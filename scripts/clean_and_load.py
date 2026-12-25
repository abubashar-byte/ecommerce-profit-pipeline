import os
import sqlite3
import pandas as pd

os.makedirs("database", exist_ok=True)

def clean_currency(series):
    return pd.to_numeric(
        series.astype(str).str.replace("$", "", regex=False).str.replace(",", "", regex=False).str.strip(),
        errors="coerce"
    ).fillna(0.0)

def clean_dates(series):
    parsed = pd.to_datetime(series, format='%Y-%m-%d', errors='coerce')
    mask = parsed.isna()
    parsed[mask] = pd.to_datetime(series[mask], format='%d/%m/%Y', errors='coerce')
    mask = parsed.isna()
    parsed[mask] = pd.to_datetime(series[mask], format='%b %d, %Y', errors='coerce')
    return parsed.dt.strftime('%Y-%m-%d')

# 1. Extract
products = pd.read_csv("raw_data/products.csv")
orders = pd.read_csv("raw_data/orders.csv")
refunds = pd.read_csv("raw_data/refunds.csv")
ads_spend = pd.read_csv("raw_data/ads_spend.csv")

raw_orders_count = len(orders)

# 2. Clean Products
products["category"] = (
    products["category"]
    .astype(str)
    .str.strip()
    .str.title()
    .replace({"Elec": "Electronics"})
)
products["product_name"] = products["product_name"].astype(str).str.strip()

# 3. Clean Orders
orders["order_status"] = orders["order_status"].astype(str).str.strip().str.title()
orders["order_date"] = clean_dates(orders["order_date"])
orders["unit_price"] = clean_currency(orders["unit_price"])
orders["discount"] = pd.to_numeric(orders["discount"], errors="coerce").fillna(0.0)
orders = orders.drop_duplicates(subset=["order_id", "product_id"]).copy()
dupes_removed = raw_orders_count - len(orders)

# 4. Clean Refunds
refunds["refund_date"] = clean_dates(refunds["refund_date"])
refunds["refund_amount"] = clean_currency(refunds["refund_amount"])
refunds["refund_reason"] = refunds["refund_reason"].fillna("Not Specified").astype(str).str.strip()
refunds.loc[refunds["refund_reason"] == "", "refund_reason"] = "Not Specified"

# 5. Clean Ads Spend
ads_spend["date"] = clean_dates(ads_spend["date"])
ads_spend["channel"] = ads_spend["channel"].astype(str).str.strip().str.title()
ads_spend["spend_amount"] = pd.to_numeric(ads_spend["spend_amount"], errors="coerce").fillna(0.0)

# 6. Build Combined fact_sales Table (Completed Orders Only)
completed_orders = orders[orders["order_status"] == "Completed"].copy()

refunds_by_order = refunds.groupby("order_id", as_index=False)["refund_amount"].sum()

fact_sales = completed_orders.merge(
    products[["product_id", "product_name", "category", "cost_price"]],
    on="product_id",
    how="left"
).merge(
    refunds_by_order,
    on="order_id",
    how="left"
)

fact_sales["refund_amount"] = fact_sales["refund_amount"].fillna(0.0)
fact_sales["gross_revenue"] = (fact_sales["quantity"] * fact_sales["unit_price"]) - fact_sales["discount"]
fact_sales["total_cogs"] = fact_sales["quantity"] * fact_sales["cost_price"]
fact_sales["net_revenue"] = fact_sales["gross_revenue"] - fact_sales["refund_amount"]
fact_sales["gross_profit"] = fact_sales["net_revenue"] - fact_sales["total_cogs"]

# 7. Load to SQLite Database
db_path = "database/ecommerce.db"
with sqlite3.connect(db_path) as conn:
    products.to_sql("products", conn, if_exists="replace", index=False)
    orders.to_sql("orders", conn, if_exists="replace", index=False)
    refunds.to_sql("refunds", conn, if_exists="replace", index=False)
    ads_spend.to_sql("ads_spend", conn, if_exists="replace", index=False)
    fact_sales.to_sql("fact_sales", conn, if_exists="replace", index=False)

# 8. Log Summary
print("=== DATA CLEANING & LOAD COMPLETE ===")
print(f"Raw orders read      : {raw_orders_count}")
print(f"Duplicates removed   : {dupes_removed}")
print(f"Completed orders     : {len(fact_sales)}")
print(f"Total Gross Revenue  : ${fact_sales['gross_revenue'].sum():,.2f}")
print(f"Total Refunds        : ${fact_sales['refund_amount'].sum():,.2f}")
print(f"Total Ads Spend      : ${ads_spend['spend_amount'].sum():,.2f}")
net_profit = fact_sales["gross_profit"].sum() - ads_spend["spend_amount"].sum()
print(f"Total Net Profit     : ${net_profit:,.2f}")
print(f"Database saved to    : {db_path}")
