from __future__ import annotations

import os
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import bigquery


PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("BQ_DATASET_ID", "digital_event_dq")
LOCATION = os.getenv("BQ_LOCATION", "asia-south1")

SOURCE_TABLE = f"{PROJECT_ID}.{DATASET_ID}.raw_events"
RESULT_TABLE = f"{PROJECT_ID}.{DATASET_ID}.dq_validation_results"
RUN_TABLE = f"{PROJECT_ID}.{DATASET_ID}.dq_validation_runs"


@dataclass(frozen=True)
class DataQualityRule:
    rule_id: str
    rule_name: str
    category: str
    description: str
    severity: str
    query: str


def build_rules() -> list[DataQualityRule]:
    return [
        DataQualityRule(
            "DQ001",
            "Missing event ID",
            "Completeness",
            "Event ID must not be empty.",
            "CRITICAL",
            f"""
            SELECT COUNT(*) AS failed_count
            FROM `{SOURCE_TABLE}`
            WHERE NULLIF(TRIM(event_id), '') IS NULL
            """,
        ),
        DataQualityRule(
            "DQ002",
            "Missing user ID",
            "Completeness",
            "User ID must not be empty.",
            "HIGH",
            f"""
            SELECT COUNT(*) AS failed_count
            FROM `{SOURCE_TABLE}`
            WHERE NULLIF(TRIM(user_id), '') IS NULL
            """,
        ),
        DataQualityRule(
            "DQ003",
            "Missing session ID",
            "Completeness",
            "Session ID must not be empty.",
            "HIGH",
            f"""
            SELECT COUNT(*) AS failed_count
            FROM `{SOURCE_TABLE}`
            WHERE NULLIF(TRIM(session_id), '') IS NULL
            """,
        ),
        DataQualityRule(
            "DQ004",
            "Duplicate event ID",
            "Uniqueness",
            "Event ID must be unique.",
            "CRITICAL",
            f"""
            SELECT COALESCE(SUM(record_count - 1), 0) AS failed_count
            FROM (
              SELECT event_id, COUNT(*) AS record_count
              FROM `{SOURCE_TABLE}`
              WHERE NULLIF(TRIM(event_id), '') IS NOT NULL
              GROUP BY event_id
              HAVING COUNT(*) > 1
            )
            """,
        ),
        DataQualityRule(
            "DQ005",
            "Invalid event type",
            "Validity",
            "Event type must be from the approved list.",
            "HIGH",
            f"""
            SELECT COUNT(*) AS failed_count
            FROM `{SOURCE_TABLE}`
            WHERE event_type NOT IN (
              'login',
              'page_view',
              'search',
              'button_click',
              'add_to_cart',
              'payment_attempt',
              'payment_success',
              'logout'
            )
            OR event_type IS NULL
            """,
        ),
        DataQualityRule(
            "DQ006",
            "Future event timestamp",
            "Validity",
            "Event timestamp must not be in the future.",
            "HIGH",
            f"""
            SELECT COUNT(*) AS failed_count
            FROM `{SOURCE_TABLE}`
            WHERE event_timestamp > CURRENT_TIMESTAMP()
               OR event_timestamp IS NULL
            """,
        ),
        DataQualityRule(
            "DQ007",
            "Invalid device type",
            "Validity",
            "Device must be mobile, desktop, or tablet.",
            "MEDIUM",
            f"""
            SELECT COUNT(*) AS failed_count
            FROM `{SOURCE_TABLE}`
            WHERE device_type NOT IN (
              'mobile',
              'desktop',
              'tablet'
            )
            OR device_type IS NULL
            """,
        ),
    ]


def get_count(client: bigquery.Client, query: str) -> int:
    rows = list(client.query(query, location=LOCATION).result())

    if not rows:
        return 0

    return int(rows[0]["failed_count"] or 0)


def main() -> None:
    if not PROJECT_ID:
        raise ValueError("GCP_PROJECT_ID is missing from .env")

    client = bigquery.Client(
        project=PROJECT_ID,
        location=LOCATION,
    )

    run_id = str(uuid.uuid4())
    run_started_at = datetime.now(timezone.utc)

    total_records = get_count(
        client,
        f"""
        SELECT COUNT(*) AS failed_count
        FROM `{SOURCE_TABLE}`
        """,
    )

    results = []

    for rule in build_rules():
        failed_count = get_count(client, rule.query)
        passed_count = total_records - failed_count

        failure_percentage = (
            round((failed_count / total_records) * 100, 4)
            if total_records
            else 0.0
        )

        validation_status = (
            "PASS" if failed_count == 0 else "FAIL"
        )

        result = {
            "validation_run_id": run_id,
            "rule_id": rule.rule_id,
            "rule_name": rule.rule_name,
            "rule_category": rule.category,
            "rule_description": rule.description,
            "source_table": SOURCE_TABLE,
            "records_evaluated": total_records,
            "failed_record_count": failed_count,
            "passed_record_count": passed_count,
            "failure_percentage": failure_percentage,
            "validation_status": validation_status,
            "severity": rule.severity,
            "execution_timestamp": run_started_at.isoformat(),
        }

        results.append(result)

        print(
            f"{rule.rule_id} | "
            f"{rule.rule_name} | "
            f"{validation_status} | "
            f"Failed: {failed_count}"
        )

    errors = client.insert_rows_json(
        RESULT_TABLE,
        results,
    )

    if errors:
        raise RuntimeError(errors)

    rules_passed = sum(
        result["validation_status"] == "PASS"
        for result in results
    )

    rules_failed = len(results) - rules_passed

    run_completed_at = datetime.now(timezone.utc)

    run_summary = {
        "validation_run_id": run_id,
        "source_table": SOURCE_TABLE,
        "run_status": "PASS" if rules_failed == 0 else "FAIL",
        "rules_executed": len(results),
        "rules_passed": rules_passed,
        "rules_failed": rules_failed,
        "total_failed_records": sum(
            int(result["failed_record_count"])
            for result in results
        ),
        "run_started_at": run_started_at.isoformat(),
        "run_completed_at": run_completed_at.isoformat(),
        "triggered_by": "local_python",
    }

    errors = client.insert_rows_json(
        RUN_TABLE,
        [run_summary],
    )

    if errors:
        raise RuntimeError(errors)

    print("Validation completed successfully.")


if __name__ == "__main__":
    main()