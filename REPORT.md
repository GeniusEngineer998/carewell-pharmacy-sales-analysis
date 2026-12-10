# CareWell Pharmacy - Sales Analysis Report

**Prepared for:** the owner of CareWell Pharmacy
**Period covered:** 1 January - 31 December 2026
**Prepared with:** Excel, SQL (SQLite), Python (pandas, matplotlib)

> **All data is fictional.** Every figure in this report was created for
> this case study. It is not real client data.

---

## 1. Executive summary

The fictional pharmacy recorded **$144,255.32 in sales after discounts and before returns** across **10,168 purchases**. After **$1,951.19** in refunds, net sales were **$142,304.13**. Revenue before returns peaked in July, and three categories accounted for 53.3% of that revenue.

The most useful decisions to test are whether the two diabetes products need closer availability tracking, whether Cold & Flu stock should be reviewed before October, and whether weekend staffing matches actual queue demand. The data does not establish a return on any of these decisions.

---

## 2. The business problem

The owner makes stock, staffing and promotion decisions from habit, because
the till export is too raw to read. She asked four questions:

1. **Which categories and products drive revenue?**
2. **When does demand peak during the year?**
3. **How much are loyalty members worth?**
4. **When is the store busiest, and how do customers pay?**

Each question below is answered with the data, the query or code that
produced it, and what it means for the business.

---

## 3. The data and its quality

One year of till exports: **10,349 rows**, one product per row, 15 columns
(the full data dictionary is in `data/data_dictionary.md`). The raw file had
six quality problems, typical of real exports:

| # | Issue | Rows affected | How it was fixed |
| --- | --- | --- | --- |
| 1 | Exact duplicate rows (a system re-export) | 15 | Dropped |
| 2 | Missing `unit_price` and `line_total` | 20 | Price filled with that product's median; total recomputed |
| 3 | Inconsistent category capitalisation (`Pain Relief` / `pain relief` / `PAIN RELIEF`) | 42 | Standardised to title case |
| 4 | Mixed date formats (ISO and US) in one column | 25 | Parsed both formats |
| 5 | Trailing whitespace in product names | 18 | Trimmed |
| 6 | Impossible quantity `999` (keying errors) | 6 | Dropped |

Cleaning left **10,328 rows**. The cleaned data contains 10,168 positive purchases and 160 return lines. Returns remain in the dataset. Product, category and payment shares use sales after discounts and before returns. Average purchase value is pre-return sales divided by distinct purchase IDs. This simulation has one product line per event, so it cannot measure multi-product baskets.

Every fix is reproducible: the SQL quality checks are in `sql/analysis.sql`
(section 0) and the cleaning code is in `python/analysis.py` (section 2).

---

## 4. Findings

### 4.1 Headline numbers

| KPI | Value |
| --- | --- |
| Sales before returns | $144,255.32 |
| Net sales after returns | $142,304.13 |
| Transactions | 10,168 |
| Items sold | 12,859 |
| Average purchase value | $14.19 |
| Return lines | 160 ($1,951) |

### 4.2 Revenue trend: July peaks

Monthly revenue moves between **$10,153 (February)** and **$14,088 (July)**.
Month totals combine transaction count and sale value; they do not identify what caused the peak. February also has fewer trading days than July, so compare daily averages before treating the gap as a demand change.

| Month | Revenue | Month | Revenue |
| --- | --- | --- | --- |
| Jan | $11,501 | Jul | $14,088 |
| Feb | $10,153 | Aug | $13,046 |
| Mar | $12,020 | Sep | $11,991 |
| Apr | $11,468 | Oct | $11,644 |
| May | $12,907 | Nov | $12,313 |
| Jun | $11,763 | Dec | $11,361 |

### 4.3 Revenue by category

