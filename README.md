# CareWell Pharmacy - Sales Analysis

End-to-end analysis of one year of sales for a fictional community pharmacy,
from a messy raw export to an executive summary. Built with Excel, SQL and
Python (pandas, matplotlib). This is a guided case study for practice.

> **All data is fictional.** The store, customers, products and every figure
> were created for this case study. This is not real client data.

[Detailed report](REPORT.md) · [Data dictionary](data/data_dictionary.md) · [Excel workbook](excel/pharmacy_analysis.xlsx)

![Pharmacy sales dashboard](dashboard.png)

## The business problem

The owner of CareWell Pharmacy exports a year of till data and asks:

1. Which categories and products drive revenue?
2. When does demand peak during the year?
3. How much are loyalty members worth?
4. When is the store busiest, and how do customers pay?

The answers decide how she plans stock, staffing and promotions next year.

## Dataset

- `data/pharmacy_sales_raw.csv` - 10,349 rows, one product line per row,
  15 columns, Jan-Dec 2026. Contains six deliberate data-quality issues
  (duplicates, missing prices, inconsistent categories, mixed date formats,
  stray whitespace, impossible quantities).
- `data/pharmacy_sales_clean.csv` - 10,328 rows after cleaning.
- `data/data_dictionary.md` - every column explained, plus the known issues.

## Tools

| Tool | Used for |
| --- | --- |
| Excel | First look at the data, monthly-by-category summary, KPI sheet, dashboard |
| SQL (SQLite) | Data-quality checks and the business questions |
| Python / pandas | Reproducible cleaning and analysis |
| matplotlib | Charts |

## Project structure

```
pharmacy-sales-analysis/
|-- dashboard.png                 dashboard preview
|-- requirements.txt              tested Python dependencies
|-- README.md                     you are here
|-- REPORT.md                     detailed findings report
|-- data/
|   |-- pharmacy_sales_raw.csv    the export as received
|   |-- pharmacy_sales_clean.csv  after cleaning
|   |-- data_dictionary.md
|-- excel/
|   |-- pharmacy_analysis.xlsx    raw + clean + pivot + KPIs + dashboard
|-- sql/
|   |-- analysis.sql              quality checks + 9 business queries
|-- python/
|   |-- analysis.py               cleaning + analysis + charts
|   |-- build_excel.py            rebuilds the workbook
|   |-- dashboard.py              rebuilds dashboard.png
```

## How to run

Run from the repository root with Python 3.11+ and SQLite 3:

```sh
python -m pip install -r requirements.txt
python python/analysis.py
sqlite3 -batch -bail :memory: <<'SQL'
.mode csv
.import data/pharmacy_sales_raw.csv raw_sales
.import outputs/pharmacy_sales_clean.csv sales
.read sql/analysis.sql
SQL
```

Python writes the cleaned file and four charts to `outputs/`. The workbook is
ready to open in Excel; use `python python/build_excel.py` to regenerate it. Its monthly-by-category summary is a snapshot rather
than a refreshable Excel PivotTable. The raw and clean data sheets are filterable.

## What the cleaning fixed

| Issue | Rows | Fix |
| --- | --- | --- |
| Exact duplicate rows | 15 | Dropped |
| Missing unit price | 20 | Filled with the product's median price |
| Category capitalisation | 42 | Standardised to title case |
| Mixed date formats | 25 | Parsed both ISO and US formats |
| Trailing whitespace in names | 18 | Trimmed |
| Quantity = 999 (keying error) | 6 | Dropped |

## Key findings

- **$144,255.32 in sales before returns**, **$142,304.13 net** after $1,951.19 in refunds. July was the highest month ($14,088.16); February was the lowest ($10,153.33).
- Vitamins & Supplements was the top category (20.1%). The glucose meter and test strips together accounted for 15.9%, a reason to track their availability.
- Cold & Flu rose from 4.9% of monthly sales in July to 16.2% in December. The seasonal pattern was built into the simulation and is useful for practicing how to test stock decisions.
- Saturday and Sunday accounted for 34.0% of the 10,168 purchases. Card accounted for 44.0% of pre-return sales dollars. Loyalty members accounted for 55.7%; this does not establish a program effect.

The full reasoning and recommendations are in [REPORT.md](REPORT.md).

## What this project shows

Data cleaning with pandas, data-quality checks in SQL, aggregation and
group-by analysis in both SQL and pandas, monthly-by-category summarys and dashboards in
Excel, charting with matplotlib, and executive-level reporting.

## Disclaimer

Fictional data created for this case study. Any resemblance to a real
business is coincidental.
