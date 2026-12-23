## 001. Platform choice
- Date: 2026-12-21
- Options: Azure, AWS, Local
- Decision: AWS
- Why: Current client uses AWS
- Consequences: 

### 002. SCD choices
- Date: 2026-12-22
- Options: SCD Type 1, SCD Type 2
- Decision:
    - Type 2 SCD:
        - fish prices
        - msc_certified
    - Type 1 SCD:
        - Delivery address
        - Store address
        - Customer email
        - Customer phone number
- Why: Keep track of price history for analytics, and certificates for changes in origins/suppliers and audit purposes. Other fields are not important for business operations beyond current data.

### 003. Bronze layout
- Date: 2026-12-23
- Options: load in all files as is, incorporate watermarks to prevent idempotency with metadata attached.
- DEcision: Upload and store data with timestampe references and metadata for clean organisation, timebase querying and auditing. Focussed on data ingestion, separate from any cleaning, for tracability and removes reliance on having to obtain data from source systems again. 

