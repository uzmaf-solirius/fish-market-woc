### Aim: Record row counts, distinct values per column, null counts, and every problem you find in docs/profiling.md.

#### Row counts
17005

#### Distinct values/column
| Order ID | Order Date | Customer Name | Email | Phone | Delivery Address | Postcode | Fish | Quantity | Unit Price | Discount | Line Total | Sales Channel | Store | Payment Method | Notes |
|---------:|-----------:|--------------:|------:|------:|-----------------:|---------:|-----:|---------:|-----------:|---------:|-----------:|--------------:|------:|---------------:|------:|
| 9631     | 9182       | 1103          | 899   | 1350  | 772              | 1446     | 47   | 28       | 36         | 1        | 292        | 11            | 3     | 3              | 6     |

#### Nulls condensed
|   column_name    | null_count | null_pct |
|------------------|-----------:|---------:|
| Discount         | 15891      | 93.45    |
| Notes            | 14016      | 82.42    |
| Delivery Address | 9358       | 55.03    |
| Postcode         | 9358       | 55.03    |
| Email            | 507        | 2.98     |
| Phone            | 344        | 2.02     |
| Order ID         | 0          | 0.00     |
| Order Date       | 0          | 0.00     |
| Customer Name    | 0          | 0.00     |
| Fish             | 0          | 0.00     |
| Quantity         | 0          | 0.00     |
| Unit Price       | 0          | 0.00     |
| Line Total       | 0          | 0.00     |
| Sales Channel    | 0          | 0.00     |
| Store            | 0          | 0.00     |
| Payment Method   | 0          | 0.00     |

#### Formats
- All column types are the same.
- Validation rules aren't set e.g. `Sales Channel` include `web` which isn't supposed to be an option
- `Fish` has entries with whitespace in front etc.
- Upper and lower case both used in `Fish` and `Customer Name`
 

|   column_name    | column_type |            min            |            max             | approx_unique | avg  | std  | q25  | q50  | q75  | count | null_percentage |
|------------------|-------------|---------------------------|----------------------------|--------------:|------|------|------|------|------|------:|----------------:|
| Order ID         | VARCHAR     | FM-000001                 | FM-009631                  | 9280          | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Order Date       | VARCHAR     | 01/01/2024                | 9 Sep 2025                 | 9720          | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Customer Name    | VARCHAR     |   Adam Hughes             | zara wilson                | 1102          | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Email            | VARCHAR     | adam.ahmed226@example.com | zara.wilson710@example.com | 876           | NULL | NULL | NULL | NULL | NULL | 17005 | 2.98            |
| Phone            | VARCHAR     | 07700 900000              | 07700900899                | 1387          | NULL | NULL | NULL | NULL | NULL | 17005 | 2.02            |
| Delivery Address | VARCHAR     | 1 Lighthouse Road, London | 99 Quay Walk, London       | 784           | NULL | NULL | NULL | NULL | NULL | 17005 | 55.03           |
| Postcode         | VARCHAR     | E1 1NZ                    | se16 8zf                   | 1382          | NULL | NULL | NULL | NULL | NULL | 17005 | 55.03           |
| Fish             | VARCHAR     |  Carp                     | tuna                       | 48            | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Quantity         | VARCHAR     | -1                        | 9                          | 28            | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Unit Price       | VARCHAR     | 10.00                     | £9.98                      | 37            | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Discount         | VARCHAR     | 10%                       | 10%                        | 1             | NULL | NULL | NULL | NULL | NULL | 17005 | 93.45           |
| Line Total       | VARCHAR     | -10.00                    | 99.80                      | 283           | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Sales Channel    | VARCHAR     | Online                    | web                        | 11            | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Store            | VARCHAR     | Archway Shop              | Riverside Shop             | 3             | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Payment Method   | VARCHAR     | Card                      | Invoice                    | 3             | NULL | NULL | NULL | NULL | NULL | 17005 | 0.00            |
| Notes            | VARCHAR     | Call on arrival           | Refund                     | 6             | NULL | NULL | NULL | NULL | NULL | 17005 | 82.42           | 

#### Duplicates
| total_rows | duplicate_rows |
|-----------:|---------------:|
| 17005      | 101            |

#### Business entities
- Customer details: name, phone number, person_id, email
- Orders: order id, order date, person_id, address, post code, store id, notes, payment method, sales channel
- Order lines: order id, line number, fish id, quantity, unit price, discount, line total
- Fish: fish_name, fish_id, quantity
- Price history: fish_id, valid from, valid to, unit price
- Store: store details

