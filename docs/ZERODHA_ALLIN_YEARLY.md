# Corrected fee-inclusive yearly results

[Full report](../outputs/zerodha-allin-yearly-v1/REPORT.md) · [Candidate tables](../outputs/zerodha-allin-yearly-v1/nonpositive_rs_yearly_wide.csv) · [Comparator tables](../outputs/zerodha-allin-yearly-v1/sector200_leader_yearly_wide.csv)

## Fee-inclusive corrected results: stock-by-stock yearly split complete

Read-only publication: outputs/zerodha-allin-yearly-v1/REPORT.md. Uses only the saved ALL_IN_25K corrected funding accounts: ₹1,00,000 initial shared cash, maximum ₹25,000 entry outlay including charges, four maximum simultaneous positions. Both unchanged setups, CENTRAL/HEAVY costs and ASC/DESC priorities. No execution rerun, rule change, new selection or annual cash reset.

500 stocks × 3 exit years × 2 setups × 4 cost/priority cases = 12,000 detailed stock-year rows; 3,000 side-by-side comparison rows. Candidate and comparator each have 1,500 wide stock-year rows and four separate 1,500-row cost/priority exports. PF, closes, net after charges, gross/fees, cross-year entries, original source flags, and actual year-end open-position/mark/lock/staleness fields are included. Closed results belong to exit year; no forced year-end liquidation. Full-run ending flags are separate from each year-end snapshot. 2026 ends24December and is partial.

All annual samples have0–4closes:10,741 NO_CLOSED_TRADES cells and1,259 SMALL_SAMPLE cells across both setups/costs/priorities. Candidate alone5,504empty/496small. Threshold20is inherited administrative reporting, not significance. BlankPF means no closes;INF means no closed losses. No individual-stock edge or freshOOS claim. GLAND2025centralPF6.9158/2/net2010.59,heavyPF5.7320/2/net1943.29;2026onewincentral2404.71/heavy2408.21. VIJAYA2025central−2646.95/2,heavy−2719.81/2;2026CENTRALASC2/net1070.78 versusDESC1/net2377.44,illustrating order sensitivity.

Independent verification PASS:12,000stock-yearPF/count/net/fee/flag joins,12,000widecasecells,1,430parenttradeassignments,24annualcarried-account joins,76year-endopen-position records and8individualcaseexports.0year-endlocks/0staleyear-endactive marks.9,282parent/source/core pins preserved. Historical source/economic and broker payout/EPI uncertainty flags remain. Requested yearly split complete:0remaining tasks. Original4research roadmap items conditional; prospectiveINACTIVE;product0remaining;collection0/4remaining(0%bymilestonecount,notcleanhistory). No Git publication, UI/feed changes or live/paper orders.
