WITH cleaned AS (
    SELECT
        "Order ID" as order_id,
        "Customer Name" as customer_name,
        Email as email,
        Phone as phone,
        Postcode as postcode,
        NULLIF(LOWER(TRIM(email)), '') AS norm_email,
        NULLIF(REGEXP_REPLACE(
            REGEXP_REPLACE(COALESCE(phone, ''), '[^0-9]', '', 'g'),
            '^44', '0'
        ), '') AS norm_phone,
        NULLIF(LOWER(TRIM(REGEXP_REPLACE(COALESCE(customer_name, ''), '\s+', ' ', 'g'))), '') AS norm_name,
        NULLIF(UPPER(REPLACE(COALESCE(postcode, ''), ' ', '')), '') AS norm_postcode
    FROM raw
),
keyed AS (
    SELECT
        *,
        CASE
            WHEN norm_email IS NOT NULL THEN 'E:' || norm_email
            WHEN norm_phone IS NOT NULL THEN 'P:' || norm_phone
            WHEN norm_name IS NOT NULL AND norm_postcode IS NOT NULL THEN 'NP:' || norm_name || '|' || norm_postcode
            ELSE 'U:' || order_id
        END AS match_key,
        CASE
            WHEN norm_email IS NOT NULL THEN 'Tier 1: email'
            WHEN norm_phone IS NOT NULL THEN 'Tier 2: phone'
            WHEN norm_name IS NOT NULL AND norm_postcode IS NOT NULL THEN 'Tier 3: name+postcode'
            ELSE 'Tier 4: unresolved'
        END AS match_tier
    FROM cleaned
),
with_id AS (
    SELECT
        *,
        'CUST-' || LPAD(CAST(DENSE_RANK() OVER (ORDER BY match_key) AS VARCHAR), 4, '0') AS customer_id
    FROM keyed
)
-- 1) Total unique customers & breakdown by tier
SELECT match_tier, COUNT(DISTINCT customer_id) AS customer_count, COUNT(*) AS order_rows
FROM with_id
GROUP BY match_tier
ORDER BY match_tier;

|      match_tier       | customer_count | order_rows |
|-----------------------|---------------:|-----------:|
| Tier 1: email         | 899            | 16498      |
| Tier 2: phone         | 330            | 494        |
| Tier 3: name+postcode | 5              | 5          |
| Tier 4: unresolved    | 8              | 8          |



WITH cleaned AS (
    SELECT
        "Order ID" as order_id,
        "Customer Name" as customer_name,
        Email as email,
        Phone as phone,
        Postcode as postcode,
        NULLIF(LOWER(TRIM(email)), '') AS norm_email,
        NULLIF(REGEXP_REPLACE(
            REGEXP_REPLACE(COALESCE(phone, ''), '[^0-9]', '', 'g'),
            '^44', '0'
        ), '') AS norm_phone,
        NULLIF(LOWER(TRIM(REGEXP_REPLACE(COALESCE(customer_name, ''), '\s+', ' ', 'g'))), '') AS norm_name,
        NULLIF(UPPER(REPLACE(COALESCE(postcode, ''), ' ', '')), '') AS norm_postcode
    FROM raw
),
keyed AS (
    SELECT
        *,
        CASE
            WHEN norm_email IS NOT NULL THEN 'E:' || norm_email
            WHEN norm_phone IS NOT NULL THEN 'P:' || norm_phone
            WHEN norm_name IS NOT NULL AND norm_postcode IS NOT NULL THEN 'NP:' || norm_name || '|' || norm_postcode
            ELSE 'U:' || order_id
        END AS match_key,
        CASE
            WHEN norm_email IS NOT NULL THEN 'Tier 1: email'
            WHEN norm_phone IS NOT NULL THEN 'Tier 2: phone'
            WHEN norm_name IS NOT NULL AND norm_postcode IS NOT NULL THEN 'Tier 3: name+postcode'
            ELSE 'Tier 4: unresolved'
        END AS match_tier
    FROM cleaned
),
with_id AS (
    SELECT
        *,
        'CUST-' || LPAD(CAST(DENSE_RANK() OVER (ORDER BY match_key) AS VARCHAR), 4, '0') AS customer_id
    FROM keyed
),
-- Lookup table of phones + postcodes belonging to Tier 1 (email) customers
tier1_lookup AS (
    SELECT DISTINCT
        norm_phone,
        norm_postcode
    FROM with_id
    WHERE match_tier = 'Tier 1: email'
),
overlap_check AS (
    SELECT
        w.match_tier,
        w.customer_id,
        w.order_id,
        CASE
            WHEN EXISTS (
                SELECT 1 FROM tier1_lookup t1
                WHERE w.norm_phone IS NOT NULL AND w.norm_postcode IS NOT NULL
                  AND w.norm_phone = t1.norm_phone AND w.norm_postcode = t1.norm_postcode
            ) THEN 'Overlap: phone + postcode'
            WHEN EXISTS (
                SELECT 1 FROM tier1_lookup t1
                WHERE w.norm_phone IS NOT NULL AND w.norm_phone = t1.norm_phone
            ) THEN 'Overlap: phone only'
            WHEN EXISTS (
                SELECT 1 FROM tier1_lookup t1
                WHERE w.norm_postcode IS NOT NULL AND w.norm_postcode = t1.norm_postcode
            ) THEN 'Overlap: postcode only'
            ELSE 'No overlap with Tier 1'
        END AS overlap_type
    FROM with_id w
    WHERE w.match_tier IN ('Tier 2: phone', 'Tier 3: name+postcode')
)
SELECT
    match_tier,
    overlap_type,
    COUNT(DISTINCT customer_id) AS customer_count,
    COUNT(*) AS order_rows
