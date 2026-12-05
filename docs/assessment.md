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
| Thao-Lan: temporal interleaving | Strong corroboration | #17, #18, #19, #8 and #20 interleave across two accounts within 19 minutes on the same device. |
| Thao-Lan: geographic proximity | Weak alone | #3, #5 and #8 are within 99 m, 164 m and 11.47 m of Lan's recorded cluster. |
| Thao-Lan: IP similarity | Weak | #8 and #17-20 share a /24 prefix; eight transactions share a broader /16 prefix. |
| Thao-Minh: exact IP | Weak | #4 and #15 share 173.166.164.121 but use different devices and recorded locations, 63h 44m apart. |
| Thao-Minh: IP similarity | Weak | #4, #6 and #15 share the broader 173.166.0.0/16 prefix. |

Thao and Lan likely experienced related unauthorized activity.
The timing, geographic proximity and IP similarity reinforce
the shared-device finding but are not necessarily independent
evidence.

Lan disputed only #20. The fraud verdicts for #17-19 are inferred
from the shared-device sequence, which suggests possible payment
testing. Her return to the usual device, earlier IP and coordinates
in #21, with an implied speed of 1,171 km/h from #20, provides
retrospective corroboration.

No direct Lan-Minh link is observed.

**Was Minh's card freeze justified?**

No, not on the supplied evidence alone. Before September 12,
Minh's four recorded transactions (#11-14) consistently used
his usual device, with plausible movement and a maximum implied
speed of 508 km/h. Flagging him for verification was reasonable,
but freezing his card appears disproportionate.

His reported work travel and company VPN use offer plausible
explanations for the location and IP observations. Specific
VPN attribution remains unverified.

Transaction #15 further supports usual-device consistency,
but may not have been available when the bank acted. The exact
freeze time and triggering rule are unknown.

**Recommended actions**

- Thao: secure account access, revoke suspicious sessions and
  confirm individual transactions, prioritizing #9.
- Lan: investigate #17-20 together, verify authorization and
  revoke suspicious sessions where identified.
- Minh: use step-up authentication and targeted review rather
  than continued blanket restriction; lift the freeze if
  verification succeeds.

Investigate the shared device before imposing restrictions.
Location anomalies may reflect spoofing, inaccurate telemetry
or different operators. IP similarities may reflect shared
infrastructure, VPNs or proxies. These hypotheses require
further verification.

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

## Part 2 - Think like a detection designer (25%)

### 1. Choose a rule

#### 1.1. Precision and recall

| Metric | Rule A | Rule B |
|---|---:|---:|
| Precision | 150/1,500 = 10% | 90/250 = 36% |
| Recall | 150/200 = 75% | 90/200 = 45% |
| Daily alerts | 1,500 | 250 |
| Review capacity used | 500% | 83.3% |

#### 1.2. Deployment decision

**Deploy Rule B for analyst review.**

A catches more confirmed fraud but generates five times the
available review capacity. Reviewing 300 of A's alerts at
random would uncover about 30 confirmed frauds, compared with
90 from B's 250 alerts. I would use the remaining capacity
to sample transactions flagged by A but not B.

#### 1.3. Missing information that could change my decision

- **Business context:** Does the client's industry and risk
  tolerance favor catching more fraud, minimizing disruption
  to legitimate customers, or balancing both?
- **Rule overlap:** How much additional fraud does A catch
  that B misses?
- **Alert ranking:** Can A's 300 highest-risk alerts outperform B?
- **Financial impact:** Which rule prevents greater losses
  relative to investigation costs and customer harm?
- **Alert volume:** Does B consistently stay within daily
  review capacity?

Neither would be preferable if both rules cost more than
they save or duplicate better existing controls.

#### 1.4. Limitations of customer-reported fraud

Lan disputed the VND 4.8 million Apple purchase but not the
three suspicious Steam purchases totaling VND 40,000. If
those smaller purchases were unauthorized, a rule detecting
them could be incorrectly penalized for false alarms.

Since B targets unusually large purchases, its higher measured
precision may partly reflect customers being more likely to
notice and report larger losses.

Unreported fraud can distort both precision and recall.
A transaction without a complaint is not necessarily legitimate.

### 2. Add a signal

#### 2.1. Proposed signal - Cross-account device reuse

Flag a transaction when the same device has previously been
used by another customer.

Rule A compares IP and GPS countries, while Rule B examines
changes in individual customer behavior. Neither explicitly
checks whether a device connects different customer accounts.

In Part 1, Thao and Lan shared a device nearly two weeks apart
and later used it within minutes of each other. I would retain
the time between observations rather than impose a fixed
lookback period unsupported by the available data.

#### 2.2. Implementation and results

The [Python function](../src/detection.py) checks each
transaction against earlier device history during chronological
replay. It returns matching transaction IDs, previous purchase
details, device familiarity and time gaps.

| Flagged ID | Previous device transaction | Time gap | Account switched |
|---:|---:|---|---|
| 17 | 2 | 13d 23h 51m | Yes |
| 18 | 17 | 2 min | No |
| 19 | 18 | 3 min | No |
| 8 | 19 | 6 min | Yes |
| 20 | 8 | 8 min | Yes |

The signal flags five of the 21 transactions, including #17
before Lan's disputed purchase. The switches between Lan and
Thao in #8 and #20 are particularly concerning.

These five alerts match five of my eight fraud verdicts in
Part 1, but this is not validated recall because those verdicts
are not confirmed fraud labels.

The replay assumes earlier recorded transactions were available
at detection time. The usual-device profile provides context
but does not determine whether the signal fires.

#### 2.3. When would it wrongly flag innocent customers?

Family members may share a tablet, employees may use a common
terminal, or a device may change ownership. Historical
associations may also become outdated.

Repeated alerts from legitimate device sharing could consume
analyst capacity. I would therefore use this signal for
investigation rather than automatic blocking and calibrate
the lookback period using broader historical data.

#### 2.4. How would a fraud ring adapt?

A fraud ring could change its device-use patterns, making
repeated device associations less visible.

This limits the reliability of device reuse as a standalone
signal. I would monitor its detection performance over time
and combine it with location and behavioral evidence rather
than rely on device identity alone.

## AI assistance

I used AI to help draft and refine the Python code, tests and
written analysis. I checked the source data and executed the
calculations and tests locally. I disagreed with enforcing
strict timestamp formatting because harmless differences in
representation should not discard otherwise valid evidence.
I also investigated the geographic proximity and temporal
interleaving between Thao's and Lan's transactions to strengthen
the connection analysis.
