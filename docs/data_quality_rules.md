# Data Quality Rules

## Overview

The validation framework evaluates digital event data against completeness, uniqueness, and validity requirements.

A rule receives:

* `PASS` when zero records violate the rule.
* `FAIL` when one or more records violate the rule.

## Rules

| Rule ID | Rule Name              | Category     | Severity | Validation Condition                        |
| ------- | ---------------------- | ------------ | -------- | ------------------------------------------- |
| DQ001   | Missing event ID       | Completeness | Critical | `event_id` must not be null or blank        |
| DQ002   | Missing user ID        | Completeness | High     | `user_id` must not be null or blank         |
| DQ003   | Missing session ID     | Completeness | High     | `session_id` must not be null or blank      |
| DQ004   | Duplicate event ID     | Uniqueness   | Critical | Every nonblank `event_id` must be unique    |
| DQ005   | Invalid event type     | Validity     | High     | Event type must belong to the approved list |
| DQ006   | Future event timestamp | Validity     | High     | Event timestamp must not be in the future   |
| DQ007   | Invalid device type    | Validity     | Medium   | Device must be mobile, desktop, or tablet   |

## Approved Event Types

```text
login
page_view
search
button_click
add_to_cart
payment_attempt
payment_success
logout
```

## Approved Device Types

```text
mobile
desktop
tablet
```

## Validation Metadata

Every rule result contains:

* Validation run ID
* Rule ID
* Rule name
* Rule category
* Rule description
* Source table
* Records evaluated
* Failed record count
* Passed record count
* Failure percentage
* Validation status
* Severity
* Execution timestamp

## Failure Percentage

The failure percentage is calculated as:

```text
failed records / records evaluated × 100
```

## Remediation Approach

Records failing critical validation rules must not be used in downstream analytics until corrected or removed.

High-severity issues should be investigated and corrected before reporting.

Medium-severity issues may be corrected through controlled standardization where the expected value is known.