FROM overlap_check
GROUP BY match_tier, overlap_type
ORDER BY match_tier, overlap_type;



WITH cleaned AS (
    SELECT
        "Order ID" as order_id,
        "Customer Name" as customer_name,
        NULLIF(LOWER(TRIM(Email)), '') AS norm_email,
        NULLIF(REGEXP_REPLACE(
            REGEXP_REPLACE(COALESCE(Phone, ''), '[^0-9]', '', 'g'),
            '^44', '0'
        ), '') AS norm_phone,
        NULLIF(LOWER(TRIM(REGEXP_REPLACE(COALESCE(customer_name, ''), '\s+', ' ', 'g'))), '') AS norm_name,
        NULLIF(UPPER(REPLACE(COALESCE(Postcode, ''), ' ', '')), '') AS norm_postcode
    FROM raw
),
keyed AS (
    SELECT
        *,
        CASE
            WHEN norm_email IS NOT NULL THEN 'E:' || norm_email
            WHEN norm_phone IS NOT NULL THEN 'P:' || norm_phone
            WHEN norm_name IS NOT NULL AND norm_postcode IS NOT NULL THEN 'NP:' || norm_name || '|' || norm_postcode
            ELSE 'U:' || order_id
        END AS match_key,
        CASE
            WHEN norm_email IS NOT NULL THEN 'Tier 1: email'
            WHEN norm_phone IS NOT NULL THEN 'Tier 2: phone'
            WHEN norm_name IS NOT NULL AND norm_postcode IS NOT NULL THEN 'Tier 3: name+postcode'
            ELSE 'Tier 4: unresolved'
        END AS match_tier
    FROM cleaned
),
with_id AS (
    SELECT
        *,
        'CUST-' || LPAD(CAST(DENSE_RANK() OVER (ORDER BY match_key) AS VARCHAR), 4, '0') AS customer_id
    FROM keyed
),
tier1_lookup AS (
    SELECT DISTINCT
        norm_phone,
        norm_postcode
    FROM with_id
    WHERE match_tier = 'Tier 1: email'
),
overlap_check AS (
    SELECT
        w.match_tier,
        w.customer_id,
        w.order_id,
        CASE
            WHEN w.match_tier = 'Tier 1: email' THEN 'N/A (baseline Tier 1)'
            WHEN w.match_tier = 'Tier 4: unresolved' THEN 'N/A (unresolved)'
            WHEN EXISTS (
                SELECT 1 FROM tier1_lookup t1
                WHERE w.norm_phone IS NOT NULL AND w.norm_postcode IS NOT NULL
                  AND w.norm_phone = t1.norm_phone AND w.norm_postcode = t1.norm_postcode
            ) THEN 'Overlap: phone + postcode'
            WHEN EXISTS (
                SELECT 1 FROM tier1_lookup t1
                WHERE w.norm_phone IS NOT NULL AND w.norm_phone = t1.norm_phone
            ) THEN 'Overlap: phone only'
            WHEN EXISTS (
                SELECT 1 FROM tier1_lookup t1
                WHERE w.norm_postcode IS NOT NULL AND w.norm_postcode = t1.norm_postcode
            ) THEN 'Overlap: postcode only'
            ELSE 'No overlap with Tier 1'
        END AS overlap_type
    FROM with_id w
)
SELECT
    match_tier,
    overlap_type,
    COUNT(DISTINCT customer_id) AS customer_count,
    COUNT(*) AS order_rows
FROM overlap_check
GROUP BY match_tier, overlap_type
ORDER BY match_tier, overlap_type;

