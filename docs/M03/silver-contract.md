# Silver Data Contract: `silver_sales`

## Overview
- **Layer:** Silver (cleaned, standardised, deduplicated, validated)
- **Source:** Bronze raw sales table
- **Grain:** One row per order line item (`(order_id, line_number)` is unique)
- **Purpose:** Formal specification enforced and tested in Module 6 before loading into the Gold Star Schema (`FACT_SALES` and conformed dimensions).

---

## Schema & Validation Rules

| Column Name | Data Type | Nullable? | Allowed Values / Format | Cleaning & Validation Rule |
| :--- | :--- | :---: | :--- | :--- |
| `order_id` | `VARCHAR` | **No** | Format `FM-xxxxxx` (non-empty) | `TRIM(order_id)`; reject/quarantine if null or blank. Part of composite PK with `line_number`. |
| `line_number` | `INTEGER` | **No** | `>= 1` | Sequential integer per `order_id`. Part of composite PK with `order_id`. |
| `order_date` | `TIMESTAMP` *(or `DATE`)* | **No** | Valid date; not in the future (`<= CURRENT_DATE`) | Parse raw date strings into ISO format (`YYYY-MM-DD HH:MM:SS`). Flag invalid or future dates. |
| `customer_id` | `VARCHAR` | **No** | Format `CUST-xxxx` | Generated via tiered deduplication rule: Tier 1 `norm_email` → Tier 2 `norm_phone` → Tier 3 `norm_name + norm_postcode` → Tier 4 fallback (`U:<order_id>`). |
| `customer_match_tier` | `VARCHAR` | **No** | `'Tier 1: email'`, `'Tier 2: phone'`, `'Tier 3: name+postcode'`, `'Tier 4: unresolved'` | Tracks how `customer_id` was assigned for data quality auditing. |
| `customer_name` | `VARCHAR` | Yes | Non-empty trimmed string | `TRIM` and collapse multiple spaces (`REGEXP_REPLACE(..., '\s+', ' ')`). Convert `'n/a'`, `'none'`, `'-'`, `''` to `NULL`. |
| `norm_email` | `VARCHAR` | Yes | Valid `example.com` addresses only pattern (`%@%.%`) or `NULL` | `LOWER(TRIM(email))`; empty/placeholder strings become `NULL`. |
| `norm_phone` | `VARCHAR` | Yes | Digits only; UK mobile format, `07700 900xxx`, leading `44` normalised to `0` | Strip non-digits; replace leading `^44` with `0`; empty strings become `NULL`. |
| `delivery_address` | `VARCHAR` | Yes | Trimmed string | `TRIM` and collapse whitespace; empty strings become `NULL`. |
| `norm_postcode` | `VARCHAR` | Yes | Uppercase, no spaces (UK postcode format) | `UPPER(REPLACE(TRIM(postcode), ' ', ''))`; empty strings become `NULL`. |
| `store_id` | `VARCHAR` | **No** | Must exist in `STORE.store_id` | Foreign key check against `STORE` master table. |
| `fish_id` | `VARCHAR` | **No** | Must exist in `FISH.fish_id` | Foreign key check against `FISH` master table. |
| `quantity` | `INTEGER` | **No** | `!= 0` (negative = refund) | Cast to integer; `0` is invalid and should be flagged/quarantined. |
| `unit_price` | `DECIMAL(10,2)` | **No** | `> 0.00` | Currency symbols stripped and cast to decimal. Cannot be zero or negative. |
| `discount_rate` | `DECIMAL(5,4)` | **No** | `0.0000` to `1.0000` | Standardise percentage/decimal inputs to `0.00–1.00`; default `NULL` to `0.00`. |
| `line_total` | `DECIMAL(12,2)` | **No** | Matches `ROUND(quantity * unit_price * (1 - discount_rate), 2)` | Recompute or assert equality (tolerance `±0.01` for rounding). Negative when `is_refund = TRUE`. |
| `is_refund` | `BOOLEAN` | **No** | `TRUE` / `FALSE` | Derived rule: `TRUE` when `quantity < 0`, else `FALSE`. |
| `payment_method` | `VARCHAR` | Yes | Controlled list: `Card`, `Cash` or `Invoice` | `TRIM` and standardise casing; map synonyms if present. |
| `sales_channel` | `VARCHAR` | No | Controlled list: `Walk-in`, `Online`, `Phone` | `TRIM` and standardise casing. |
| `notes` | `VARCHAR` | Yes | Free text | `TRIM`; empty strings become `NULL`. |

---

## Core Table-Level Tests (Module 6)

1. **Uniqueness:** `COUNT(*) = COUNT(DISTINCT (order_id, line_number))` (zero duplicate order lines).
2. **Referential Integrity:** Every `fish_id` exists in `silver_fish`, and every `store_id` exists in `silver_store`.
3. **Financial Consistency:** `ABS(line_total - (quantity * unit_price * (1 - discount_rate))) <= 0.01` for every row.
4. **Refund Consistency:** Every row with `quantity < 0` has `is_refund = TRUE` and `line_total < 0`.