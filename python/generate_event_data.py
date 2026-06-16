from __future__ import annotations

import csv
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = PROJECT_ROOT / "data" / "digital_events.csv"

NUMBER_OF_VALID_RECORDS = 5000

VALID_EVENT_TYPES = [
    "login",
    "page_view",
    "search",
    "button_click",
    "add_to_cart",
    "payment_attempt",
    "payment_success",
    "logout",
]


EVENT_PAGE_MAPPING = {
    "login": "/login",
    "page_view": "/home",
    "search": "/search",
    "button_click": "/products",
    "add_to_cart": "/cart",
    "payment_attempt": "/checkout",
    "payment_success": "/payment-success",
    "logout": "/logout",
}

DEVICE_TYPES = ["mobile", "desktop", "tablet"]
COUNTRIES = ["India", "United Kingdom", "United States", "Germany", "Singapore"]
PLATFORMS = ["web", "android", "ios"]


def random_past_timestamp() -> datetime:
    now = datetime.now(timezone.utc)

    return now - timedelta(
        days=random.randint(0, 29),
        seconds=random.randint(0, 86399),
    )


def create_valid_event(index: int) -> dict[str, object]:
    event_type = random.choice(VALID_EVENT_TYPES)
    event_timestamp = random_past_timestamp()

    event_value = 0.0

    if event_type in {"payment_attempt", "payment_success"}:
        event_value = round(random.uniform(100, 5000), 2)

    return {
        "event_id": f"EVT-{index:06d}-{uuid.uuid4().hex[:8]}",
        "user_id": f"USR-{random.randint(1, 800):05d}",
        "session_id": f"SES-{random.randint(1, 1500):06d}",
        "event_type": event_type,
        "event_timestamp": event_timestamp.isoformat(),
        "page_url": EVENT_PAGE_MAPPING[event_type],
        "device_type": random.choice(DEVICE_TYPES),
        "country": random.choice(COUNTRIES),
        "platform": random.choice(PLATFORMS),
        "event_value": event_value,
        "ingestion_timestamp": datetime.now(timezone.utc).isoformat(),
    }


def introduce_quality_issues(events: list[dict[str, object]]) -> None:
    for index in range(0, 10):
        events[index]["event_id"] = ""

    for index in range(10, 25):
        events[index]["user_id"] = ""

    for index in range(25, 40):
        events[index]["session_id"] = ""

    for index in range(40, 55):
        events[index]["event_type"] = "invalid_event"

    future_timestamp = datetime.now(timezone.utc) + timedelta(days=30)

    for index in range(55, 65):
        events[index]["event_timestamp"] = future_timestamp.isoformat()

    for index in range(65, 75):
        events[index]["device_type"] = "smart_fridge"

    events.extend(
        [
            events[100].copy(),
            events[101].copy(),
            events[102].copy(),
        ]
    )


def main() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    random.seed(42)

    events = [
        create_valid_event(index)
        for index in range(1, NUMBER_OF_VALID_RECORDS + 1)
    ]

    introduce_quality_issues(events)

    columns = list(events[0].keys())

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(events)

    print(f"Dataset created: {OUTPUT_FILE}")
    print(f"Total records: {len(events):,}")


if __name__ == "__main__":
    main()