|      match_tier       |       overlap_type        | customer_count | order_rows |
|-----------------------|---------------------------|---------------:|-----------:|
| Tier 1: email         | N/A (baseline Tier 1)     | 899            | 16498      |
| Tier 2: phone         | Overlap: phone + postcode | 189            | 233        |
| Tier 2: phone         | Overlap: phone only       | 204            | 261        |
| Tier 3: name+postcode | Overlap: postcode only    | 5              | 5          |
| Tier 4: unresolved    | N/A (unresolved)          | 8              | 8          |


CREATE OR REPLACE TABLE orders_with_id AS
WITH cleaned AS (
    SELECT
        "Order ID" as order_id,
        "Customer Name" as customer_name,
        Email as email,
        Phone as phone,
        Postcode as postcode,
        NULLIF(LOWER(TRIM(email)), '') AS norm_email,
        NULLIF(REGEXP_REPLACE(
            REGEXP_REPLACE(COALESCE(phone, ''), '[^0-9]', '', 'g'),
            '^44', '0'
        ), '') AS norm_phone,
        NULLIF(LOWER(TRIM(REGEXP_REPLACE(COALESCE(customer_name, ''), '\s+', ' ', 'g'))), '') AS norm_name,
        NULLIF(UPPER(REPLACE(COALESCE(postcode, ''), ' ', '')), '') AS norm_postcode
    FROM raw
),
keyed AS (
    SELECT
        *,
        CASE
            WHEN norm_email IS NOT NULL THEN 'E:' || norm_email
            WHEN norm_phone IS NOT NULL THEN 'P:' || norm_phone
            WHEN norm_name IS NOT NULL AND norm_postcode IS NOT NULL THEN 'NP:' || norm_name || '|' || norm_postcode
            ELSE 'U:' || order_id
        END AS match_key,
        CASE
            WHEN norm_email IS NOT NULL THEN 'Tier 1: email'
            WHEN norm_phone IS NOT NULL THEN 'Tier 2: phone'
            WHEN norm_name IS NOT NULL AND norm_postcode IS NOT NULL THEN 'Tier 3: name+postcode'
            ELSE 'Tier 4: unresolved'
        END AS match_tier
    FROM cleaned
)
SELECT
    *,
    'CUST-' || LPAD(CAST(DENSE_RANK() OVER (ORDER BY match_key) AS VARCHAR), 4, '0') AS customer_id
FROM keyed;

-- A) Same match_key used with multiple different names (shared email/phone?)
SELECT match_key, COUNT(DISTINCT norm_name) AS name_variants, STRING_AGG(DISTINCT customer_name, ' | ') AS names
FROM orders_with_id
GROUP BY match_key
HAVING COUNT(DISTINCT norm_name) > 1;

None

-- B) Same name, different emails/phones (confirms namesakes stayed separate)
SELECT COUNT(*) AS shared_name_count
    FROM (
        SELECT 
            norm_name, 
            COUNT(DISTINCT customer_id) AS distinct_customers, 
            STRING_AGG(DISTINCT norm_email, ' | ') AS emails
        FROM orders_with_id
        WHERE norm_name IS NOT NULL
        GROUP BY norm_name
        HAVING COUNT(DISTINCT customer_id) > 1
);

| shared_name_count |
|------------------:|
| 357               |

SELECT
    COUNT(*) AS shared_name_count,
    SUM(distinct_customers) AS total_customers_affected
FROM (
    SELECT
        norm_name,
        COUNT(DISTINCT customer_id) AS distinct_customers
    FROM orders_with_id
    WHERE norm_name IS NOT NULL
    GROUP BY norm_name
    HAVING COUNT(DISTINCT customer_id) > 1
);
| shared_name_count | total_customers_affected |
|------------------:|-------------------------:|
| 357               | 784                      |


-- C) Unresolved rows
SELECT 
    order_id, 
    customer_name, 
    email, 
    phone, 
    postcode
FROM orders_with_id
WHERE match_tier = 'Tier 4: unresolved';

| order_id  |  customer_name  | email | phone | postcode |
|-----------|-----------------|-------|-------|----------|
| FM-000040 | Ivy Evans       | NULL  | NULL  | NULL     |
| FM-001600 | Ivy Brown       | NULL  | NULL  | NULL     |
| FM-001809 | Mohammed Wilson | NULL  | NULL  | NULL     |
| FM-002664 | Rosa Baker      | NULL  | NULL  | NULL     |
| FM-002667 | Hannah Wilson   | NULL  | NULL  | NULL     |
| FM-004207 | Nadia Ahmed     | NULL  | NULL  | NULL     |
| FM-004678 | Priya Hughes    | NULL  | NULL  | NULL     |
| FM-005212 | Freya Davies    | NULL  | NULL  | NULL     |