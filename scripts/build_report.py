import os
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

os.makedirs("output", exist_ok=True)
db_path = "database/ecommerce.db"
output_path = "output/Weekly_Profit_Report.xlsx"

# Load data from SQLite
with sqlite3.connect(db_path) as conn:
    monthly_df = pd.read_sql_query("""
        WITH monthly_sales AS (
            SELECT 
                strftime('%Y-%m', order_date) AS month,
                ROUND(SUM(gross_revenue), 2) AS gross_revenue,
                ROUND(SUM(refund_amount), 2) AS total_refunds,
                ROUND(SUM(total_cogs), 2) AS total_cogs
            FROM fact_sales
            GROUP BY 1
        ),
        monthly_ads AS (
            SELECT 
                strftime('%Y-%m', date) AS month,
                ROUND(SUM(spend_amount), 2) AS total_ads_spend
            FROM ads_spend
            GROUP BY 1
        )
        SELECT 
            s.month AS Month,
            s.gross_revenue AS Gross_Revenue,
            s.total_refunds AS Refunds,
            COALESCE(a.total_ads_spend, 0) AS Ads_Spend,
            ROUND((s.gross_revenue - s.total_refunds - s.total_cogs - COALESCE(a.total_ads_spend, 0)), 2) AS Net_Profit
        FROM monthly_sales s
        LEFT JOIN monthly_ads a ON s.month = a.month
        ORDER BY s.month;
    """, conn)

    products_df = pd.read_sql_query("""
        SELECT 
            p.product_id AS Product_ID,
            p.product_name AS Product_Name,
            p.category AS Category,
            COALESCE(SUM(f.quantity), 0) AS Units_Sold,
            ROUND(COALESCE(SUM(f.gross_revenue), 0), 2) AS Revenue,
            ROUND(COALESCE(SUM(f.refund_amount), 0), 2) AS Refunds,
            ROUND(COALESCE(SUM(f.gross_profit), 0), 2) AS Product_Profit,
            ROUND((COALESCE(SUM(f.refund_amount), 0) * 100.0 / NULLIF(COALESCE(SUM(f.gross_revenue), 0), 0)), 2) AS Refund_Rate_Pct,
            p.current_stock AS Current_Stock,
            p.reorder_level AS Reorder_Level,
            CASE 
                WHEN p.current_stock <= p.reorder_level THEN 'RESTOCK NOW'
                ELSE 'OK'
            END AS Stock_Status
        FROM products p
        LEFT JOIN fact_sales f ON p.product_id = f.product_id
        GROUP BY p.product_id
        ORDER BY Product_Profit DESC;
    """, conn)

    fact_df = pd.read_sql_query("SELECT * FROM fact_sales ORDER BY order_date DESC;", conn)

# Summary KPIs
total_rev = monthly_df["Gross_Revenue"].sum()
total_ref = monthly_df["Refunds"].sum()
total_ads = monthly_df["Ads_Spend"].sum()
total_profit = monthly_df["Net_Profit"].sum()
margin_pct = (total_profit / total_rev * 100) if total_rev else 0
roas = (total_rev / total_ads) if total_ads else 0

# Create Workbook
wb = Workbook()

# Styles
header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=11)
kpi_title_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
kpi_val_font = Font(color="1F4E78", bold=True, size=14)
red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
red_font = Font(color="9C0006", bold=True)
green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
green_font = Font(color="006100", bold=True)
thin_border = Border(
    left=Side(style="thin", color="BFBFBF"),
    right=Side(style="thin", color="BFBFBF"),
    top=Side(style="thin", color="BFBFBF"),
    bottom=Side(style="thin", color="BFBFBF"),
)

# ========================
# TAB 1: Executive Dashboard
# ========================
ws1 = wb.active
ws1.title = "Executive Dashboard"
ws1.views.sheetView[0].showGridLines = False

