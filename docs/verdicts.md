# Appendix - Part 1 transaction verdicts

Verdicts are investigative judgments, not confirmed fraud labels.
Confidence reflects the strength of evidence supporting the judgment.

Evidence:
- [E1: Transaction evidence](../outputs/transaction_evidence.csv)
- [E2: Shared identifiers](../outputs/shared_identifiers.csv)
- [N1: Investigation notes](working_notes.md)
- [Customer records](../data/customers.csv)
- [Transaction records](../data/transactions.csv)

## Thao

| ID | Amount (VND) | Verdict | Confidence | Principal evidence |
|---:|---:|---|---|---|
| 1 | 1,000,000 | Legit | High | Usual device and recorded home-city location. |
| 2 | 2,000,000 | Fraud | Medium | Same unfamiliar device later used in #8 and Lan's disputed #20 (E2). The link is retrospective. |
| 3 | 3,000,000 | Fraud | Medium | Recorded location within 99 m of Lan's suspicious cluster, recurring unfamiliar device shared with #10, and 1,526 km/h from #2 (E1, N1). |
| 4 | 3,000,000 | Can't tell | Medium | Unfamiliar device and exact IP match with Minh's #15, but different devices, locations and times. Investigate shared infrastructure or VPN/proxy use (E2). |
| 5 | 3,000,000 | Can't tell | Medium | Within 164 m of Lan's cluster and shares a /24 prefix with #2, but lacks a recurring device link. Compare device fingerprints and session records (N1). |
| 6 | 3,200,000 | Can't tell | Medium | Unfamiliar device, unusual offshore coordinates and weak IP-prefix similarity to #4 and #15. Inspect location accuracy and possible spoofing (N1). |
| 7 | 3,500,000 | Can't tell | Medium | Invalid latitude prevents adjacent movement calculations. Retrieve the original location payload and verify customer authorization (E1). |
| 8 | 2,000,000 | Fraud | High | Same device and /24 prefix as #17-20, only 11.47 m from their recorded coordinates, between #19 and disputed #20 (E2, N1). |
| 9 | 5,000,000 | Can't tell | Medium | Unfamiliar device and 1,092 km/h from #8, but within 88 m of #1's recorded location. Invalid IP. Prioritize authorization, location integrity and original IP checks (E1, N1). |
| 10 | 2,500,000 | Fraud | Medium | Reuses #3's unfamiliar device and shares a /24 prefix with #2, connecting two suspicious activity patterns (N1). |

## Minh

| ID | Amount (VND) | Verdict | Confidence | Principal evidence |
|---:|---:|---|---|---|
| 11 | 350,000 | Legit | High | Usual device and recorded home-city location. |
| 12 | 1,800,000 | Legit | High | Usual device and plausible movement consistent with reported work travel (E1). |
| 13 | 4,500,000 | Legit | Medium | Usual device and plausible air-travel speed of 508 km/h. Repeated IP across countries may reflect VPN use, but this is unverified (E1). |
| 14 | 600,000 | Legit | High | Same usual device, IP and recorded coordinates as #11. |
| 15 | 260,000 | Legit | Medium | Usual device and unchanged coordinates from #14. The IP match with Thao's #4 is weak evidence (E1, E2). |

## Lan

| ID | Amount (VND) | Verdict | Confidence | Principal evidence |
|---:|---:|---|---|---|
| 16 | 85,000 | Legit | High | Usual device and recorded home-city location. |
| 17 | 10,000 | Fraud | Medium | First small Steam purchase using the unfamiliar device later associated with disputed #20 (E2). |
| 18 | 10,000 | Fraud | Medium | Repeated small purchase two minutes after #17 using the same device, IP and coordinates. |
| 19 | 20,000 | Fraud | Medium | Third small purchase before Thao's #8 and disputed #20, all using the same device (N1). |
| 20 | 4,800,000 | Fraud | High | Explicitly disputed and linked to Thao through interleaved shared-device activity (E2, N1). |
| 21 | 55,000 | Legit | High | Returns to the same usual device, IP and recorded coordinates as #16. The 1,171 km/h movement from #20 retrospectively strengthens suspicion of #20 (E1). |

## Verdict rationale

Fraud requires persuasive evidence of unauthorized activity.
Legit indicates consistency with known customer behavior.
Can't tell reflects insufficient or conflicting evidence.

Thao's complaint supports account-level compromise, not fraud
attribution for every transaction. The recurring device in
#3 and #10 strengthens their separate geographic and network
links to suspected activity. #5 lacks that recurrence.

Unlike #4, #6 and #7, #9 has both significant movement
inconsistency and geographic consistency with earlier likely
legitimate activity. It warrants priority investigation.

High implied speed cannot identify the unauthorized endpoint.
Location anomalies may reflect spoofing, inaccurate telemetry
or different operators. IP similarities may reflect shared
infrastructure, VPNs or proxies. These remain unverified hypotheses.
