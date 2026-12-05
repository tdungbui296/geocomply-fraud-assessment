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
