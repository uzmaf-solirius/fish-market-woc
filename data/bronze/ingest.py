import hashlib
import json
import logging
import os
from pathlib import Path
import time
import uuid
from datetime import datetime
import boto3
import requests
from dotenv import load_dotenv

# Set up logging to log every retry attempt
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

# Load AWS credentials
load_dotenv(override=True)

# S3 Configuration
s3 = boto3.client("s3")

BUCKET_NAME = 'woc-data-engineering-2026-bronze-layer-bucket'
API_BASE_URL = "http://127.0.0.1:8000"  

BATCH_ID = str(uuid.uuid4())
INGEST_DATE = datetime.now().strftime("%Y-%m-%d")


def fetch_with_retry(url, max_retries=5, initial_backoff=1):
    """Calls an API endpoint with exponential backoff and retries on 503 errors."""
    backoff = initial_backoff

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, timeout=10)

            # Handle deliberate HTTP 503 Service Unavailable errors
            if response.status_code == 503:
            logging.warning(
                f"[HTTP 503] Flaky API attempt {attempt}/{max_retries} for {url}."
                f" Retrying in {backoff}s..."
            )
            else:
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            logging.warning(
                f"[Attempt {attempt}/{max_retries}] Request error: {e}. Retrying in"
                f" {backoff}s..."
            )

        if attempt < max_retries:
            time.sleep(backoff)
            backoff *= 2  # Exponential backoff (1s, 2s, 4s, 8s, 16s)

        raise Exception(
            f"Failed to fetch {url} after {max_retries} attempts due to repeated 503s"
            " or connection errors."
        )


def land_to_bronze(endpoint_name, data):
    """Lands raw API JSON data into S3 Bronze layer with metadata."""
    json_bytes = json.dumps(data, indent=2).encode("utf-8")
    file_checksum = hashlib.sha256(json_bytes).hexdigest()
    s3_key = f"bronze/{endpoint_name}/{INGEST_DATE}/{endpoint_name}.json"

    # Upload unchanged raw API data
    s3.put_object(
        Bucket=BUCKET_NAME, Key=s3_key, Body=json_bytes, ContentType="application/json"
    )

    # Create and upload sidecar metadata file
    metadata = {
        "endpoint": endpoint_name,
        "source_url": f"{API_BASE_URL}/{endpoint_name}",
        "file_checksum": file_checksum,
        "ingestion_timestamp": datetime.utcnow().isoformat(),
        "batch_id": BATCH_ID,
        "record_count": len(data) if isinstance(data, list) else 1,
    }

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=f"{s3_key}.metadata.json",
        Body=json.dumps(metadata, indent=2),
        ContentType="application/json",
    )

    logging.info(f"Landed '{endpoint_name}' raw data and metadata to S3.")


def main():
  # 1. Fetch single endpoints: /fish and /prices
    for endpoint in ["fish", "prices"]:
        url = f"{API_BASE_URL}/{endpoint}"
        data = fetch_with_retry(url)
        land_to_bronze(endpoint, data)

    # 2. Fetch paginated endpoint: /reviews
    reviews_url = f"{API_BASE_URL}/reviews"
    all_reviews = []
    page_count = 0
    page = 1

    while page is not None:
        logging.info(f"Fetching reviews page {page}...")
        url = f"{API_BASE_URL}/reviews?page={page}"
        page_data = fetch_with_retry(url)

        # Extract records (adjust key if mock_api returns 'data' or 'reviews')
        records = page_data.get("data", page_data.get("reviews", []))
        all_reviews.extend(records)

        # Check for next_page as an integer or null/none
        next_page = page_data.get("next_page")

        # If next_page is an integer, set page to it; otherwise stop the loop
        if isinstance(next_page, int):
            page = next_page
        else:
            page = None

#   while reviews_url:
#     page_count += 1
#     logging.info(f"Fetching reviews page {page_count}...")
#     page_data = fetch_with_retry(reviews_url)

#     # Extract records and next_page link
#     records = page_data.get("data", page_data.get("reviews", []))
#     all_reviews.extend(records)

#     # Follow next_page link until null
#     next_page = page_data.get("next_page")
#     print(f"next page: {next_page}")
#     print(f"page data: {page_data}")
    # if next_page:
    #   reviews_url = f"{API_BASE_URL}{next_page}"
    # else:
    #   reviews_url = None
    # If next_page is an integer, set page to it; otherwise stop the loop

    land_to_bronze("reviews", all_reviews)
    logging.info(
    f"Finished API Ingestion. Total reviews collected: {len(all_reviews)}"
    )


if __name__ == "__main__":
  main()