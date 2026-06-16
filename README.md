# BigQuery Data Quality Monitoring System for Digital Event Data

## Project Overview

This project implements a BigQuery-based DataOps solution for monitoring and validating digital product event data.

The dataset contains events such as:

* Login
* Page view
* Search
* Button click
* Add to cart
* Payment attempt
* Payment success
* Logout

The project generates synthetic event data, deliberately introduces data-quality issues, loads the data into BigQuery, executes automated SQL-based validation checks through Python, stores validation history, and visualizes the results through Looker Studio.

## Business Problem

Digital products generate large volumes of event data used for customer analytics, product reporting, funnel analysis, and operational monitoring.

Incorrect or incomplete events can cause unreliable reports and business decisions. Common issues include:

* Missing event identifiers
* Missing user or session information
* Duplicate events
* Unsupported event types
* Invalid device values
* Future-dated timestamps

This project demonstrates how these issues can be identified, recorded, corrected, and monitored before the data is used for downstream analytics.

## Technology Stack

* Google BigQuery
* GoogleSQL
* Python
* Google Cloud Python Client Library
* Looker Studio
* VS Code
* Git and GitHub

## Solution Architecture

```text
Python synthetic data generator
            |
            v
    CSV event dataset
            |
            v
 Python BigQuery load job
            |
            v
 BigQuery raw_events table
            |
            +----------------------------+
            |                            |
            v                            v
 SQL clean transformation       Python validation engine
            |                            |
            v                            v
 BigQuery clean_events       dq_validation_results
                                          |
                                          v
                                dq_validation_runs
                                          |
                                          v
                                BigQuery reporting views
                                          |
                                          v
                               Looker Studio dashboard
```

## Project Structure

```text
bigquery-data-quality-monitoring/
│
├── data/
│   └── digital_events.csv
│
├── python/
│   ├── generate_event_data.py
│   ├── load_data.py
│   └── run_quality_checks.py
│
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_create_clean_events.sql
│   ├── 03_create_dashboard_views.sql
│   ├── 04_fix_some_quality_issues.sql
│   ├── 05_fix_remaining_quality_issues.sql
│   └── 06_fix_all_remaining_issues.sql
│
├── docs/
│   ├── architecture.md
│   ├── data_quality_rules.md
│   └── operational_runbook.md
│
├── screenshots/
│   ├── 01_raw_events_table.png
│   ├── 02_clean_events_table.png
│   ├── 03_validation_results.png
│   ├── 04_validation_runs.png
│   └── 05_looker_dashboard.png
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## BigQuery Objects

### Tables

| Object                  | Purpose                                  |
| ----------------------- | ---------------------------------------- |
| `raw_events`            | Stores the original digital event data   |
| `clean_events`          | Stores validated and deduplicated events |
| `dq_validation_results` | Stores rule-level validation results     |
| `dq_validation_runs`    | Stores validation-run summaries          |

### Views

| Object                         | Purpose                                        |
| ------------------------------ | ---------------------------------------------- |
| `vw_latest_validation_results` | Returns results from the latest validation run |
| `vw_validation_trend`          | Returns historical rule-level failures         |
| `vw_latest_run_summary`        | Returns the latest run summary                 |
| `vw_record_reconciliation`     | Compares raw and cleaned record counts         |

## Data Quality Rules

| Rule ID | Rule                   | Category     | Severity |
| ------- | ---------------------- | ------------ | -------- |
| DQ001   | Missing event ID       | Completeness | Critical |
| DQ002   | Missing user ID        | Completeness | High     |
| DQ003   | Missing session ID     | Completeness | High     |
| DQ004   | Duplicate event ID     | Uniqueness   | Critical |
| DQ005   | Invalid event type     | Validity     | High     |
| DQ006   | Future event timestamp | Validity     | High     |
| DQ007   | Invalid device type    | Validity     | Medium   |

## Validation Workflow

1. Generate synthetic event data using Python.
2. Introduce controlled data-quality defects.
3. Load the generated CSV into BigQuery.
4. Execute SQL transformations to create a cleaned event table.
5. Run quality rules through Python and BigQuery SQL.
6. Store rule-level results and validation-run summaries.
7. Correct selected source-data defects.
8. Run validations again to demonstrate quality improvement.
9. Visualize current status and historical trends through Looker Studio.

## Project Results

The generated source initially contained 5,003 rows, including three duplicate records and multiple intentionally invalid records.

After correction and deduplication:

* Final validated records: 5,000
* Rules executed: 7
* Rules passed: 7
* Rules failed: 0
* Data-quality pass rate: 100%

The validation history demonstrates progression from multiple rule failures to a fully validated dataset.

## Dashboard

![Looker Studio Dashboard](screenshots/looker_studio_dashboard.png)

The dashboard includes:

* Total records processed
* Total failed records
* Passed and failed checks
* Data-quality pass percentage
* Maximum failed records by validation rule
* Latest validation status
* Rule-level validation results
* Failure trends across validation runs
* Raw versus clean record reconciliation

## Local Setup

### 1. Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a local `.env` file based on `.env.example`.

```env
GCP_PROJECT_ID=your-project-id
BQ_DATASET_ID=digital_event_dq
BQ_LOCATION=asia-south1
```

### 4. Configure Google Cloud authentication

```powershell
gcloud auth login
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
```

## Execution Order

Run these commands in the VS Code terminal:

```powershell
python python/generate_event_data.py
python python/load_data.py
```

Run these SQL files in BigQuery Studio:

```text
sql/01_create_tables.sql
sql/02_create_clean_events.sql
```

Then execute:

```powershell
python python/run_quality_checks.py
```

Finally, run:

```text
sql/03_create_dashboard_views.sql
```

## Operational Monitoring

Each validation run stores:

* Unique validation-run ID
* Rule ID and rule name
* Rule category and severity
* Records evaluated
* Failed and passed record counts
* Failure percentage
* Pass or fail status
* Execution timestamp
* Run-level summary information

## Future Enhancements

* Schedule validations using Cloud Scheduler or Cloud Run
* Add email or Pub/Sub alerts for critical failures
* Store rejected records in a quarantine table
* Add schema-drift detection
* Add freshness and source-to-target reconciliation checks
* Add Cloud Storage as a landing zone
* Introduce Dataform or Cloud Composer for orchestration