ws1.merge_cells("A1:F1")
ws1["A1"] = "E-COMMERCE SALES & PROFIT DASHBOARD"
ws1["A1"].font = Font(size=16, bold=True, color="FFFFFF")
ws1["A1"].fill = header_fill
ws1["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws1.row_dimensions[1].height = 32

kpis = [
    ("Gross Revenue", total_rev, "$#,##0.00"),
    ("Total Refunds", total_ref, "$#,##0.00"),
    ("Ads Spend", total_ads, "$#,##0.00"),
    ("Net Profit", total_profit, "$#,##0.00"),
    ("Profit Margin", margin_pct / 100, "0.0%"),
    ("ROAS", roas, "0.00\"x\""),
]

for idx, (label, val, num_fmt) in enumerate(kpis, start=1):
    col = get_column_letter(idx)
    c_lbl = ws1[f"{col}3"]
    c_val = ws1[f"{col}4"]
    c_lbl.value = label
    c_lbl.font = Font(bold=True, size=10, color="1F4E78")
    c_lbl.fill = kpi_title_fill
    c_lbl.alignment = Alignment(horizontal="center")
    c_lbl.border = thin_border

    c_val.value = val
    c_val.number_format = num_fmt
    c_val.font = kpi_val_font
    c_val.alignment = Alignment(horizontal="center")
    c_val.border = thin_border
    ws1.column_dimensions[col].width = 18

ws1.row_dimensions[4].height = 28

# Monthly table starting at Row 6
ws1["A6"] = "Monthly Performance Summary"
ws1["A6"].font = Font(size=12, bold=True, color="1F4E78")

for c_idx, col_name in enumerate(monthly_df.columns, start=1):
    cell = ws1.cell(row=7, column=c_idx, value=col_name.replace("_", " "))
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center")

for r_idx, row in enumerate(monthly_df.itertuples(index=False), start=8):
    for c_idx, val in enumerate(row, start=1):
        cell = ws1.cell(row=r_idx, column=c_idx, value=val)
        cell.border = thin_border
        if c_idx > 1:
            cell.number_format = "$#,##0.00"
        else:
            cell.alignment = Alignment(horizontal="center")

# Chart 1: Monthly Revenue vs Net Profit
last_m_row = 7 + len(monthly_df)
bar_chart = BarChart()
bar_chart.title = "Monthly Revenue vs Net Profit"
bar_chart.y_axis.title = "USD ($)"
data_ref = Reference(ws1, min_col=2, max_col=5, min_row=7, max_row=last_m_row)
cats_ref = Reference(ws1, min_col=1, min_row=8, max_row=last_m_row)
bar_chart.add_data(data_ref, titles_from_data=True)
bar_chart.set_categories(cats_ref)
bar_chart.width = 20
bar_chart.height = 11
bar_chart.legend.position = "b"
bar_chart.x_axis.delete = False
bar_chart.y_axis.delete = False
ws1.add_chart(bar_chart, "A16")

# ========================
# TAB 2: Product & Stock Alerts
# ========================
ws2 = wb.create_sheet("Product & Stock Alerts")
ws2.freeze_panes = "A2"

for c_idx, col_name in enumerate(products_df.columns, start=1):
    cell = ws2.cell(row=1, column=c_idx, value=col_name.replace("_", " "))
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center")

for r_idx, row in enumerate(products_df.itertuples(index=False), start=2):
    for c_idx, val in enumerate(row, start=1):
        cell = ws2.cell(row=r_idx, column=c_idx, value=val)
        cell.border = thin_border
        if c_idx in (5, 6, 7):
            cell.number_format = "$#,##0.00"
        elif c_idx == 8:
            cell.number_format = '0.00"%"'
            if val is not None and val > 10:
                cell.fill = red_fill
                cell.font = red_font
        elif c_idx == 11:
            cell.alignment = Alignment(horizontal="center")
            if val == "RESTOCK NOW":
                cell.fill = red_fill
                cell.font = red_font
            else:
                cell.fill = green_fill
                cell.font = green_font

for col_idx in range(1, len(products_df.columns) + 1):
    ws2.column_dimensions[get_column_letter(col_idx)].width = 16
ws2.auto_filter.ref = f"A1:{get_column_letter(len(products_df.columns))}{len(products_df)+1}"

# Chart 2: Top Products by Profit (placed on Dashboard Tab 1)
prod_chart = BarChart()
prod_chart.title = "Product Profit Overview"
prod_chart.y_axis.title = "Profit ($)"
p_data = Reference(ws2, min_col=7, max_col=7, min_row=1, max_row=len(products_df) + 1)
p_cats = Reference(ws2, min_col=2, min_row=2, max_row=len(products_df) + 1)
prod_chart.add_data(p_data, titles_from_data=True)
prod_chart.set_categories(p_cats)
prod_chart.width = 20
prod_chart.height = 11
prod_chart.legend.position = "b"
prod_chart.x_axis.delete = False
prod_chart.y_axis.delete = False
ws1.add_chart(prod_chart, "G16")

# ========================
# TAB 3: Cleaned Master Data
# ========================
ws3 = wb.create_sheet("Cleaned Master Data")
ws3.freeze_panes = "A2"

for c_idx, col_name in enumerate(fact_df.columns, start=1):
    cell = ws3.cell(row=1, column=c_idx, value=col_name)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center")

for r_idx, row in enumerate(fact_df.itertuples(index=False), start=2):
    for c_idx, val in enumerate(row, start=1):
        cell = ws3.cell(row=r_idx, column=c_idx, value=val)

for col_idx in range(1, len(fact_df.columns) + 1):
    ws3.column_dimensions[get_column_letter(col_idx)].width = 15
ws3.auto_filter.ref = f"A1:{get_column_letter(len(fact_df.columns))}{len(fact_df)+1}"

wb.save(output_path)
print(f"Done! Dashboard saved to: {output_path}")
