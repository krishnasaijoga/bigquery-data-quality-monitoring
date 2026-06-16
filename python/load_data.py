from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from google.api_core.exceptions import Conflict
from google.cloud import bigquery


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_FILE = PROJECT_ROOT / "data" / "digital_events.csv"

load_dotenv(PROJECT_ROOT / ".env")

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("BQ_DATASET_ID", "digital_event_dq")
LOCATION = os.getenv("BQ_LOCATION", "asia-south1")


def validate_configuration() -> None:
    if not PROJECT_ID:
        raise ValueError("GCP_PROJECT_ID is missing from the .env file.")

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            "digital_events.csv was not found. "
            "Run generate_event_data.py first."
        )


def create_dataset(client: bigquery.Client) -> None:
    dataset_id = f"{PROJECT_ID}.{DATASET_ID}"

    dataset = bigquery.Dataset(dataset_id)
    dataset.location = LOCATION
    dataset.description = "Digital event data quality monitoring dataset."

    try:
        client.create_dataset(dataset)
        print(f"Created dataset: {dataset_id}")
    except Conflict:
        print(f"Dataset already exists: {dataset_id}")


def load_raw_events(client: bigquery.Client) -> None:
    table_id = f"{PROJECT_ID}.{DATASET_ID}.raw_events"

    schema = [
        bigquery.SchemaField("event_id", "STRING"),
        bigquery.SchemaField("user_id", "STRING"),
        bigquery.SchemaField("session_id", "STRING"),
        bigquery.SchemaField("event_type", "STRING"),
        bigquery.SchemaField("event_timestamp", "TIMESTAMP"),
        bigquery.SchemaField("page_url", "STRING"),
        bigquery.SchemaField("device_type", "STRING"),
        bigquery.SchemaField("country", "STRING"),
        bigquery.SchemaField("platform", "STRING"),
        bigquery.SchemaField("event_value", "FLOAT64"),
        bigquery.SchemaField("ingestion_timestamp", "TIMESTAMP"),
    ]

    job_config = bigquery.LoadJobConfig(
        schema=schema,
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )

    with CSV_FILE.open("rb") as csv_file:
        load_job = client.load_table_from_file(
            csv_file,
            table_id,
            job_config=job_config,
            location=LOCATION,
        )

    print("Loading data into BigQuery...")
    load_job.result()

    table = client.get_table(table_id)

    print(f"Table created: {table_id}")
    print(f"Rows loaded: {table.num_rows:,}")


def main() -> None:
    validate_configuration()

    client = bigquery.Client(
        project=PROJECT_ID,
        location=LOCATION,
    )

    create_dataset(client)
    load_raw_events(client)


if __name__ == "__main__":
    main()