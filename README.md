# Account Takeover Investigation

Data Analyst Intern case study for GeoComply.

## Assessment

- [Assessment answers](docs/assessment.md)
- [Transaction verdicts](docs/verdicts.md)
- [Investigation notes](docs/working_notes.md)

## Setup

Tested with Python 3.14.6 on Windows.

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

## Part 1 - Run the investigation

    python src/investigation.py

The script validates transaction records, calculates distance
and implied speed, and identifies shared devices and IP addresses.

GeoPy provides geodesic distance calculations. SQLite runs
the shared-device query without an additional dependency.

## Part 2 - Run the detection signal

    python -m src.detection

The signal identifies earlier cross-account device reuse and
returns supporting transactions, purchase details, device
familiarity and readable time gaps.

Transactions are replayed chronologically. The detection function
accepts an optional historical lookback period.

Alerts are intended for analyst review, not automatic blocking.

## Run tests

    python -m pytest -q

## Evidence

- [Transaction evidence](outputs/transaction_evidence.csv)
- [Shared identifiers](outputs/shared_identifiers.csv)
- [Shared-device SQL query](sql/shared_devices.sql)

The original malformed values are preserved in the source data.
Fraud verdicts are analytical judgments, not automated classifications.
