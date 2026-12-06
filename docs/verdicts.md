# Appendix — Part 1 transaction verdicts

**Evidence key:** R1 = `data/customers.csv`; R2 = `data/transactions.csv`; E1 = `outputs/transaction_evidence.csv`; E2 = `outputs/shared_identifiers.csv`. E1 uses the current transaction ID to identify its preceding movement. Confidence (High/Medium/Low) is qualitative confidence in the stated verdict, not a calibrated fraud probability. Fraud and legit are investigative judgments, not confirmed labels. The analysis is retrospective.

## Thao

| ID | Amount (VND) | Verdict | Confidence | Principal evidence and limitation |
|---:|---:|---|---|---|
| 1 | 1,000,000 | Legit | High | E1 #1: usual device; R1/R2: recorded home location, no conflicting signal. |
| 2 | 2,000,000 | Fraud | High | E2 device: same identifier as disputed #20 and #8; R1: unspecified unauthorized activity. Retrospective link; movement from #1 is plausible. |
| 3 | 3,000,000 | Fraud | Medium | E1 #3: 13,380.44 km in 8.77 h from #2 (1,526.29 km/h), non-usual device; R2: near Lan's recorded cluster. Speed cannot identify the fraudulent endpoint; proximity does not establish physical presence. |
| 4 | 3,000,000 | Can't tell | Medium | E1 #4: non-usual device; E2 IP: exact match to Minh #15, but different devices and times. Weak association, insufficient attribution. |
| 5 | 3,000,000 | Fraud | Low | E1 #5: non-usual device; R2: recorded coordinates about 164 m from Lan's cluster and same numerical /24 as #2. Multiple weak, potentially dependent associations favor fraud only tentatively. |
| 6 | 3,200,000 | Can't tell | Medium | E1 #6: non-usual device, 421.96 km/h from #5; R2: unusual offshore coordinates and broad IP-prefix similarity to #4/#15. Location reliability is uncertain; neither speed nor location establishes unauthorized use. |
| 7 | 3,500,000 | Can't tell | Medium | E1 #7/#8: invalid latitude prevents both adjacent distance/speed calculations. Non-usual device and R1 account-level report alone are insufficient. Excluding the malformed value does not change the verdict. |
| 8 | 2,000,000 | Fraud | High | E2 device and R2: same identifier as Lan #17–20; interleaved within 19 minutes, including disputed #20. E1 #8: non-usual device; incoming movement unavailable due to #7. |
| 9 | 5,000,000 | Can't tell | Medium | E1 #9: 1,092.36 km/h from #8, non-usual device and invalid IP. R2: home-location consistency is a competing but unreliable signal. Leans fraud; excluding the malformed IP does not change the verdict. |
| 10 | 2,500,000 | Fraud | Medium | R2: same non-usual device as #3 and same numerical /24 as #2/#5. E1 #10 confirms device deviation. Recurrence supports a suspicious pattern, not independent confirmation of #3. |

## Minh

| ID | Amount (VND) | Verdict | Confidence | Principal evidence and limitation |
|---:|---:|---|---|---|
| 11 | 350,000 | Legit | High | E1 #11: usual device; R1/R2: recorded home location and no conflicting signal. |
| 12 | 1,800,000 | Legit | High | E1 #12: usual device, 1,083.17 km in 11.92 h (90.90 km/h); R1: work travel explains the movement plausibly. |
| 13 | 4,500,000 | Legit | Medium | E1 #13: usual device, 5,289.90 km in 10.42 h (507.83 km/h); R1: work travel and company VPN; R2: same IP as #12. Consistent with air travel, not proof of travel or VPN use on this transaction. |
| 14 | 600,000 | Legit | High | E1 #14: usual device, plausible return movement (32.05 km/h); R2: same recorded home coordinates and IP as #11. |
| 15 | 260,000 | Legit | Medium | E1 #15: usual device, zero displacement from #14; E2 IP: exact match to Thao #4. R1: company VPN is a plausible alternative explanation; specific IP ownership/use is unverified. |

## Lan

| ID | Amount (VND) | Verdict | Confidence | Principal evidence and limitation |
|---:|---:|---|---|---|
| 16 | 85,000 | Legit | High | E1 #16: usual device; R1/R2: recorded home location and no conflicting signal. |
| 17 | 10,000 | Fraud | Medium | E1 #17: non-usual device; E2 device links to Thao and disputed #20; R2: first low-value Steam purchase in a short sequence consistent with payment testing. |
| 18 | 10,000 | Fraud | Medium | E1 #18: two minutes after #17, no displacement, non-usual device; E2 and R2: repeated purchase with same device/IP, linked to #20. Testing is a hypothesis. |
| 19 | 20,000 | Fraud | Medium | E1 #19: three minutes after #18, same recorded location, non-usual device; E2/R2: shared device and third small purchase before interleaved #8 and disputed #20. |
| 20 | 4,800,000 | Fraud | High | R1: explicitly disputed; E2/R2: same cross-account device, after three small purchases and #8's interleaved activity. Strongest transaction-specific evidence, not independently adjudicated fraud. |
| 21 | 55,000 | Legit | High | E1 #21: usual device and 1,170.55 km/h from #20; R2: same recorded home coordinates and IP as #16. Separate operators plausibly explain the inconsistency; speed alone cannot establish legitimacy. |
