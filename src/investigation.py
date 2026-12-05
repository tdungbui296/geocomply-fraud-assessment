import csv
import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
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
    return datetime.strptime(value, "%Y-%m-%d %H:%M").replace(tzinfo=GMT7)


def parse_coordinate(value, limit):
    number = float(value)
    if not -limit <= number <= limit:
        raise ValueError("Coordinate outside valid range")
    return number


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
    for r in validated:
        if r["transaction_id"] is not None and counts[r["transaction_id"]] > 1:
            r["errors"].append("duplicate transaction ID")
    return validated


def valid_identity(row):
    return not {"invalid #", "invalid Customer", "unknown customer",
                "duplicate transaction ID", "malformed CSV row"}.intersection(row["errors"])


def calculate_movements(transactions):
    groups = defaultdict(list)
    evidence = [dict(r, previous_id=None, elapsed_hours=None, distance_km=None,
                     speed_kmh=None, movement_status="no predecessor") for r in transactions]
    for r in evidence:
        if r["customer"] and "unknown customer" not in r["errors"]:
            groups[r["customer"]].append(r)
        if not valid_identity(r):
            r["movement_status"] = "invalid row identity"
    for rows in groups.values():
        # An undated record could fall anywhere in this customer's sequence.
        if any(r["timestamp"] is None for r in rows):
            for r in rows:
                r["movement_status"] = "chronology unavailable"
            continue
        rows.sort(key=lambda r: r["timestamp"])
        counts = Counter(r["timestamp"] for r in rows)
        if counts[rows[0]["timestamp"]] > 1:
            rows[0]["movement_status"] = "chronology unavailable"
        for previous, current in zip(rows, rows[1:]):
            if any(counts[r["timestamp"]] > 1 for r in (previous, current)):
                current["movement_status"] = "chronology unavailable"
            elif not (valid_identity(previous) and valid_identity(current)):
                current["movement_status"] = "invalid row identity"
            else:
                hours = (current["timestamp"] - previous["timestamp"]).total_seconds() / 3600
                current.update(previous_id=previous["transaction_id"], elapsed_hours=hours)
                coords = (previous["latitude"], previous["longitude"],
                          current["latitude"], current["longitude"])
                current["movement_status"] = "invalid coordinates"
                if None not in coords:
                    distance = geodesic(coords[:2], coords[2:]).km
                    current.update(distance_km=distance, speed_kmh=distance / hours,
                                   movement_status="ok")
    return evidence


def find_shared_identifiers(transactions):
    rows = [r for r in transactions if valid_identity(r)]
    query = (ROOT / "sql/shared_devices.sql").read_text(encoding="utf-8-sig")
    with closing(sqlite3.connect(":memory:")) as conn:
        conn.execute("CREATE TABLE transactions (customer TEXT, device_id TEXT)")
        conn.executemany("INSERT INTO transactions VALUES (?, ?)",
                         [(r["customer"], r["device_id"]) for r in rows])
        devices = [r[0] for r in conn.execute(query)]
    groups = {("device", d): [r for r in rows if r["device_id"] == d] for d in devices}
    for r in rows:
        if r["ip_address"] is not None:
            groups.setdefault(("ip", str(r["ip_address"])), []).append(r)
    links = []
    for (kind, value), members in sorted(groups.items()):
        customers = sorted({r["customer"] for r in members})
        if len(customers) > 1:
            ids = sorted(r["transaction_id"] for r in members)
            links.append(dict(kind=kind, value=value, customers="; ".join(customers),
                              transaction_ids="; ".join(map(str, ids))))
    return links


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
    links = find_shared_identifiers(transactions)
    for raw, r in zip(source, evidence):
        expected = usual.get(r["customer"])
        match = str(r["device_id"] == expected).lower() if expected and r["device_id"] else ""
        r.update(transaction_id=raw.get("#"), timestamp=raw.get("Time (GMT+7)"),
                 validation_issues="; ".join(r["errors"]), usual_device_match=match)
        for field in ("elapsed_hours", "distance_km", "speed_kmh"):
            if r[field] is not None:
                r[field] = f"{r[field]:.6f}"
    output = ROOT / "outputs"
    output.mkdir(exist_ok=True)
    write_csv(output / "transaction_evidence.csv", evidence,
              "transaction_id customer timestamp validation_issues usual_device_match "
              "previous_id elapsed_hours distance_km speed_kmh movement_status")
    write_csv(output / "shared_identifiers.csv", links, "kind value customers transaction_ids")
    print(f"Transactions inspected: {len(transactions)}")
    print(f"Transactions with errors: {sum(bool(r['errors']) for r in transactions)}")
    print(f"Calculable movements: {sum(r['distance_km'] is not None for r in evidence)}")
    print(f"Shared identifiers: {len(links)}")


if __name__ == "__main__":
    main()
