# GeoComply fraud investigation assessment

This assessment investigates 21 fictional transactions across three customer accounts, evaluates two fraud detection rules and designs an AI assistant for disputed transactions. Parts 1 and 2 use Python and SQLite. Part 3 is a design proposal; it does not require a running agent or API key.

## Start here

- [Assessment](docs/assessment.md): answers to all three parts.
- [Transaction verdicts](docs/verdicts.md): evidence, confidence and suggested analyst actions for all 21 transactions.
- [Investigation workflow](docs/investigation-workflow.svg): agent flow used in Part 3.

## Run the code

From the repository root, using PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

python src/investigation.py
python -m src.detection
python -m pytest -q
```

The development environment used Python 3.14.6. Dependencies are listed in `requirements.txt`. The investigation reads the supplied CSV files; no external service is needed.

| File | Purpose |
|---|---|
| `data/customers.csv`, `data/transactions.csv` | Source records copied from the assignment |
| `src/investigation.py` | Field validation, distance and implied speed, shared identifier evidence |
| `sql/shared_devices.sql` | SQLite query for devices used across accounts |
| `src/detection.py` | Cross-account device reuse signal and chronological replay |
| `outputs/transaction_evidence.csv` | Transaction-level validation and movement evidence |
| `outputs/shared_identifiers.csv` | Shared device and IP records |
| `tests/test_investigation.py` | Investigation and data-quality tests |

The Part 1 test suite previously passed 11 tests. Part 2 flagged five of the 21 supplied transactions during replay. This is an illustration of the signal, not an independent estimate of its detection accuracy. The Part 3 evaluation cases are proposed tests, not executed tests.

## Investigation notes

### Source checks and assumptions

The source contains three customers and 21 transactions with unique IDs. I restored the PDF timestamp format without changing the recorded times. All timestamps use GMT+7, regardless of the recorded transaction location.

| Record | Data-quality observation |
|---|---|
| #7 | Latitude `-92.253425` is outside the valid range of -90 to 90. |
| #9 | `ipaddress` rejects `156.33.341.9` as an invalid IPv4 address. |
| #6 | The offshore coordinates are unusual but valid. |
| Device identifiers | Both MAC-style and UUID-style identifiers occur in the source. |

Malformed values remain in the source CSV. I treat amounts as purchases and assume the supplied transaction history may be incomplete. Coordinates record a location but do not prove physical presence. Customer reports do not provide complete fraud labels.

### Geographic proximity

Lan's #17-20 have identical recorded coordinates. The following distances support the comparisons in the assessment and verdict appendix.

| Pair | Geodesic distance (m) |
|---|---:|
| #3 - #17 | 98.97 |
| #5 - #17 | 164.13 |
| #8 - #17 | 11.47 |
| #1 - #9 | 87.93 |

Run from the repository root with the virtual environment activated:

```powershell
@'
from src.investigation import load_csv
from geopy.distance import geodesic

rows = {int(r["#"]): r for r in load_csv("data/transactions.csv")}

def coords(tid):
    r = rows[tid]
    return float(r["Latitude"]), float(r["Longitude"])

for a, b in [(3, 17), (5, 17), (8, 17), (1, 9)]:
    print(a, b, round(geodesic(coords(a), coords(b)).meters, 2))
'@ | python -
```

Nearby coordinates support an association, but they do not identify the person making a purchase.

### IP relationships

| Numerical prefix | Transactions |
|---|---|
| 156.33.241.0/24 | 2, 5, 10 |
| 156.33.242.0/24 | 8, 17-20 |
| 156.33.0.0/16 | 2, 5, 8, 10, 17-20 |
| 173.166.164.0/24 | 4, 15 |
| 173.166.0.0/16 | 4, 6, 15 |

Reproduce the prefix groups using Python's standard library:

```powershell
@'
from collections import defaultdict
from ipaddress import ip_address, ip_network
from src.investigation import load_csv

for length in (24, 16):
    groups = defaultdict(list)
    for r in load_csv("data/transactions.csv"):
        try:
            ip = ip_address(r["IP address"])
        except ValueError:
            continue
        if ip.version == 4:
            groups[ip_network(f"{ip}/{length}", strict=False)].append(r["#"])

    for network, ids in sorted(groups.items()):
        if len(ids) > 1:
            print(network, ids)
'@ | python -
```

The snippet lists all repeated prefixes; the table selects those relevant to the investigation. It excludes #9's malformed IP. A matching numerical prefix does not establish network ownership, IP reputation or VPN use.

### Shared-device activity

Device `A8:20:66:58:8D:41` appears in Thao's #2 on September 5 and in the following sequence on September 19:

| Time (GMT+7) | ID | Customer | Vendor | Amount (VND) |
|---|---:|---|---|---:|
| 20:31 | 17 | Lan | Steam | 10,000 |
| 20:33 | 18 | Lan | Steam | 10,000 |
| 20:36 | 19 | Lan | Steam | 20,000 |
| 20:42 | 8 | Thao | Lazada | 2,000,000 |
| 20:50 | 20 | Lan | Apple | 4,800,000 |

The device appears on both accounts within a 19-minute window. The exact device match, nearby coordinates and common /24 prefix support suspected coordinated activity. Lan disputed #20; the smaller Steam purchases may represent payment testing, but their authorization remains unverified. Thao's #3 and #10 also share the unfamiliar device `BC:3D:85:22:19:BC`.

### Movement observations

Selected results from [transaction evidence](outputs/transaction_evidence.csv):

| Pair | Distance (km) | Implied speed (km/h) |
|---|---:|---:|
| 2 - 3 | 13380.44 | 1526.29 |
| 8 - 9 | 14491.98 | 1092.36 |
| 20 - 21 | 13363.80 | 1170.55 |

An extreme implied speed cannot establish which endpoint, if either, was unauthorized. Lan's #21 returns to her usual device, earlier coordinates and IP. That strengthens suspicion of #20 in hindsight. Minh uses his usual device throughout, with a maximum implied speed of 507.83 km/h.

For the resulting judgments and proposed follow-up actions, see the [verdict appendix](docs/verdicts.md). The [assessment](docs/assessment.md) also explains the detection decision, its limitations and how the proposed agent would handle missing or conflicting evidence.
