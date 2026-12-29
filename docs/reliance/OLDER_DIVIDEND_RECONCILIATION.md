# Older Reliance dividend schedule reconciliation

23 November 2026. This run recovered primary issuer schedules for the five older dividend records. It did not establish five new primary ex-dividend dates or universal investor cash-receipt dates.

| Dividend FY | Nominal gross INR/share | Book closure, inclusive | Issuer payment schedule | Dated AGM notice | Candidate ex-date, still unverified |
|---|---:|---|---|---|---|
|1999–2000|4.00|25–29 April 2000|16 May 2000 onwards|5 May 2000|6 April 2000|
|2000–01|4.25|12–19 May 2001|16 June 2001 onwards|30 April 2001|26 April 2001|
|2001–02|4.75|26–31 October 2002|From 1 November 2002|30 September 2002|23 October 2002|
|2002–03|5.00|27–31 May 2003|On or after 16 June 2003|23 April 2003|23 May 2003|
|2003–04|5.25|22–29 May 2004|On or after 24 June 2004|29 April 2004|20 May 2004|

Amounts were already available from the retained issuer dividend-history table; the new annual reports supply the schedule and notice evidence. Fiscal years, book closures, record dates, ex-dates and receipt dates remain distinct.

## Source locations

| Primary issuer report | Relevant PDF pages |
|---|---|
|[1999–2000](https://www.ril.com/sites/default/files/2022-12/1999-2000.pdf)|6: notice and warrant dispatch;102: shareholder schedule|
|[2000–01](https://www.ril.com/sites/default/files/2022-12/2000-2001.pdf)|7: dated notice;37: shareholder schedule|
|[2001–02](https://www.ril.com/sites/default/files/2022-12/2001-2002.pdf)|27: notice, payment from date and withholding;53: shareholder schedule|
|[2002–03](https://www.ril.com/sites/default/files/2022-12/2002-2003.pdf)|7: notice;42: shareholder schedule|
|[2003–04](https://www.ril.com/sites/default/files/2022-12/2003-2004.pdf)|7: notice and conditional dividend payment;42: shareholder schedule|

The 2002 governance table gives a payment date, while its notice says payment **from** that date and describes applicable withholding. The registry preserves the qualifier. It does not turn the gross nominal amount into an assumed net cash receipt.

## Knowledge timing and corroboration

The retrieved 2000 and 2001 notices postdate their secondary candidate ex-dates. They cannot establish advance knowledge on those candidate dates. Their retrospective references to earlier board decisions do not independently prove public dissemination on the board-meeting date. Those two `known_on` values stay null.

The 2002, 2003 and 2004 notices predate their respective candidates. The registry records their document dates using the existing date-only notice convention. This is not a reconstructed exchange dissemination timestamp and does not confirm the candidate ex-dates. Missing pre-ex knowledge metadata falls from32 to29 records; all five primary ex-dates remain unresolved.

The [NSE-hosted research paper, Improving index fund implementation in India](https://nsearchives.nseindia.com/content/research/revfinalpaper115.pdf), table2 on PDF page14, reports a Reliance ex-date of23 May2003 and a receipt observation of17 June2003. This corroborates a candidate and illustrates receipt delay. It is research evidence, not an exchange corporate-action notice or a universal receipt date. Neither value is promoted into the verified ex-date or cash-release fields.

## Backend changes and validation

- Added immutable raw downloads and fingerprints for five issuer reports and the separate research paper.
- Added a human-reviewed reference file with page locators and source text checks. The verification script checks all ten reviewed notice/schedule excerpts and the research row against retained PDF text, after checking source hashes.
- Added `dividend_evidence.py` to attach schedule fields without populating `ex_on`, `record_on` or `release_on`. Existing earlier knowledge evidence is retained.
- Rebuilt the33-event registry. All33 records still require additional replay metadata; the overall strategy status remains NOT_ADMITTED.
- Six new tests check date classification, qualifiers, identity, immutable inputs and preservation of cash/ex-date gaps. All54 project test methods pass. The original price snapshot remains unchanged.

Poppler emitted a page-content warning during extraction; the warning is retained in the verification artifact. Required source excerpts passed and the relevant schedule pages were rendered for review. This does not certify every page of each annual report.

The old reports also describe historical settlement segments. Sample retained bhavcopies show both AE and EQ rows for Reliance on3 January2000, with EQ isolated by the existing audit. These descriptions are context, not a complete effective-dated settlement rulebook. Do not apply a modern T+1 rule or a report's old boilerplate to the entire history.

## Reproduce and next work

From the Backtests root:

```bash
PYTHONPATH=/usr/lib/python3/dist-packages python3 scripts/collect_reliance_older_dividends.py
python3 scripts/verify_reliance_dividend_schedules.py
python3 scripts/build_reliance_event_registry.py
python3 -m unittest discover -s tests -v
```

Artifacts: `data/reference/reliance_older_dividend_schedules.json`; retained PDFs under `data/raw/RELIANCE/older-dividends-2026-11-23`; extraction checks under `outputs/reliance-older-dividends-2026-11-23`.

Next admission work remains primary ex-date recovery, explicit receipt/eligibility policies, dated fees/settlement and corporate-action integration with execution. The2017 low conflict also remains. No historical strategy run was performed. Milestone3 stays in progress; **four milestones remain**.
