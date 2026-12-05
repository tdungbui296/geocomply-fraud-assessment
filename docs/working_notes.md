# Investigation notes

## Source verification

- 3 customers and 21 transactions with unique IDs.
- Restored the PDF timestamp format without changing recorded times.
- All timestamps use GMT+7.

## Data quality

- #7: latitude -92.253425 falls outside [-90, 90].
- #9: ipaddress rejects 156.33.341.9 as an invalid IPv4 address.
- #6: offshore coordinates are unusual but valid.
- Both MAC-style and UUID-style device identifiers are present.

Malformed values are retained in the source CSV.

## Assumptions

- Amounts represent purchases.
- Transaction history may be incomplete.
- Recorded coordinates do not prove physical presence.
- Customer reports do not establish complete fraud labels.

## Geographic proximity

Lan's #17-20 share identical recorded coordinates.

| Pair | Distance (m) |
|---|---:|
| #3 - #17 | 98.97 |
| #5 - #17 | 164.13 |
| #8 - #17 | 11.47 |
| #1 - #9 | 87.93 |

Reproduce using Python from the repository root:

    from src.investigation import load_csv
    from geopy.distance import geodesic

    rows = {int(r["#"]): r for r in load_csv("data/transactions.csv")}

    def coords(tid):
        r = rows[tid]
        return float(r["Latitude"]), float(r["Longitude"])

    for a, b in [(3, 17), (5, 17), (8, 17), (1, 9)]:
        print(a, b, round(geodesic(coords(a), coords(b)).meters, 2))

## IP relationships

| Numerical prefix | Transactions |
|---|---|
| 156.33.241.0/24 | 2, 5, 10 |
| 156.33.242.0/24 | 8, 17-20 |
| 156.33.0.0/16 | 2, 5, 8, 10, 17-20 |
| 173.166.164.0/24 | 4, 15 |
| 173.166.0.0/16 | 4, 6, 15 |

Reproduce using Python:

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

Prefix similarity does not establish network ownership or VPN use.
The malformed IP in #9 is excluded.

## Shared-device activity

Device A8:20:66:58:8D:41 appears in Thao's #2 on Sep 5
and in the following sequence on Sep 19:

| Time (GMT+7) | ID | Customer | Vendor | Amount (VND) |
|---|---:|---|---|---:|
| 20:31 | 17 | Lan | Steam | 10,000 |
| 20:33 | 18 | Lan | Steam | 10,000 |
| 20:36 | 19 | Lan | Steam | 20,000 |
| 20:42 | 8 | Thao | Lazada | 2,000,000 |
| 20:50 | 20 | Lan | Apple | 4,800,000 |

Five transactions across two accounts in 19 minutes.
The exact device match, nearby coordinates and shared /24
prefix support coordinated activity. Lan disputed #20.

The small Steam purchases suggest possible payment testing.

Thao's #3 and #10 also share an unfamiliar device,
BC:3D:85:22:19:BC.

## Movement observations

| Pair | Distance (km) | Speed (km/h) |
|---|---:|---:|
| 2 - 3 | 13380.44 | 1526.29 |
| 8 - 9 | 14491.98 | 1092.36 |
| 20 - 21 | 13363.80 | 1170.55 |

High implied speed cannot identify the unauthorized endpoint.

Lan's #21 returns to her usual device, earlier coordinates
and IP, retrospectively strengthening suspicion of #20.

Minh uses his usual device throughout. His maximum implied
speed is 507.83 km/h.
