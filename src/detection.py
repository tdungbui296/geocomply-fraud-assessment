from collections import defaultdict
from datetime import timedelta

from src.investigation import ROOT, load_csv, validate_transactions, valid_identity


def valid_device_event(row):
    return (valid_identity(row) and row["device_id"] is not None
            and row["timestamp"] is not None)


def latest_events(rows):
    if not rows:
        return []
    latest = max(r["timestamp"] for r in rows)
    return [r for r in rows if r["timestamp"] == latest]


def cross_account_device_reuse(current, history, lookback=None, usual_device=None):
    """Flag earlier device use by another customer; None means unavailable."""
    if lookback is not None and lookback <= timedelta(0):
        raise ValueError("Lookback must be positive")
    result = dict(flagged=None, current=current, device_id=current["device_id"],
                  usual_device_match=None, matching_transaction_ids=[],
                  latest_device_events=[], latest_cross_account_events=[],
                  account_switched=None, minutes_since_previous=None,
                  minutes_since_cross_account=None)
    if not valid_device_event(current):
        return result

    # Only earlier observations count, even if future records are supplied.
    earlier = []
    for row in history:
        if not valid_device_event(row) or row["device_id"] != current["device_id"]:
            continue
        gap = current["timestamp"] - row["timestamp"]
        if gap > timedelta(0) and (lookback is None or gap <= lookback):
            earlier.append(row)
    earlier.sort(key=lambda r: (r["timestamp"], r["transaction_id"]))
    matches = [r for r in earlier if r["customer"] != current["customer"]]
    previous, cross = latest_events(earlier), latest_events(matches)
    result.update(flagged=bool(matches), latest_device_events=previous,
                  latest_cross_account_events=cross,
                  usual_device_match=current["device_id"] == usual_device if usual_device else None,
                  matching_transaction_ids=[r["transaction_id"] for r in matches])
    for key, events in (("minutes_since_previous", previous),
                        ("minutes_since_cross_account", cross)):
        if events:
            result[key] = (current["timestamp"] - events[0]["timestamp"]).total_seconds() / 60
    customers = {r["customer"] for r in previous}
    if len(customers) == 1:
        result["account_switched"] = current["customer"] not in customers
    return result


def main():
    usual = {r["Customer"]: r["Usual device"] for r in load_csv(ROOT / "data/customers.csv")}
    rows = validate_transactions(load_csv(ROOT / "data/transactions.csv"), set(usual))
    rows.sort(key=lambda r: (r["timestamp"] is None, r["timestamp"]))
    history = defaultdict(list)
    flagged = unavailable = 0
    for current in rows:
        device = current["device_id"]
        result = cross_account_device_reuse(current, history[device],
                                           usual_device=usual.get(current["customer"]))
        if result["flagged"] is None:
            unavailable += 1
        elif result["flagged"]:
            flagged += 1
            print(f'\nAlert #{current["transaction_id"]} | {current["customer"]} | {result["device_id"]}')
            for label, events, gap in (
                ("Previous", result["latest_device_events"], result["minutes_since_previous"]),
                ("Cross-account", result["latest_cross_account_events"], result["minutes_since_cross_account"]),
            ):
                print(f'  {label}: {[r["transaction_id"] for r in events]} | {timedelta(minutes=gap)} earlier')
            print(f'  Earlier cross-account IDs: {result["matching_transaction_ids"]}')
            print(f'  Account switched: {result["account_switched"]}; usual device: {result["usual_device_match"]}')
        if valid_device_event(current):
            history[device].append(current)
    print(f"\nTransactions evaluated: {len(rows)}")
    print(f"Flagged: {flagged}")
    print(f"Not flagged: {len(rows) - flagged - unavailable}")
    print(f"Signal unavailable: {unavailable}")


if __name__ == "__main__":
    main()
