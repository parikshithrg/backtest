# Corporate-action accounting contract - version 1

23 November 2026. Scope: daily, fully paid, long cash equities and separately identified entitlement securities. This is a strict prototype contract and tested accounting component, not a trading strategy, complete portfolio simulator or validated historical replay.

## Separate three things

1. **Raw execution prices:** exchange OHLC at the prices actually published for that date. Keep original values and provenance. Do not multiply an old execution by today's back-adjustment factor.
2. **Analytical prices:** an indicator may require rebasing earlier history after a share-basis change. Any such series must have an explicit version, action factors and knowledge cut-off. It must never be used as the historical order-fill price.
3. **Economic holdings and cash:** actual held units, spendable cash, cash receivables, pending security entitlements and separately identified rights. Total-return accounting is not a calculation of parent-price percentage change alone.

No adjusted analytical series has been admitted or substituted for raw execution quotes in this project.

## Daily timing and evidence

- Snapshot eligibility before ex-date orders, using verified event terms and the historical settlement regime. Do not apply today's settlement cycle to all historical years. The prototype requires an explicit `eligible_units` input; it does not infer legal ownership from order dates.
- Apply each evidenced action once on its ex-date, before any simulated ex-date orders. Record a unique event identifier and source. Do not use allotment, record, payment and ex-dates interchangeably.
- `known_on` means the historical public-information date, not today's download timestamp. With date-only evidence, require it to precede the ex-session. Same-day disclosures need a verified timestamp and a later extension to the contract; they are not assumed known before the open.
- Advance state chronologically. A later ledger cannot be valued in the past. No future price marks; stale marks require an explicit allowance and are never silently carried forward.
- Missing required evidence, a fractional-allocation policy or a necessary price mark raises an error. Do not drop an inconvenient trade/window, restart capital after an action or replace an unknown value with zero.

## Event treatment

| Event | Economic treatment | Cash/tradability rule |
|---|---|---|
| Bonus | Preserve original shares and add a pending claim for the extra shares. At a 1:1 event, ten old shares plus ten pending bonus shares are twenty economic units. | The pending units cannot be sold until evidenced credit/trading eligibility. Allotment alone does not prove tradability. No universal T+N shortcut across decades. |
| Dividend | On entitlement, record nominal cash receivable for eligible units. Include it once in economic value even if the parent is subsequently sold. | Credit spendable cash only at an evidenced payment date. Remove the receivable when cash arrives. Unknown payment date leaves it unavailable, not instantly spendable. |
| Demerger | Retain parent holding and create a separate claim on each resulting security. Never treat the parent-price drop as the entire shareholder loss. | Do not sell a child before its evidenced trading date. Unknown child values block total valuation. An official price-discovery reference is labelled non-executable, never a guaranteed fill. |
| Rights | Record a distinct entitlement security, not free fully paid parent shares. Its value needs an explicit supported mark. | Selling, subscribing, lapsing and fractional entitlements need explicit policies. This prototype delivers rights claims when tradable but does not implement subscription/calls/expiry. Missing those rules blocks any replay requiring them. |

Fractional shares are not silently rounded or assumed sold at the ex-date price. Version 1 rejects fractional entitlements until the issuer's cash-in-lieu mechanism, dates and values are supplied.

## Reliance-specific evidence

- 2009, 2017 and 2024 1:1 bonuses have confirmed NSE ex-dates. Their mathematical old-price rebasing factor is 0.5. This does not establish when the new shares could be traded.
- The 2024 issuer notice records allotment on **29 October**, for eligible holders on the **28 October** record date. Keep those dates distinct. [Issuer allotment notice](https://www.ril.com/sites/default/files/2024-10/SE_29102024.pdf)
- The 2020 rights issue was 1:15 at INR 1,257. NSE's reference factor is 0.990610. This is a theoretical analytical reference, not a fill and not an automatic purchase of new shares. [NSE FAOP44356](https://nsearchives.nseindia.com/content/circulars/FAOP44356.pdf)
- Rights subscription initially required INR 314.25 per share, followed by calls of INR 314.25 and INR 628.50. The first-call payment window was 17-31 May 2021; the final window was 15-29 November 2021. Exact call processing and default/extension rules must be evidenced when implemented. Do not debit all INR 1,257 on the original ex-date or invent extra cash. [First-call update](https://www.ril.com/sites/default/files/2022-12/UpdateFirstCall09062021.pdf), [final-call notice](https://www.ril.com/sites/default/files/2023-01/Newsclippings13112021.pdf)
- Partly paid-up shares had separate identities and trading timelines. They must not be valued or executed as fully paid RELIANCE before conversion. The June 2021 update distinguishes a credit action from the new trading start of 10 June 2021. The prototype does not yet implement these subscription/conversion steps.
- The 2006 and 2023 demergers require separately tracked resulting companies. The 2023 tax cost allocation of 95.32%/4.68% is not a market-price adjustment or a guarantee of the child's sale proceeds. [Issuer tax-cost notice](https://rilstaticasset.akamaized.net/sites/default/files/2023-08/SEIntimation_ApportionmentofCost_0.pdf)
- Older exact dividend ex/payment dates remain incomplete. The issuer fiscal-year dividend table is not an ex-date calendar. The targeted 2000-2004 action API returned no rows, and five attempted press archives for candidate dates returned 404. Neither result means there were no dividends.

## Known-answer examples

These are deliberately synthetic accounting examples, not Reliance returns or strategy results.

| Example | Before | After event | Expected economic value |
|---|---|---|---|
| 1:1 bonus | 10 shares at 100 | 10 tradable + 10 pending shares, marked at 50 | 1,000; not 500 and not 1,500 |
| Cash dividend | 10 shares at 100 | 10 shares at 99 + 10 cash receivable | 1,000; spendable cash stays zero until payment |
| Demerger | 10 parent shares at 100 | 10 parent at 90 + 10 child claims at 10 | 1,000; missing child mark must raise an error |
| Rights 1:15, subscription 80 | 15 parent shares at 100 | 15 parent at theoretical 98.75 + 1 entitlement at theoretical 18.75 | 1,500; no free fully paid parent share |

Tests also cover delayed delivery, sale before dividend payment, repeated events/payments, unknown release dates, invalid snapshots, fractional allocations, future/stale quotes, chronological state and immutable input handling. The rights example uses scenario marks and cannot authorise an actual sale or subscription.

## Implementation boundary

`src/backtests/corporate_actions.py` implements immutable entitlement accrual, release and economic valuation for these cases. It does **not** implement strategy signals, orders, fills, realised-profit accounting, cost-basis/tax schedules, commissions, rights subscription/calls/expiry, short borrow liabilities, or an actual historical Reliance replay. Positive synthetic tests are calculation evidence only.

Do not turn this component into a performance result until required historical action evidence, simulator timing and the unsupported paths are resolved. Costs and price execution remain separate work in the simulation contract.
