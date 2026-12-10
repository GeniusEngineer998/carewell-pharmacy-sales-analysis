# Data Dictionary - pharmacy_sales

One row = one simulated register event for one product, either a sale or a return. All data is fictional.

| Column | Type | Description |
| --- | --- | --- |
| `sale_id` | text | Register event identifier, e.g. `S00042`. This simulation uses one product line per event; it cannot measure multi-product baskets. |
| `sale_date` | date | Day of the sale. Raw export mixes ISO (`2026-03-14`) and US (`03/14/2026`) formats. |
| `sale_time` | text | Time of the sale, 24h, e.g. `16:38`. Store hours 09:00-22:00. |
| `product_id` | text | Product code, `P001`-`P031`. |
| `product_name` | text | Product name as printed on the receipt. Raw export has trailing whitespace on some rows. |
| `category` | text | Product category, one of 10 values. Raw export mixes capitalisation (`Pain Relief`, `pain relief`, `PAIN RELIEF`). |
| `brand` | text | Brand of the product. |
| `unit_price` | decimal | Price per unit in USD before discount. Missing on some raw rows. |
| `quantity` | integer | Units bought. Negative values are returns. Value `999` flags a keying error. |
| `discount_pct` | decimal | Discount applied to the line, `0.00`-`0.20`. |
| `line_total` | decimal | `unit_price x quantity x (1 - discount_pct)`. Negative for returns. |
| `customer_id` | text | Loyalty member ID (`C0001`-`C0420`). Empty = walk-in customer; the clean dataset labels these `WALK-IN`. |
| `age_group` | text | Member age band: `18-29`, `30-44`, `45-59`, `60+`. Empty for walk-ins (`Unknown` in the clean dataset). |
| `payment_method` | text | `Cash`, `Card` or `Mobile`. |
| `pharmacist` | text | Staff member who ran the register. |

## Categories

Pain Relief, Cold & Flu, Vitamins & Supplements, Skincare, Baby Care,
Digestive Health, First Aid, Allergy, Diabetes Care, Personal Care.

## Known data-quality issues in the raw export

1. 15 exact duplicate rows (a system re-export).
2. 20 rows with a missing `unit_price` and `line_total`.
3. 42 rows with inconsistent category capitalisation.
4. 25 rows with US-format dates instead of ISO.
5. 18 rows with trailing whitespace in `product_name`.
6. 6 rows with impossible `quantity = 999` (keying errors).

Cleaning steps for each issue are documented in the README and implemented
in `analysis.py`.
