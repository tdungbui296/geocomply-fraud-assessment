from datetime import timedelta

from src.investigation import (
    ROOT,
    load_csv,
    validate_transactions,
    valid_identity,
)


def valid_device_event(row):
    return (
        valid_identity(row)
        and row["device_id"] is not None
        and row["timestamp"] is not None
    )


def cross_account_device_reuse(current, history, lookback=None):
    """Find earlier use of the same device by other customers.

    Inputs are validated transaction records.
    Lookback is an optional positive timedelta.
    A flagged value of None means the signal is unavailable.
    """
    if lookback is not None and lookback <= timedelta(0):
        raise ValueError("Lookback must be positive")

    result = {
        "flagged": None,
        "matching_transaction_ids": [],
        "matching_customers": [],
        "minutes_since_last_match": None,
    }

    if not valid_device_event(current):
        return result

    matches = []

    for previous in history:
        if not valid_device_event(previous):
            continue

        if previous["device_id"] != current["device_id"]:
            continue

        if previous["customer"] == current["customer"]:
            continue

        elapsed = current["timestamp"] - previous["timestamp"]

        if elapsed <= timedelta(0):
            continue

        if lookback is not None and elapsed > lookback:
            continue

        matches.append(previous)

    matches.sort(key=lambda r: (r["timestamp"], r["transaction_id"]))

    result["flagged"] = bool(matches)

    if matches:
        result["matching_transaction_ids"] = [
            r["transaction_id"] for r in matches
        ]
        result["matching_customers"] = sorted({
            r["customer"] for r in matches
        })
        elapsed = current["timestamp"] - matches[-1]["timestamp"]
        result["minutes_since_last_match"] = elapsed.total_seconds() / 60

    return result


def main():
    customers = {
        r["Customer"]
        for r in load_csv(ROOT / "data/customers.csv")
    }

    transactions = validate_transactions(
        load_csv(ROOT / "data/transactions.csv"), customers
    )

    flagged = 0
    unavailable = 0

    for current in transactions:
        result = cross_account_device_reuse(current, transactions)

        if result["flagged"] is None:
            unavailable += 1

        elif result["flagged"]:
            flagged += 1
            print(
                f'#{current["transaction_id"]} | '
                f'{current["customer"]} | '
                f'Prior IDs: {result["matching_transaction_ids"]} | '
                f'Customers: {result["matching_customers"]} | '
                f'Recency: {result["minutes_since_last_match"]:.0f} min'
            )

    print(f"\nTransactions evaluated: {len(transactions)}")
    print(f"Flagged: {flagged}")
    print(f"Not flagged: {len(transactions) - flagged - unavailable}")
    print(f"Signal unavailable: {unavailable}")


if __name__ == "__main__":
    main()
