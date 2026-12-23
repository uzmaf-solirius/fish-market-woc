# %% Imports
import hashlib
import json
import uuid
from datetime import datetime
import boto3
from pathlib import Path

# %% File locations
market_sales_file = "raw/fish_market_sales.csv" 
stores_file = "reference/stores.csv"
catalogue_file = "reference/fish_catalogue.json"
price_file = "reference/price_list.json"

# %% Batch ingestion settings
s3 = boto3.client('s3')
bucket_name = 'bronze-bucket'
# file_name = 'fish_market_sales.csv'
batch_id = str(uuid.uuid4())
ingest_date = datetime.utcnow().strftime('%Y-%m-%d')

# Calculate file checksum
with open(file_name, 'rb') as f:
  file_bytes = f.read()
  file_checksum = hashlib.sha256(file_bytes).hexdigest()

# Construct metadata dictionary
metadata = {
    'source_file_name': file_name,
    'file_checksum': file_checksum,
    'ingestion_timestamp': datetime.utcnow.isoformat(),
    'batch_id': batch_id,
}

# Upload original file
s3.upload_file(
    file_name, bucket_name, f'bronze/sales/ingest_date={ingest_date}/{file_name}'
)

# Upload metadata sidecar file alongside it
s3.put_object(
    Bucket=bucket_name,
    Key=f'bronze/sales/ingest_date={ingest_date}/{file_name}.metadata.json',
    Body=json.dumps(metadata, indent=2),
)