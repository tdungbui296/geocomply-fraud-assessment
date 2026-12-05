import pytest
from datetime import timedelta

from src.investigation import validate_transactions, calculate_movements

BASE = {
    "#": "1", "Customer": "A", "Time (GMT+7)": "2025-01-15 10:00",
    "Amount (VND)": "500,000", "Vendor": "Shop", "Latitude": "0",
    "Longitude": "0", "IP address": "192.0.2.1", "Device ID": "device-a",
}


def validate(*changes):
    return validate_transactions([{**BASE, **c} for c in changes], {"A", "B"})


def movements(*changes):
    return {r["transaction_id"]: r for r in calculate_movements(validate(*changes))}


def test_valid_transaction():
    row = validate({"Time (GMT+7)": "2025-01-15 5:26"})[0]
    assert not row["errors"]
    assert row["timestamp"].utcoffset() == timedelta(hours=7)
    assert row["amount"] == 500000


@pytest.mark.parametrize("field,value", [
    ("Latitude", "91"), ("Longitude", "-181"),
    ("IP address", "256.0.0.1"), ("Time (GMT+7)", "2025-02-30 10:00"),
    ("Amount (VND)", "5,00"), ("Device ID", ""),
])
def test_invalid_field(field, value):
    assert validate({field: value})[0]["errors"] == [f"invalid {field}"]


def test_invalid_row_identity():
    assert "duplicate transaction ID" in validate({}, {})[0]["errors"]
    assert "unknown customer" in validate({"Customer": "C"})[0]["errors"]
    assert "malformed CSV row" in validate({None: ["extra"]})[0]["errors"]


def test_chronological_movement():
    result = movements(
        {"#": "2", "Time (GMT+7)": "2025-01-15 11:00", "Longitude": "1"},
        {}, {"#": "3", "Customer": "B"},
        {"#": "4", "Time (GMT+7)": "2025-01-15 12:00", "Longitude": "1"},
    )
    assert result[1]["previous_id"] is None
    assert result[2]["previous_id"] == 1
    assert result[2]["elapsed_hours"] == 1
    assert result[2]["distance_km"] == pytest.approx(111.31949, abs=0.0001)
    assert result[2]["speed_kmh"] == pytest.approx(111.31949, abs=0.0001)
    assert result[3]["previous_id"] is None
    assert result[4]["speed_kmh"] == 0


def test_invalid_coordinates_do_not_bridge():
    result = movements({},
        {"#": "2", "Time (GMT+7)": "2025-01-15 11:00", "Latitude": "91"},
        {"#": "3", "Time (GMT+7)": "2025-01-15 12:00"})
    for current, previous in ((2, 1), (3, 2)):
        assert result[current]["previous_id"] == previous
        assert result[current]["distance_km"] is None
        assert result[current]["speed_kmh"] is None


def test_invalid_ip_preserves_movement():
    result = movements({}, {"#": "2", "Time (GMT+7)": "2025-01-15 11:00",
                            "Longitude": "1", "IP address": "256.0.0.1"})[2]
    assert result["ip_address"] is None
    assert result["speed_kmh"] == pytest.approx(111.31949, abs=0.0001)
