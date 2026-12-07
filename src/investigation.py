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


def parse_amount(value):
    if not re.fullmatch(r"[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+", value):
        raise ValueError("Invalid amount format")
    return int(value.replace(",", ""))


def validate_transactions(rows, known_customers):
    # Source column, conversion, and any additional validity check.
    fields = {
        "transaction_id": ("#", int, lambda v: v > 0),
        "customer": ("Customer", str.strip, bool),
        "timestamp": ("Time (GMT+7)",
                      lambda v: datetime.strptime(v, "%Y-%m-%d %H:%M").replace(tzinfo=GMT7), None),
        "amount": ("Amount (VND)", parse_amount, lambda v: v > 0),
        "vendor": ("Vendor", str.strip, bool),
        "latitude": ("Latitude", float, lambda v: -90 <= v <= 90),
        "longitude": ("Longitude", float, lambda v: -180 <= v <= 180),
        "ip_address": ("IP address", ip_address, None),
        "device_id": ("Device ID", str.strip, bool),
    }
    validated = []
    for row in rows:
        record = {"errors": []}
        for key, (column, parser, check) in fields.items():
            try:
                value = parser(row.get(column) or "")
                if check is not None and not check(value):
                    raise ValueError("Invalid value")
                record[key] = value
            except (ValueError, TypeError):
                record[key] = None
                record["errors"].append(f"invalid {column}")
        if record["customer"] and record["customer"] not in known_customers:
            record["errors"].append("unknown customer")
        if None in row or None in row.values():
            record["errors"].append("malformed CSV row")
        validated.append(record)
    counts = Counter(r["transaction_id"] for r in validated)
    for r in validated:
        if r["transaction_id"] is not None and counts[r["transaction_id"]] > 1:
            r["errors"].append("duplicate transaction ID")
    return validated


def valid_identity(row):
    return not {"invalid #", "invalid Customer", "unknown customer",
                "duplicate transaction ID", "malformed CSV row"}.intersection(row["errors"])


def calculate_movements(transactions):
    evidence = [dict(r, previous_id=None, elapsed_hours=None, distance_km=None, speed_kmh=None,
                     movement_status="no predecessor" if valid_identity(r) else "invalid row identity")
                for r in transactions]
    groups = defaultdict(list)
    for r in evidence:
        if r["customer"] and "unknown customer" not in r["errors"]:
            groups[r["customer"]].append(r)
    for rows in groups.values():
        # Missing times make the customer's sequence uncertain.
        counts = Counter(r["timestamp"] for r in rows)
        if None in counts:
            for r in rows:
                r["movement_status"] = "chronology unavailable"
            continue
        rows.sort(key=lambda r: r["timestamp"])
        if counts[rows[0]["timestamp"]] > 1:
            rows[0]["movement_status"] = "chronology unavailable"
        for previous, current in zip(rows, rows[1:]):
            if counts[previous["timestamp"]] > 1 or counts[current["timestamp"]] > 1:
                current["movement_status"] = "chronology unavailable"
                continue
            if not (valid_identity(previous) and valid_identity(current)):
                current["movement_status"] = "invalid row identity"
                continue
            hours = (current["timestamp"] - previous["timestamp"]).total_seconds() / 3600
            current.update(previous_id=previous["transaction_id"], elapsed_hours=hours,
                           movement_status="invalid coordinates")
            start = (previous["latitude"], previous["longitude"])
            end = (current["latitude"], current["longitude"])
            if None not in start + end:
                distance = geodesic(start, end).km
                current.update(distance_km=distance, speed_kmh=distance / hours, movement_status="ok")
    return evidence


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields.split(), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    usual = {r["Customer"]: r["Usual device"] for r in load_csv(ROOT / "data/customers.csv")}
    source = load_csv(ROOT / "data/transactions.csv")
    transactions = validate_transactions(source, set(usual))
    evidence = calculate_movements(transactions)
    for raw, r in zip(source, evidence):
        expected = usual.get(r["customer"])
        r.update(transaction_id=raw.get("#"), timestamp=raw.get("Time (GMT+7)"),
                 validation_issues="; ".join(r["errors"]),
                 usual_device_match=str(r["device_id"] == expected).lower() if expected and r["device_id"] else "")
        for field in ("elapsed_hours", "distance_km", "speed_kmh"):
            if r[field] is not None:
                r[field] = f"{r[field]:.6f}"
    output = ROOT / "outputs"
    output.mkdir(exist_ok=True)
    write_csv(output / "transaction_evidence.csv", evidence,
              "transaction_id customer timestamp validation_issues usual_device_match "
              "previous_id elapsed_hours distance_km speed_kmh movement_status")
    print(f"Transactions inspected: {len(transactions)}")
    print(f"Transactions with errors: {sum(bool(r['errors']) for r in transactions)}")
    print(f"Calculable movements: {sum(r['distance_km'] is not None for r in evidence)}")


if __name__ == "__main__":
    main()
