```mermaid
erDiagram
    CUSTOMERS ||--o{ REVIEWS : writes
    REVIEWS ||--o{ REVIEW_PHOTOS : contains
    REVIEW_PHOTOS ||--o{ PHOTO_TAGS : "tagged with"
    TAGS ||--o{ PHOTO_TAGS : "used in"
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_LINES : contains
    FISH ||--o{ ORDER_LINES : "sold on"
    FISH ||--|{ PRICE_HISTORY : "priced by"
    STORE ||--o{ ORDERS : fulfills
    FISH ||--o{ REVIEWS : "reviewed in"


    CUSTOMERS {
        string customer_id pk
        string customer_name
        string email uk
        string phone
    }

    ORDERS {
        string customer_id fk
        string order_id pk
        datetime order_date
        string delivery_address
        string postcode
        string store_id fk
        string notes
        string payment_method
        string sales_channel
    }

    ORDER_LINES {
        string order_id pk, fk
        int line_number pk
        decimal line_total
        string fish_id fk
        int quantity
        decimal unit_price
        decimal discount
    }

    FISH {
        string fish_name uk
        string fish_id pk
        string category
        string unit
        boolean msc_certified
    }

    PRICE_HISTORY {
        string fish_id pk, fk
        datetime valid_from pk
        datetime valid_to
        decimal price_gbp
    }

    STORE {
        string store_id pk
        string store_name uk
        string area
        string postcode_district
        date opened_on
    }

    REVIEWS {
        string review_id pk
        datetime posted_at
        string customer_id fk
        string customer_ref 
        string fish_id fk "Resolved from fish_name during ETL"
        int rating
        string title
        string text
        int likes
    }

    REVIEW_PHOTOS {
        string review_id fk
        string photo_file_path uk
        int photo_id pk
        int width
        int height
    }

    PHOTO_TAGS {
        int photo_id pk, fk
        string tag_id pk, fk
    }

    TAGS {
        string tag_id pk
        string tag_name uk
    }

```