# Account Takeover Investigation

## Part 1 - Read the evidence (35%)

### 1. Verdicts

See the [transaction verdict appendix](verdicts.md) for all 21
verdicts, confidence levels and supporting evidence.

| Customer | Fraud | Legit | Can't tell |
|---|---:|---:|---:|
| Thao | 4 | 1 | 5 |
| Minh | 0 | 5 | 0 |
| Lan | 4 | 2 | 0 |

**Data errors and verdict impact**

- #7: latitude -92.253425 is outside valid bounds. Distance
  and speed cannot be calculated for #6 to #7 or #7 to #8.
  Excluding this value leaves #7 uncertain and does not
  change #6 or #8's verdicts.
- #9: 156.33.341.9 is an invalid IPv4 address. IP matching
  is unavailable, but movement can still be calculated.
  The verdict remains uncertain.

Neither error is itself evidence of fraud. The offshore
coordinates in #6 are unusual but valid.

### 2. Connections

| Link | Strength | Evidence |
|---|---|---|
| Thao-Lan: shared device | Strong | Six transactions share A8:20:66:58:8D:41, including disputed #20. |
| Thao-Lan: temporal interleaving | Strong | #17, #18, #19, #8 and #20 interleave across two accounts within 19 minutes on the same device. |
| Thao-Lan: geographic proximity | Weak alone | #3, #5 and #8 are within 99 m, 164 m and 11.47 m of Lan's recorded cluster. |
| Thao-Lan: IP similarity | Weak | #8 and #17-20 share a /24 prefix; eight transactions share a broader /16 prefix. |
| Thao-Minh: exact IP | Weak | #4 and #15 share 173.166.164.121 but use different devices and recorded locations, 63h 44m apart. |
| Thao-Minh: IP similarity | Weak | #4, #6 and #15 share the broader 173.166.0.0/16 prefix. |

Thao and Lan likely experienced related unauthorized activity.
The three small Steam purchases suggest possible payment testing.
Lan's return to her usual device, earlier IP and coordinates in
#21 retrospectively strengthens suspicion of #20. The implied
speed between them is 1,171 km/h.

There is no observed direct link between Lan and Minh.

**Was Minh's card freeze justified?**

No, not on the supplied evidence alone. All five transactions
use his usual device, and his maximum implied speed of 508 km/h
is consistent with plausible work travel. His reported company
VPN use provides a possible explanation for the IP observations,
but the specific IP addresses are unverified.

The freeze time is unknown, so #15 may not have been available
when the bank made its decision. Additional evidence could
change this assessment.

**Recommended actions**

- Thao: secure account access, revoke suspicious sessions
  and confirm individual transactions, prioritizing #9.
- Lan: investigate #17-20 together, verify authorization
  and secure compromised access.
- Minh: verify travel and VPN context through targeted review
  or step-up authentication; lift the freeze if verification succeeds.

Investigate the shared device before imposing device restrictions.
Location anomalies may reflect spoofing, inaccurate telemetry
or different operators. IP similarities may reflect shared
infrastructure, VPNs or proxies. These remain unverified hypotheses.

### 3. Code it

The [Python script](../src/investigation.py) validates source
fields and calculates WGS84 geodesic distance and implied speed
between consecutive transactions for each customer.

The [SQL query](../sql/shared_devices.sql) uses SQLite to identify
devices associated with multiple customers.

Results:

- 21 transactions inspected; 2 contain invalid values.
- 16 of 18 consecutive movements are calculable.
- 1 cross-customer shared device and 1 exact shared IP.
- 11 pytest cases passed.

Supporting outputs:
[transaction evidence](../outputs/transaction_evidence.csv),
[shared identifiers](../outputs/shared_identifiers.csv)
and [investigation notes](working_notes.md).

## AI assistance

I used AI to help draft and refine the Python code, tests and
written analysis. I checked the source data and executed the
calculations and tests locally. I disagreed with enforcing
strict timestamp formatting because harmless differences in
representation should not discard otherwise valid evidence.
I also investigated the geographic proximity and temporal
interleaving between Thao's and Lan's transactions to strengthen
the connection analysis.
