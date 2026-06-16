# Operational Runbook

## Purpose

This runbook explains how to generate data, load it into BigQuery, execute validations, rebuild cleaned tables, investigate failures, and recover from common errors.

## Activate the Virtual Environment

Run in the VS Code terminal:

```powershell
.venv\Scripts\Activate.ps1
```

## Generate the Event Dataset

```powershell
python python/generate_event_data.py
```

Expected result:

```text
Total records: 5,003
```

## Load Data into BigQuery

```powershell
python python/load_data.py
```

Expected result:

```text
Rows loaded: 5,003
```

## Create BigQuery Validation Tables

Run the following file in BigQuery Studio:

```text
sql/01_create_tables.sql
```

## Create or Refresh the Clean Table

Run:

```text
sql/02_create_clean_events.sql
```

## Execute Data Quality Checks

Run in the VS Code terminal:

```powershell
python python/run_quality_checks.py
```

The script writes results to:

```text
dq_validation_results
dq_validation_runs
```

## Create or Refresh Dashboard Views

Run:

```text
sql/03_create_dashboard_views.sql
```

## Investigating a Failed Rule

1. Identify the failing rule in `dq_validation_results`.
2. Review its failed-record count and severity.
3. Run the rule query directly against `raw_events`.
4. Inspect the affected records.
5. Correct or quarantine the invalid records.
6. Rerun the quality-check script.
7. Confirm that the result changes to `PASS`.
8. Refresh the cleaned table and Looker Studio dashboard.

## Authentication Error

If Python reports that default credentials were not found, run:

```powershell
gcloud auth application-default login
```

Set the quota project:

```powershell
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
```

## Dataset Not Found

Check `.env`:

```env
GCP_PROJECT_ID=your-project-id
BQ_DATASET_ID=digital_event_dq
BQ_LOCATION=asia-south1
```

Confirm that the dataset name in `.env`, Python, and SQL is identical.

## Location Mismatch

All BigQuery datasets, load jobs, tables, and queries must use the same location.

This project uses:

```text
asia-south1
```

## Table Not Found

Confirm the execution order:

1. Generate the CSV.
2. Run `load_data.py`.
3. Confirm `raw_events`.
4. Run `01_create_tables.sql`.
5. Run `02_create_clean_events.sql`.
6. Run `run_quality_checks.py`.
7. Run `03_create_dashboard_views.sql`.

## Empty Dashboard

1. Confirm validation results exist.
2. Confirm dashboard views return data.
3. Refresh the Looker Studio data source.
4. Confirm the report uses the correct project and dataset.
5. Confirm chart filters match uppercase status values such as `PASS` and `FAIL`.

## Recovery Procedure

1. Correct the configuration or source-data issue.
2. Reload `raw_events` when necessary.
3. Recreate `clean_events`.
4. Run the validation script.
5. Verify results in BigQuery.
6. Refresh dashboard views.
7. Refresh Looker Studio.
