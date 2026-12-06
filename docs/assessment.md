# Account takeover investigation

## Part 1 — Read the evidence (35%)

**Q1 — Verdicts.** See [Appendix: all 21 transaction verdicts](verdicts.md) for confidence and evidence. Classified values (VND; not confirmed losses): Thao — 12.50m fraud, 1.00m legit, 14.70m uncertain (28.20m observed); Minh — 7.51m legit; Lan — 4.84m fraud, 0.14m legit (4.98m observed).

Python evidence (E1) flags #7's latitude (−92.253425) and #9's IP (`156.33.341.9`). The former prevents movement calculations for #6→7 and #7→8; the latter prevents validated IP matching but preserves #8→9 movement (1,092.36 km/h). Both remain uncertain when the malformed fields are excluded; neither error is treated as fraud evidence. #6's offshore point is valid but unusual. Location anomalies may reflect separate operators, spoofing or unreliable telemetry; implied speed cannot identify the fraudulent endpoint.

**Q2 — Connections.** The SQL/Python relationship output (E2) supports the following ranking:

| Link | Strength and rationale |
|---|---|
| Thao–Lan: device `A8:20:66:58:8D:41` (#2, #8, #17–20) | **Strong.** Five transactions interleave across two accounts within 19 minutes; #20 is disputed. The 40,000 VND Steam sequence precedes a 4.8m VND purchase, consistent with payment testing, not proof of it. |
| Thao–Lan: recorded DC cluster and `156.33` IP-prefix similarity | **Weak individually.** Corroborative, but neither establishes physical co-location or common network ownership. |
| Thao–Minh: exact IP `173.166.164.121` (#4, #15) and broader `173.166` similarity | **Weak.** Different devices, recorded locations and times (63 h 44 min apart for exact match); shared infrastructure or VPN could explain it. |

No direct Lan–Minh identifier link was found. Thao and Lan likely share coordinated unauthorized activity; the evidence does not establish a single operator or implicate Minh.

**Minh's freeze:** Not justified on supplied evidence alone. Flagging for verification was reasonable, but E1 shows consistent usual-device use (5/5) and plausible movement (maximum 507.83 km/h), consistent with reported work travel. The exact IP match is weak; the specific VPN endpoint is unverified. The freeze time is unknown, so #15 (23:50 on Sep 12) may not have been available at decision time. Prefer step-up authentication or manual review; likely false positive, not proven.

**Q3 — Code evidence.** `src/investigation.py` and `sql/shared_devices.sql` produce E1 (`outputs/transaction_evidence.csv`) and E2 (`outputs/shared_identifiers.csv`). The run inspected 21 records, flagged two and calculated 16 of 18 consecutive movements. Eleven tests passed. Appendix references use these outputs and the source records; no verdict is assigned by the code.
