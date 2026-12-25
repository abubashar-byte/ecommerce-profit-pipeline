import os
import random
from datetime import datetime, timedelta
import pandas as pd

os.makedirs("raw_data", exist_ok=True)
random.seed(42)

# 1. Products CSV (with messy categories)
products_data = [
    ("P101", "Wireless Earbuds", "electronics", 22.00, 120, 30),
    ("P102", "Smart Watch", "Electronics ", 45.00, 18, 25),
    ("P103", "Laptop Stand", "ELEC", 14.50, 85, 20),
    ("P104", "Yoga Mat", "Fitness", 9.00, 150, 40),
    ("P105", "Protein Shaker", " fitness ", 4.50, 12, 35),
    ("P106", "Resistance Bands", "FITNESS", 6.00, 95, 25),
    ("P107", "Ceramic Mug", "Home & Kitchen", 3.50, 200, 50),
    ("P108", "French Press", "home & kitchen ", 15.00, 10, 20),
    ("P109", "Desk Lamp", "Home & Kitchen", 12.00, 60, 15),
    ("P110", "Water Bottle", "Fitness", 7.00, 45, 25),
]
products_df = pd.DataFrame(
    products_data,
    columns=["product_id", "product_name", "category", "cost_price", "current_stock", "reorder_level"],
)
products_df.to_csv("raw_data/products.csv", index=False)

# Helper for messy date formatting
def messy_date(dt):
    fmt = random.choice(["%Y-%m-%d", "%d/%m/%Y", "%b %d, %Y"])
    return dt.strftime(fmt)

# 2. Orders CSV (600 orders + duplicates + messy strings/prices)
start_date = datetime(2026, 7, 1)
price_map = {
    "P101": 59.99, "P102": 119.99, "P103": 39.99, "P104": 29.99, "P105": 14.99,
    "P106": 19.99, "P107": 12.99, "P108": 38.99, "P109": 34.99, "P110": 24.99,
}
statuses = ["Completed", " completed ", "COMPLETED", "Cancelled", "cancelled "]

orders_rows = []
order_ids = []
for i in range(1, 601):
    oid = f"ORD-{1000 + i}"
    order_ids.append(oid)
    odate = start_date + timedelta(days=random.randint(0, 170))
    cid = f"CUST-{random.randint(1, 280)}"
    pid = random.choice(list(price_map.keys()))
    qty = random.randint(1, 4)
    raw_price = price_map[pid]
    unit_price = f"${raw_price:.2f}" if random.random() < 0.4 else f"{raw_price:.2f}"
    discount = "" if random.random() < 0.25 else round(random.choice([0, 2, 5, 10]), 2)
    status = random.choices(statuses, weights=[40, 25, 20, 10, 5])[0]
    orders_rows.append([oid, messy_date(odate), cid, pid, qty, unit_price, discount, status])

# Add 30 duplicate rows
for _ in range(30):
    orders_rows.append(random.choice(orders_rows))

orders_df = pd.DataFrame(
    orders_rows,
    columns=["order_id", "order_date", "customer_id", "product_id", "quantity", "unit_price", "discount", "order_status"],
)
orders_df.to_csv("raw_data/orders.csv", index=False)

# 3. Refunds CSV
reasons = ["Damaged", "Wrong Item", "Changed Mind", "", None]
refunds_rows = []
for j, oid in enumerate(random.sample(order_ids, 65), start=1):
    rdate = start_date + timedelta(days=random.randint(5, 175))
    amt = round(random.uniform(10.0, 90.0), 2)
    amt_str = f"${amt:.2f}" if random.random() < 0.5 else f"{amt:.2f}"
    refunds_rows.append([f"REF-{200 + j}", oid, messy_date(rdate), amt_str, random.choice(reasons)])

refunds_df = pd.DataFrame(
    refunds_rows,
    columns=["refund_id", "order_id", "refund_date", "refund_amount", "refund_reason"],
)
refunds_df.to_csv("raw_data/refunds.csv", index=False)

# 4. Ads Spend CSV
channels = ["Facebook", "Google", "TikTok"]
ads_rows = []
for day_offset in range(180):
    dt = start_date + timedelta(days=day_offset)
    for ch in channels:
        if random.random() < 0.85:
            spend = None if random.random() < 0.05 else round(random.uniform(15, 85), 2)
            clicks = random.randint(40, 350)
            impr = clicks * random.randint(15, 35)
            ads_rows.append([messy_date(dt), ch, spend, clicks, impr])

ads_df = pd.DataFrame(ads_rows, columns=["date", "channel", "spend_amount", "clicks", "impressions"])
ads_df.to_csv("raw_data/ads_spend.csv", index=False)

print("Done! 4 messy CSV files created inside raw_data/.")
