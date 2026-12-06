# Appendix - Part 1 transaction verdicts

I assessed each transaction using the supplied records, including later activity. These verdicts are investigative judgments, not confirmed fraud labels. Confidence describes the strength of my judgment, not a calculated fraud probability. For "Can't tell", it reflects my confidence that the evidence is insufficient or conflicting. Device IDs and recorded locations cannot establish who authorized a purchase.

Evidence:
- [E1: Transaction evidence](../outputs/transaction_evidence.csv)
- [E2: Shared identifiers](../outputs/shared_identifiers.csv)
- [N1: Investigation notes](../README.md#investigation-notes)
- [Customer records](../data/customers.csv)
- [Transaction records](../data/transactions.csv)

## Thao

| ID | Amount (VND) | Verdict | Confidence | Principal evidence | Next action |
|---:|---:|---|---|---|---|
| 1 | 1,000,000 | Legit | High | Usual device; recorded location in her home city. | No further restrictions based on this transaction. |
| 2 | 2,000,000 | Fraud | Medium | The same unfamiliar device appears later in #8 and Lan's disputed #20. That makes #2 suspicious in hindsight; authorization remains unverified (E2). | Ask Thao whether she authorized #2. Compare authentication records with #8 and #20. |
| 3 | 3,000,000 | Fraud | Medium | Recorded location within 99 m of Lan's later cluster. The unfamiliar device reappears in #10. Implied speed from #2 is 1,526 km/h, but speed cannot show which purchase was unauthorized (E1, N1). | Review #3 with #10. Check authorization and location accuracy. |
| 4 | 3,000,000 | Can't tell | Medium | Unfamiliar device. The IP matches Minh's #15, but the transactions use different devices and locations and are 63 hours 44 minutes apart. This is a weak link (E2, N1). | Ask Thao about #4 and check the session records and network context. |
| 5 | 3,000,000 | Can't tell | Medium | Recorded location within 164 m of Lan's later cluster; shares a /24 IP prefix with #2. There is no recurring device link (N1). | Compare device fingerprints and sessions. Ask Thao whether she authorized the purchase. |
| 6 | 3,200,000 | Can't tell | Medium | Unfamiliar device. The offshore coordinates are valid but unusual. The /16 IP-prefix match with #4 and #15 is weak evidence (N1). | Check the original location payload and ask Thao about the purchase. |
| 7 | 3,500,000 | Can't tell | Medium | Invalid latitude prevents movement calculations from #6 to #7 and from #7 to #8 (E1). | Retrieve the original location payload and ask Thao whether she authorized #7. |
| 8 | 2,000,000 | Fraud | High | Same device and /24 IP prefix as #17-20; within 11.47 m of their recorded coordinates. The purchase occurs between #19 and Lan's disputed #20 (E2, N1). | Prioritize the joint investigation of Thao and Lan. Check authorization and device activity before considering restrictions. |
| 9 | 5,000,000 | Can't tell | Medium | Unfamiliar device and implied speed of 1,092 km/h from #8. Yet the recorded location is within 88 m of #1. The IP is invalid (E1, N1). | Prioritize customer confirmation and obtain authentication or delivery records. Check the original IP and location data. |
| 10 | 2,500,000 | Fraud | Medium | Uses the same unfamiliar device as #3 and shares a /24 IP prefix with #2. The pattern suggests related activity; who made the purchase remains unknown (N1). | Review alongside #3, confirm authorization and compare device sessions with #2. |

## Minh

| ID | Amount (VND) | Verdict | Confidence | Principal evidence | Next action |
|---:|---:|---|---|---|---|
| 11 | 350,000 | Legit | High | Usual device; recorded location in his home city. | No further restrictions based on this transaction. |
| 12 | 1,800,000 | Legit | High | Usual device and plausible movement consistent with his reported work travel (E1). | No further restrictions based on this transaction. |
| 13 | 4,500,000 | Legit | Medium | Usual device and implied speed of 508 km/h, consistent with air travel. His company VPN could explain the same IP appearing across countries, but its use for this IP is unverified (E1). | Verify his travel and authentication records. Check the network behind the IP. |
| 14 | 600,000 | Legit | High | Same usual device, IP and recorded coordinates as #11. | No further restrictions based on this transaction. |
| 15 | 260,000 | Legit | Medium | Usual device and unchanged recorded coordinates from #14. The shared IP with Thao's #4 is weak evidence (E1, E2). | Confirm authorization and check the exact time of the September 12 card freeze. Do not maintain the freeze on the shared IP alone. |

## Lan

| ID | Amount (VND) | Verdict | Confidence | Principal evidence | Next action |
|---:|---:|---|---|---|---|
| 16 | 85,000 | Legit | High | Usual device; recorded location in her home city. | No further restrictions based on this transaction. |
| 17 | 10,000 | Fraud | Medium | First small Steam purchase in the supplied history. The unfamiliar device had already appeared in Thao's #2 and was later used for Lan's disputed #20 (E2). | Ask Lan about #17-19. Review their authentication and device sessions alongside #20. |
| 18 | 10,000 | Fraud | Medium | Another small Steam purchase two minutes after #17, using the same device, IP and coordinates. It forms part of the sequence leading up to disputed #20 (E2, N1). | Confirm authorization during the review of #17-19. |
| 19 | 20,000 | Fraud | Medium | Third small Steam purchase. Six minutes later, Thao's #8 uses the same device, followed by Lan's disputed #20 (E2, N1). | Compare the sessions for #19, #8 and #20. Ask Lan whether she authorized #19. |
| 20 | 4,800,000 | Fraud | High | Lan disputed this purchase. The unfamiliar device appears on both accounts, including Thao's #8 between Lan's purchases #19 and #20 (E2, N1). | Prioritize the dispute and check authentication records. Consider protective measures if the investigation confirms compromise. |
| 21 | 55,000 | Legit | High | Same usual device, IP and recorded coordinates as #16. The implied speed of 1,171 km/h from #20 adds to the suspicion of #20 in hindsight, though speed alone cannot identify which purchase was unauthorized (E1). | Consider the return to familiar activity when reviewing #20. No further restrictions based on #21 alone. |

## Verdict rationale

I use Fraud when the evidence favors unauthorized activity, Legit when it favors normal customer activity, and Can't tell when competing explanations remain unresolved. High confidence requires strong, consistent evidence. Medium indicates a material uncertainty. A familiar device supports legitimacy but cannot confirm authorization.

Thao reported unauthorized purchases without specifying which ones. Her complaint supports suspected account compromise, so I considered the evidence for each purchase separately. I favor Fraud for #3 and #10 because the unfamiliar device recurs and both have geographic or network links to suspicious activity. #5 lacks that device recurrence. Both verdicts remain provisional because there is no independent confirmation that this device was used for fraud. In #9, the unfamiliar device and extreme implied speed conflict with the recorded return to Thao's home area, and the malformed IP limits network analysis. I would investigate #9 before less urgent uncertain transactions.

The shared device provides strong evidence of an association between Thao and Lan. IP-prefix matches or geographic proximity alone are weaker. Minh reported work travel and company VPN use; neither establishes the origin of a particular IP. The bank froze his card on September 12, but did not specify the time, so I cannot tell whether #15 occurred before or after the freeze. I find the freeze unjustified on the supplied evidence. Check travel and authentication records before deciding whether to maintain it.

Implied speed comes from recorded locations and timestamps. It does not establish physical travel. Inaccurate location data, spoofing, shared infrastructure, VPNs and proxies are possible explanations that still need verification. I have not performed the recommended checks. Any account or device restriction requires review by an authorized analyst.