| Category | Revenue | Share |
| --- | --- | --- |
| Vitamins & Supplements | $29,032 | 20.1% |
| Baby Care | $24,930 | 17.3% |
| Diabetes Care | $22,943 | 15.9% |
| Cold & Flu | $15,083 | 10.5% |
| Skincare | $13,197 | 9.1% |
| Digestive Health | $9,915 | 6.9% |
| First Aid | $9,485 | 6.6% |
| Personal Care | $7,276 | 5.0% |
| Allergy | $6,666 | 4.6% |
| Pain Relief | $5,727 | 4.0% |

Three categories account for **53.3%** of pre-return sales. Within Diabetes Care, the glucose meter and test strips account for the category's entire **15.9%** share. This is a useful concentration check. It is not an estimate of revenue that would be lost in a stock-out; there are no stock-out or substitution records.

### 4.4 Top products

| # | Product | Revenue |
| --- | --- | --- |
| 1 | Blood Glucose Meter | $13,704 |
| 2 | Baby Diapers M 44 pack | $13,487 |
| 3 | Glucose Test Strips 50 | $9,239 |
| 4 | Baby Formula 400g | $8,176 |
| 5 | Vitamin C 1000mg 60 tabs | $7,004 |
| 6 | Omega-3 1000mg 90 caps | $6,838 |
| 7 | Probiotic 30 caps | $6,255 |
| 8 | Digital Thermometer | $5,930 |
| 9 | Multivitamin Adults 60 | $5,831 |
| 10 | Cold Relief Syrup 120ml | $5,583 |

A ranking by revenue is not a ranking by units or margin. Compare these measures before changing assortment or reorder quantities.

### 4.5 Seasonality: Cold & Flu sales share rises into December

Cold & Flu accounted for **4.9% of pre-return sales dollars in July** and **16.2% in December**. Absolute category sales rose from **$687.57 to $1,839.71** in the same comparison. Tracking both measures makes it clear the share increase is not solely a change in the denominator. Seasonality was built into the synthetic data; it is not a market forecast.

### 4.6 Loyalty members: 55.7% of revenue from 420 people

Loyalty IDs account for **55.7%** of pre-return sales. All 420 members appear more than once, consistent with the way synthetic transactions were assigned to a small fixed pool of IDs. Walk-ins have no stable ID, so these data do not support a retention comparison or a claim that the loyalty program increases revenue.

### 4.7 When the store is busiest, and how people pay

Saturday (1,729 transactions) and Sunday (1,727) are clearly the busiest
days - together **34%** of all transactions. Weekdays run close together at
about 1,310-1,363 each. Saturday and Sunday average roughly 33 purchases per day; normalize by the number of dates before comparing staffing needs. Card is the largest share of pre-return sales dollars (44.0%), followed by cash (40.7%) and mobile (15.2%). Shares may not add to 100% due to rounding.

---

## 5. Recommendations

1. **Review Cold & Flu stock before October.** Check daily units, inventory on hand, expiry and supplier lead times before setting buy quantities.
2. **Track glucose meter and strip availability.** Check the fill rate and stock-out days for both products before setting safety stock.
3. **Test weekend staffing.** Compare purchases per hour, actual wait times and labour costs before making a schedule change.
4. **Measure loyalty before investing more.** If the store tests a sign-up offer, compare enrolment, repeat purchasing and margin against a control group rather than treating member revenue share as proof of impact.

---

## 6. Limitations

- All data is fictional, generated to be realistic for a single community
  pharmacy; it demonstrates method, not a real market.
- One store, one year: no year-over-year comparison is possible.
- The till export has no cost data, so this report analyses revenue, not
  profit or margin.
- Walk-in customers are anonymous, so their repeat behaviour cannot be
  measured.

---

*Method appendix: the Excel workbook (`excel/pharmacy_analysis.xlsx`) holds
the raw and clean data, the monthly-by-category summary, the KPI sheet and the dashboard.
The SQL queries are in `sql/analysis.sql`; the reproducible cleaning and
analysis is in `python/analysis.py`, which also produces the charts.*
