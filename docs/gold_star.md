FACT_SALES
One row per fish type per order
- order_id
- line_total
- fish_id
- quantity
- unit_price
- discount
- is_refund

Measures:
- unit_price
- quantity
- discount
- line_total

FACT_REVIEWS
One row per customer review
- review_id
- posted_at
- customer_name
- customer_ref
- fish_name
- rating
- title
- text
- likes
- has_photo

Measures:
- likes
- rating

DIM_DATE:
- datetime
- day_of_week
- month
- year

DIM_STORE:
- store_id
- store_name
- area
- postcode_district
- opened_on

DIM_FISH:
- fish_name
- fish_id
- unit
- category
- msc_certified

DIM_PRICE_HISTORY:
- fish_id
- valid_from
- valid_to
- price_gbp

DIM_CUSTOMER:
- customer_id
- customer_name
- email
- phone

DIM_REVIEW_PHOTOS:
- review_id
- photo_file_path
- tags

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_SALES : "ordered on"
    DIM_CUSTOMER ||--o{ FACT_SALES : "placed by"
    DIM_FISH ||--o{ FACT_SALES : "sold in"
    DIM_STORE ||--o{ FACT_SALES : "fulfilled by"

    DIM_DATE ||--o{ FACT_REVIEWS : "posted on"
    DIM_CUSTOMER ||--o{ FACT_REVIEWS : "written by"
    DIM_FISH ||--o{ FACT_REVIEWS : "reviewed for"
    FACT_REVIEWS ||--o{ BRIDGE_REVIEW_TAG : "has"
    DIM_TAG ||--o{ BRIDGE_REVIEW_TAG : "tags"

    FACT_SALES {
        string order_id pk
        int line_number pk
        int date_key fk
        string customer_id fk
        string fish_id fk
        string store_id fk
        string sales_channel
        string payment_method
        string postcode
        int quantity "Negative = refund"
        decimal unit_price
        decimal discount_rate "0.00 to 1.00"
        decimal line_total
        boolean is_refund
    }

    FACT_REVIEWS {
        string review_id pk 
        int date_key fk
        string customer_id fk
        string fish_id fk
        string customer_ref
        int rating
        int likes
        boolean has_photos
        int photo_count
        string title
        string text
    }

    BRIDGE_REVIEW_TAG {
        string review_id pk, fk
        int tag_key pk, fk
    }

    DIM_TAG {
        int tag_key pk 
        string tag_name uk
    }

    DIM_DATE {
        int date_key pk "YYYYMMDD"
        date full_date
        string day_of_week
        int month
        string month_name
        int quarter
        int year
        boolean is_weekend
    }

    DIM_CUSTOMER {
        string customer_id pk 
        string customer_name
        string email uk
        string phone
    }

    DIM_FISH {
        string fish_id pk
        string fish_name uk
        string category
        string unit
        boolean msc_certified
    }

    DIM_STORE {
        string store_id pk
        string store_name uk
        string area
        string postcode_district
        date opened_on
    }

```