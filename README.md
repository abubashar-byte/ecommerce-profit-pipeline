\# Automated E-Commerce Sales \& Profit Pipeline



An end-to-end \*\*Python + SQLite + Excel\*\* automation pipeline that turns messy e-commerce CSV exports (Orders, Refunds, Products, Ads Spend) into a clean database and a formatted \*\*Executive Profit Dashboard\*\* in one click.



\## The Problem

Small e-commerce store owners (Shopify, Amazon, WooCommerce) typically spend \*\*4–5 hours every week\*\* manually cleaning spreadsheets, removing duplicates, fixing date formats, and merging files just to calculate true net profit.



\## The Solution

Drop raw CSV files into `raw\_data/` and run two scripts:

1\. \*\*`scripts/clean\_and\_load.py`\*\*: Cleans messy strings, fixes mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `Mon DD, YYYY`), removes currency symbols (`$`, `,`), deduplicates orders, fills missing values, calculates row-level revenue/COGS/profit, and loads everything into \*\*`database/ecommerce.db`\*\*.

2\. \*\*`scripts/build\_report.py`\*\*: Runs SQL analytics queries and auto-generates \*\*`output/Weekly\_Profit\_Report.xlsx`\*\* with:

&#x20;  - \*\*Tab 1 — Executive Dashboard\*\*: KPI cards (Gross Revenue, Refunds, Ads Spend, Net Profit, Profit Margin %, ROAS), Monthly Performance summary, and 2 charts.

&#x20;  - \*\*Tab 2 — Product \& Stock Alerts\*\*: Product-wise profitability, refund rate %, and colour-coded stock alerts (`RESTOCK NOW` / `OK`).

&#x20;  - \*\*Tab 3 — Cleaned Master Data\*\*: Filterable master table ready for ad-hoc analysis.



\## How to Run

\- `pip install -r requirements.txt`

\- `python scripts/generate\_mock\_data.py`

\- `python scripts/clean\_and\_load.py`

\- `python scripts/build\_report.py`



\## Sample Run Results

\- \*\*Raw orders read:\*\* 630 (30 duplicates automatically removed)

\- \*\*Completed orders processed:\*\* 505

\- \*\*Gross Revenue:\*\* $47,340.28

\- \*\*Total Refunds:\*\* $2,297.86

\- \*\*Total Ads Spend:\*\* $21,479.20

\- \*\*Net Profit:\*\* $6,532.22 (13.8% margin, 2.20x ROAS)



\## Tech Stack

\- \*\*Python\*\*: `pandas`, `sqlite3`, `openpyxl`

\- \*\*Database\*\*: SQLite

\- \*\*Reporting\*\*: Automated Excel Dashboard (`.xlsx`)

