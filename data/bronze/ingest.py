import hashlib
import json
import logging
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

WATERMARK_S3_KEY = "bronze/state/watermark.json"

# Track metrics for the run report
run_metrics = {
    "batch_id": BATCH_ID,
    "ingest_date": INGEST_DATE,
    "start_time": datetime.now().isoformat(),
    "records_per_source": {},
    "total_retries": 0,
    "status": "STARTED",
}


def get_watermark():
    """Reads the last saved watermark from S3 if it exists."""
    try:
        response = s3.get_object(Bucket=BUCKET_NAME, Key=WATERMARK_S3_KEY)
        state = json.loads(response["Body"].read().decode("utf-8"))
        watermark = state.get("watermark")
        logging.info(f"Loaded existing watermark: {watermark}")
        return watermark
    except s3.exceptions.NoSuchKey:
        logging.info("No existing watermark found. This is a full load.")
        return None
    except Exception as e:
        logging.warning(
            f"Could not load watermark due to error: {e}. Defaulting to None."
        )
        return None 


def save_watermark(new_watermark):
    """Saves the new watermark to S3 *only* after a successful run."""
    state = {
        "watermark": new_watermark,
        "updated_at": datetime.utcnow().isoformat(),
    }
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=WATERMARK_S3_KEY,
        Body=json.dumps(state, indent=2),
        ContentType="application/json",
    )
    logging.info(f"Successfully updated S3 watermark to: {new_watermark}")



def fetch_with_retry(url, max_retries=5, initial_backoff=1):
    """Calls an API endpoint with exponential backoff and retries on 503 errors."""
    backoff = initial_backoff

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, timeout=10)

            # Handle deliberate HTTP 503 Service Unavailable errors
            if response.status_code == 503:
                run_metrics["total_retries"] += 1
                logging.warning(
                    f"[HTTP 503] Flaky API attempt {attempt}/{max_retries} for {url}."
                    f" Retrying in {backoff}s..."
                )
            else:
                response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            run_metrics["total_retries"] += 1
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
        Bucket=BUCKET_NAME, 
        Key=s3_key, 
        Body=json_bytes, 
        ContentType="application/json"
    )

    # Create and upload sidecar metadata file
    metadata = {
        "endpoint": endpoint_name,
        "source_url": f"{API_BASE_URL}/{endpoint_name}",
        "file_checksum": file_checksum,
        "ingestion_timestamp": datetime.now().isoformat(),
        "batch_id": BATCH_ID,
        "record_count": len(data) if isinstance(data, list) else 1,
    }

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=f"{s3_key}.metadata.json",
        Body=json.dumps(metadata, indent=2),
        ContentType="application/json",
    )

    record_count = len(data) if isinstance(data, list) else 1
    run_metrics["records_per_source"][endpoint_name] = record_count

    logging.info(f"Landed '{endpoint_name}' raw data and metadata to S3.")

def save_run_report(start_time):
    """Calculates final duration, prints the report, and stores it in S3."""
    end_time = datetime.utcnow()
    duration_seconds = (
        end_time - datetime.fromisoformat(start_time)
    ).total_seconds()

    run_metrics["end_time"] = end_time.isoformat()
    run_metrics["duration_seconds"] = duration_seconds
    run_metrics["status"] = "SUCCESS"

    # Print report to terminal
    print("\n" + "=" * 40)
    print("          PIPELINE RUN REPORT          ")
    print("=" * 40)
    print(f" Batch ID          : {run_metrics['batch_id']}")
    print(f" Ingestion Date    : {run_metrics['ingest_date']}")
    print(f" Duration          : {run_metrics['duration_seconds']:.2f} seconds")
    print(f" Total Retries     : {run_metrics['total_retries']}")
    print(" Records per Source:")
    for source, count in run_metrics["records_per_source"].items():
        print(f"   - {source}: {count} records")
    print("=" * 40 + "\n")

    # Store run report JSON in S3
    report_key = f"reports/run_report_{BATCH_ID}.json"
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=report_key,
        Body=json.dumps(run_metrics, indent=2),
        ContentType="application/json",
    )
    logging.info(f"Run report successfully stored in S3 at: {report_key}")



def main():
    start_time_str = run_metrics["start_time"]

    try:
        # 1. Fetch single endpoints: /fish and /prices
        for endpoint in ["fish", "prices"]:
            url = f"{API_BASE_URL}/{endpoint}"
            data = fetch_with_retry(url)
            land_to_bronze(endpoint, data)

        # 2. Fetch paginated endpoint: /reviews
        watermark = get_watermark()
        reviews_url = f"{API_BASE_URL}/reviews"
        if watermark:
            reviews_url += f"?since={watermark}"

        all_reviews = []
        page = 1

        while page is not None:
            logging.info(f"Fetching reviews page {page}...")
            url = (
                f"{reviews_url}&page={page}"
                if "?" in reviews_url
                else f"{reviews_url}?page={page}"
            )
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

        # Only process and save if we actually got reviews
        if all_reviews:
            land_to_bronze("reviews", all_reviews)

            # Find the latest posted_at timestamp from the newly ingested reviews to form the new watermark
            # Assumes each review record has a 'posted_at' key
            timestamps = [r.get("posted_at") for r in all_reviews if r.get("posted_at")]
            if timestamps:
                save_watermark(max(timestamps))
            logging.info(
                f"Finished API Ingestion. Total reviews collected: {len(all_reviews)}"
            )
        else:
            run_metrics["records_per_source"]["reviews"] = 0
            logging.info("No new reviews found since the last watermark.")

    except Exception as e:
        run_metrics["status"] = "FAILED"
        run_metrics["error"] = str(e)
        logging.error(f"Pipeline failed: {e}")
        raise

    finally:
        # Always generate and save/print the run report at the end of the run
        save_run_report(start_time_str)


if __name__ == "__main__":
  main()