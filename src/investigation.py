import csv
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from ipaddress import ip_address
from pathlib import Path

from geopy.distance import geodesic

ROOT = Path(__file__).resolve().parents[1]
GMT7 = timezone(timedelta(hours=7))


def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def positive_int(value):
    number = int(value)
    if number <= 0:
        raise ValueError("Expected a positive integer")
    return number


def parse_amount(value):
    if not re.fullmatch(r"[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+", value):
        raise ValueError("Invalid amount format")
    return positive_int(value.replace(",", ""))


def parse_timestamp(value):
    timestamp = datetime.strptime(value, "%Y-%m-%d %H:%M")
    return timestamp.replace(tzinfo=GMT7)


def parse_coordinate(value, limit):
    coordinate = float(value)
    if not -limit <= coordinate <= limit:
        raise ValueError("Coordinate outside valid range")
    return coordinate


def nonempty(value):
    if not value.strip():
        raise ValueError("Missing value")
    return value.strip()


def validate_transactions(rows, known_customers):
    fields = {
        "transaction_id": ("#", positive_int),
        "customer": ("Customer", nonempty),
        "timestamp": ("Time (GMT+7)", parse_timestamp),
        "amount": ("Amount (VND)", parse_amount),
        "vendor": ("Vendor", nonempty),
        "latitude": ("Latitude", lambda v: parse_coordinate(v, 90)),
        "longitude": ("Longitude", lambda v: parse_coordinate(v, 180)),
        "ip_address": ("IP address", ip_address),
        "device_id": ("Device ID", nonempty),
    }

    validated = []
    for row in rows:
        record = {"errors": []}

        for key, (column, parser) in fields.items():
            try:
                record[key] = parser(row.get(column) or "")
            except (ValueError, TypeError):
                record[key] = None
                record["errors"].append(f"invalid {column}")

        if record["customer"] and record["customer"] not in known_customers:
            record["errors"].append("unknown customer")

        if None in row or any(v is None for v in row.values()):
            record["errors"].append("malformed CSV row")

        validated.append(record)

    counts = Counter(r["transaction_id"] for r in validated)
    for record in validated:
        tid = record["transaction_id"]
        if tid is not None and counts[tid] > 1:
            record["errors"].append("duplicate transaction ID")

    return validated


def calculate_movements(transactions):
    groups = defaultdict(list)
    evidence = []

    for row in transactions:
        result = dict(row, previous_id=None, elapsed_hours=None,
                      distance_km=None, speed_kmh=None)
        evidence.append(result)

        if row["customer"] and "unknown customer" not in row["errors"]:
            groups[row["customer"]].append(result)

    for rows in groups.values():
        # An undated transaction prevents reliable predecessor selection.
        if any(row["timestamp"] is None for row in rows):
            continue

        rows.sort(key=lambda row: row["timestamp"])
        timestamps = Counter(row["timestamp"] for row in rows)

        for previous, current in zip(rows, rows[1:]):
            if any(timestamps[r["timestamp"]] > 1 for r in (previous, current)):
                continue

            current["previous_id"] = previous["transaction_id"]
            hours = (current["timestamp"] - previous["timestamp"]).total_seconds() / 3600
            current["elapsed_hours"] = hours

            coords = (previous["latitude"], previous["longitude"],
                      current["latitude"], current["longitude"])

            if None in coords or hours <= 0:
                continue

            if any("malformed CSV row" in r["errors"] for r in (previous, current)):
                continue

            distance = geodesic(coords[:2], coords[2:]).km
            current.update(distance_km=distance, speed_kmh=distance / hours)

    return evidence


def main():
    customers = load_csv(ROOT / "data/customers.csv")
    rows = load_csv(ROOT / "data/transactions.csv")
    known_customers = {r["Customer"] for r in customers}
    transactions = validate_transactions(rows, known_customers)

    print(f"Transactions inspected: {len(transactions)}")
    print(f"Transactions with errors: {sum(bool(r['errors']) for r in transactions)}")

    for row, record in zip(rows, transactions):
        if record["errors"]:
            print(f'#{row["#"]}: {"; ".join(record["errors"])}')


    movements = calculate_movements(transactions)
    print(f"Calculable movements: {sum(r['distance_km'] is not None for r in movements)}")

    print("\nPrevious -> Current | Hours | Distance (km) | Speed (km/h)")
    for row in movements:
        previous = row["previous_id"]
        current = row["transaction_id"]

        if previous is None:
            continue

        if row["distance_km"] is None:
            print(f"{previous} -> {current}: unavailable")
        else:
            print(f"{previous} -> {current}: {row['elapsed_hours']:.2f} h | "
                  f"{row['distance_km']:.2f} km | {row['speed_kmh']:.2f} km/h")


if __name__ == "__main__":
    main()
