#!/usr/bin/env python3
"""Build the Excel analyst workbook for the CareWell Pharmacy project:
raw data, clean data, category summary, KPI sheet and a dashboard sheet
with native Excel charts. All data is fictional."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, BarChart, PieChart, Reference
from openpyxl.utils.dataframe import dataframe_to_rows

root = Path(__file__).resolve().parents[1]
raw = pd.read_csv(root / "data" / "pharmacy_sales_raw.csv")
clean = pd.read_csv(root / "data" / "pharmacy_sales_clean.csv", parse_dates=["sale_date"])
sales = clean[clean["quantity"] > 0].copy()
sales["month"] = sales["sale_date"].dt.to_period("M").astype(str)

wb = Workbook()

HEADER_FILL = PatternFill("solid", fgColor="1F4E5F")
HEADER_FONT = Font(color="FFFFFF", bold=True)
KPI_FONT = Font(bold=True, size=14, color="1F4E5F")
TITLE_FONT = Font(bold=True, size=16, color="1F4E5F")
thin = Side(style="thin", color="DDDDDD")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

def write_df(ws, df, max_col_width=24):
    for r in dataframe_to_rows(df.astype(object).where(df.notna(), None), index=False, header=True):
        ws.append(r)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
    for i, col in enumerate(df.columns, start=1):
        width = min(max(len(str(col)) + 2, 12), max_col_width)
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = width

# ---- README sheet ----
ws = wb.active
ws.title = "READ ME"
ws["A1"] = "CareWell Pharmacy - Sales Analysis Workbook (fictional data)"
ws["A1"].font = TITLE_FONT
notes = [
    "",
    "All figures in this workbook are simulated. This is a guided case study.",
    "",
    "Sheets:",
    "  Raw Data       - the sales export exactly as received (with its data-quality issues)",
    "  Clean Data     - the dataset after cleaning (see REPORT or analysis.py for the steps)",
    "  Summary          - monthly revenue by category, built from Clean Data",
    "  KPIs           - headline numbers a manager asks for first",
    "  Dashboard      - one-page summary with charts, built from Summary + KPIs",
    "",
    "Business problem: the owner of CareWell Pharmacy does not know which categories",
    "drive revenue, when demand peaks, or how much loyalty members are worth.",
    "This workbook answers those questions so she can plan stock, staffing and promotions.",
]
for i, line in enumerate(notes, start=2):
    ws[f"A{i}"] = line
ws.column_dimensions["A"].width = 95

# ---- Raw Data ----
ws = wb.create_sheet("Raw Data")
write_df(ws, raw)

# ---- Clean Data ----
ws = wb.create_sheet("Clean Data")
write_df(ws, clean.drop(columns=[]))

# ---- Summary: monthly revenue by category ----
pivot = sales.pivot_table(index="month", columns="category",
                          values="line_total", aggfunc="sum").round(2).fillna(0)
pivot = pivot.reset_index()
ws = wb.create_sheet("Summary")
write_df(ws, pivot)

# ---- KPIs ----
total_rev = sales["line_total"].sum()
baskets = sales["sale_id"].nunique()
returns = clean[clean["quantity"] < 0]
member_rev = sales.loc[sales["customer_id"] != "WALK-IN", "line_total"].sum()
kpis = pd.DataFrame({
    "KPI": ["Sales before returns (USD)", "Transactions", "Items sold",
            "Average purchase value (USD)", "Return lines",
            "Loyalty member revenue share (%)"],
    "Value": [round(total_rev, 2), baskets, int(sales["quantity"].sum()),
              round(total_rev / baskets, 2), len(returns),
              round(member_rev / total_rev * 100, 1)],
})
ws = wb.create_sheet("KPIs")
write_df(ws, kpis)
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=2, max_col=2):
    for c in row:
        c.font = KPI_FONT

# ---- Dashboard ----
ws = wb.create_sheet("Dashboard")
ws["A1"] = "CareWell Pharmacy | Sales Dashboard | Synthetic data"
ws["A1"].font = TITLE_FONT
ws["A3"] = "Pre-return sales"; ws["B3"] = round(total_rev, 2); ws["B3"].font = KPI_FONT; ws["B3"].number_format = "$#,##0.00"
ws["A4"] = "Transactions";  ws["B4"] = baskets;           ws["B4"].font = KPI_FONT
ws["A5"] = "Avg sale value";    ws["B5"] = round(total_rev / baskets, 2); ws["B5"].font = KPI_FONT
ws["A6"] = "Member share %"; ws["B6"] = round(member_rev / total_rev * 100, 1); ws["B6"].font = KPI_FONT
for r in range(3, 7):
    ws[f"A{r}"].border = BORDER; ws[f"B{r}"].border = BORDER
ws.column_dimensions["A"].width = 25
ws.column_dimensions["B"].width = 18
ws["D3"] = "Net sales after refunds (USD)"
ws["G3"] = round(clean["line_total"].sum(), 2)
ws["G3"].number_format = "$#,##0.00"
ws["G3"].font = KPI_FONT
ws.column_dimensions["G"].width = 18
ws.sheet_view.showGridLines = False
ws.print_area = "A1:U46"
ws.page_setup.orientation = "landscape"
ws.page_setup.paperSize = ws.PAPERSIZE_A3
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 1

piv_ws = wb["Summary"]
n_months = len(pivot)
n_cats = len(pivot.columns) - 1

# Line chart: total monthly revenue (sum across categories in a helper column)
piv_ws.cell(row=1, column=n_cats + 2, value="Total").font = HEADER_FONT
for i in range(2, n_months + 2):
    piv_ws.cell(row=i, column=n_cats + 2,
                value=f"=SUM(B{i}:{piv_ws.cell(row=1, column=n_cats+1).column_letter}{i})")
lc = LineChart()
lc.title = "Monthly revenue (USD)"
lc.height = 8; lc.width = 18
data = Reference(piv_ws, min_col=n_cats + 2, min_row=1, max_row=n_months + 1)
cats_ref = Reference(piv_ws, min_col=1, min_row=2, max_row=n_months + 1)
lc.add_data(data, titles_from_data=True)
lc.legend = None
lc.series[0].smooth = False
lc.set_categories(cats_ref)
ws.add_chart(lc, "A8")

# Bar chart: revenue by category (totals)
bar = BarChart()
bar.type = "bar"
bar.title = "Revenue by category (USD)"
bar.height = 9; bar.width = 18
# helper block on Summary sheet: category totals
start_col = n_cats + 4
piv_ws.cell(row=1, column=start_col, value="Category").font = HEADER_FONT
piv_ws.cell(row=1, column=start_col + 1, value="Revenue").font = HEADER_FONT
for j, cat in enumerate(pivot.columns[1:], start=2):
    piv_ws.cell(row=j, column=start_col, value=cat)
    col_letter = piv_ws.cell(row=1, column=j - 1 + 1).column_letter
    piv_ws.cell(row=j, column=start_col + 1,
                value=f"=SUM({col_letter}2:{col_letter}{n_months + 1})")
bdata = Reference(piv_ws, min_col=start_col + 1, min_row=1, max_row=1 + n_cats)
bcats = Reference(piv_ws, min_col=start_col, min_row=2, max_row=1 + n_cats)
bar.add_data(bdata, titles_from_data=True)
bar.set_categories(bcats)
bar.legend = None
ws.add_chart(bar, "J8")

# Pie: payment mix
pay = (sales.groupby("payment_method")["line_total"].sum() / total_rev * 100).round(1)
p_col = start_col + 3
piv_ws.cell(row=1, column=p_col, value="Payment").font = HEADER_FONT
piv_ws.cell(row=1, column=p_col + 1, value="Share %").font = HEADER_FONT
for i, (k, v) in enumerate(pay.items(), start=2):
    piv_ws.cell(row=i, column=p_col, value=k)
    piv_ws.cell(row=i, column=p_col + 1, value=float(v))
pie = BarChart()
pie.type = "bar"
pie.legend = None
pie.title = "Payment mix (share of revenue)"
pie.height = 8; pie.width = 10
pdata = Reference(piv_ws, min_col=p_col + 1, min_row=1, max_row=1 + len(pay))
pcats = Reference(piv_ws, min_col=p_col, min_row=2, max_row=1 + len(pay))
pie.add_data(pdata, titles_from_data=True)
pie.x_axis.title = "Percent of pre-return sales"
pie.x_axis.scaling.min = 0
pie.x_axis.scaling.max = 50
pie.set_categories(pcats)
ws.add_chart(pie, "A28")

wb.active = wb.sheetnames.index("Dashboard")
wb.save(root / "excel" / "pharmacy_analysis.xlsx")
print("saved pharmacy_analysis.xlsx")
print("sheets:", wb.sheetnames)
