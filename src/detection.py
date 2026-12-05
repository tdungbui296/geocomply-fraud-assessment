from collections import defaultdict
from datetime import timedelta

from src.investigation import (
    ROOT, load_csv, validate_transactions, valid_identity,
)


def valid_device_event(row):
    return (
        valid_identity(row)
        and row["device_id"] is not None
        and row["timestamp"] is not None
    )


def latest_events(rows):
    if not rows:
        return []
    latest = max(r["timestamp"] for r in rows)
    return [r for r in rows if r["timestamp"] == latest]


def cross_account_device_reuse(
    current, history, lookback=None, usual_device=None
):
    """Detect cross-account device reuse using strictly earlier events.

    None lookback uses all supplied history.
    flagged=None means the signal is unavailable.
    """
    if lookback is not None and lookback <= timedelta(0):
        raise ValueError("Lookback must be positive")

    result = {
        "flagged": None,
        "current": current,
        "device_id": current["device_id"],
        "usual_device_match": None,
        "matching_transaction_ids": [],
        "latest_device_events": [],
        "latest_cross_account_events": [],
        "account_switched": None,
        "minutes_since_previous": None,
        "minutes_since_cross_account": None,
    }

    if not valid_device_event(current):
        return result

    earlier = []
    for row in history:
        if not valid_device_event(row) or row["device_id"] != current["device_id"]:
            continue
        elapsed = current["timestamp"] - row["timestamp"]
        if elapsed > timedelta(0) and (lookback is None or elapsed <= lookback):
            earlier.append(row)

    earlier.sort(key=lambda r: (r["timestamp"], r["transaction_id"]))
    matches = [r for r in earlier if r["customer"] != current["customer"]]
    previous = latest_events(earlier)
    cross_account = latest_events(matches)

    result.update(
        flagged=bool(matches),
        usual_device_match=current["device_id"] == usual_device if usual_device else None,
        matching_transaction_ids=[r["transaction_id"] for r in matches],
        latest_device_events=previous,
        latest_cross_account_events=cross_account,
    )

    if previous:
        customers = {r["customer"] for r in previous}
        if len(customers) == 1:
            result["account_switched"] = current["customer"] not in customers
        result["minutes_since_previous"] = (
            current["timestamp"] - previous[0]["timestamp"]
        ).total_seconds() / 60

    if cross_account:
        result["minutes_since_cross_account"] = (
            current["timestamp"] - cross_account[0]["timestamp"]
        ).total_seconds() / 60

    return result


def format_gap(minutes):
    if minutes is None:
        return "Unknown"

    days, remainder = divmod(int(minutes), 1440)
    hours, mins = divmod(remainder, 60)

    if days or hours:
        return " ".join(
            f"{value}{unit}"
            for value, unit in ((days, "d"), (hours, "h"), (mins, "m"))
            if value
        )
    return f"{mins} min"


def describe_event(row):
    amount = f'{row["amount"]:,} VND' if row["amount"] is not None else "Unknown amount"
    return (
        f'#{row["transaction_id"]} | {row["customer"]} | '
        f'{row["timestamp"]:%Y-%m-%d %H:%M} | '
        f'{row["vendor"] or "Unknown vendor"} | {amount}'
    )


def print_alert(result):
    familiarity = {True: "usual", False: "unfamiliar", None: "unknown"}
    switched = {True: "Yes", False: "No", None: "Unknown"}
    previous = result["latest_device_events"]
    cross = result["latest_cross_account_events"]
    previous_ids = {r["transaction_id"] for r in previous}
    cross_ids = {r["transaction_id"] for r in cross}

    print("\nALERT: Cross-account device reuse")
    print(f'  Current: {describe_event(result["current"])}')
    print(f'  Device: {result["device_id"]} ({familiarity[result["usual_device_match"]]})')

    for row in previous:
        label = "Previous (cross-account)" if row["transaction_id"] in cross_ids else "Previous"
        print(f"  {label}: {describe_event(row)}")

    for row in cross:
        if row["transaction_id"] not in previous_ids:
            print(f"  Latest cross-account match: {describe_event(row)}")

    print(f'  Account switched: {switched[result["account_switched"]]}')
    gap = format_gap(result["minutes_since_previous"])
    cross_gap = format_gap(result["minutes_since_cross_account"])

    if result["minutes_since_previous"] == result["minutes_since_cross_account"]:
        print(f"  Previous and cross-account gap: {gap}")
    else:
        print(f"  Previous transaction gap: {gap}")
        print(f"  Cross-account gap: {cross_gap}")

    print(f'  Historical cross-account IDs: {result["matching_transaction_ids"]}')


def main():
    usual = {r["Customer"]: r["Usual device"]
             for r in load_csv(ROOT / "data/customers.csv")}
    transactions = validate_transactions(
        load_csv(ROOT / "data/transactions.csv"), set(usual)
    )
    transactions.sort(key=lambda r: (r["timestamp"] is None, r["timestamp"]))

    history = defaultdict(list)
    flagged = unavailable = 0

    for current in transactions:
        device = current["device_id"]
        result = cross_account_device_reuse(
            current, history[device], usual_device=usual.get(current["customer"])
        )

        if result["flagged"] is None:
            unavailable += 1
        elif result["flagged"]:
            flagged += 1
            print_alert(result)

        if valid_device_event(current):
            history[device].append(current)

    print(f"\nTransactions evaluated: {len(transactions)}")
    print(f"Flagged: {flagged}")
    print(f"Not flagged: {len(transactions) - flagged - unavailable}")
    print(f"Signal unavailable: {unavailable}")


if __name__ == "__main__":
    main()
