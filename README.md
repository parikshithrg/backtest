# Backtests

## Fee-inclusive corrected multi-year stock profitability — descriptive classification complete

Outputs: outputs/zerodha-allin-multiyear-v1/REPORT.md. Read-only classification of unchanged ALL_IN_25K accounts:100kinitialcash,25kentryincludingfees,max4positions,correctedfunding,bothcosts/ASC-DESC,2024through24Dec2026. Primarydefinition:positiveclosednet/atleastonecloseinEACHoftheSAME2+exityearsacrossALL4cases AND positivefullclosednetall4. No-tradeyearsnotprofitable;partial2026labelretained;no newbacktestrun/tradingselection/parameterchange.

NONPOSITIVE_RS:31stocksfullpositiveall4butonly2primarycommon-yearmatches:GLAND(2025/2026,3closes/case,centralPF13.991/net4415.30,heavyPF11.596/net4351.50),WHIRLPOOL(2024/2026,2closes/case,INFcentral2606.26/heavy2537.69). SECTOR200_LEADERcomparator:23fullpositiveall4,1primarymatchZENSARTECH(2024/2026,2closes/case,INFcentral4803.14/heavy4810.24). ASC/DESCtradeledgersidenticalwithinbothcostcasesforeachprimary;notindependentreplicates. Allprimaryalsohavenonegativeannualclosednet,butmissingyearsarenotprofitable. Allflatfinalsnapshot;originalsource/economicflagsremain. NONEprofitableinbothcompleted2024and2025yearsunderall4cases;allprimaryrequirepartial2026. WHIRLPOOL2024HEAVYprofitonly79.36;GLAND2025includesNov2024entryclosedJan2025plus2025loss. WHIRLPOOL2026same-daytargetretainsexistingdailyOHLCexecutionassumptions.

MARUTIcomparatorisweakernearcaseonly:2positiveyearsineachcasebutnotSAME2;CENTRALASC2025positive/2026negative,CDESC2025nocloses/2026positive. Do notrelaxdefinitiontoadmitit. Allprimaryannualsamples1–2closes/full2–3percase;allSMALL_SAMPLE,inherited20thresholdadministrativeNOTsignificance. Noedge/freshOOS/admissionclaim;fouralternativeaccountsmustnotbecombinedtoinflatesample.

Files:all_stock_classifications.csv(1000stock/setupinclfailures),all_stock_case_results.csv(4000),common_year_matches.csv(3),matchedyearly36cells,matchedtrades28alternative-caseledgerrecords,nearcaseCSVandreport. Independentoriginal-tradeauditPASS:4000stock-casejoins,12000yearjoins,1000classificationchecks,36matchedcells/28traderecords,6identicalpriority-ledgerpairs.9309source/parent/corepins preserved. Noeconomicexecutionrerun,secondexecutionengine,feature,UI/feedchange,Gitpublicationororders.

Requested identification complete:0remaining tasks. Original4researchroadmapitemsconditional;prospectiveINACTIVE;product0remaining;collection0/4remaining(0%bymilestonecount,notcleanhistory).


## Fee-inclusive corrected results: stock-by-stock yearly split complete

Read-only publication: outputs/zerodha-allin-yearly-v1/REPORT.md. Uses only the saved ALL_IN_25K corrected funding accounts: ₹1,00,000 initial shared cash, maximum ₹25,000 entry outlay including charges, four maximum simultaneous positions. Both unchanged setups, CENTRAL/HEAVY costs and ASC/DESC priorities. No execution rerun, rule change, new selection or annual cash reset.

500 stocks × 3 exit years × 2 setups × 4 cost/priority cases = 12,000 detailed stock-year rows; 3,000 side-by-side comparison rows. Candidate and comparator each have 1,500 wide stock-year rows and four separate 1,500-row cost/priority exports. PF, closes, net after charges, gross/fees, cross-year entries, original source flags, and actual year-end open-position/mark/lock/staleness fields are included. Closed results belong to exit year; no forced year-end liquidation. Full-run ending flags are separate from each year-end snapshot. 2026 ends24December and is partial.

All annual samples have0–4closes:10,741 NO_CLOSED_TRADES cells and1,259 SMALL_SAMPLE cells across both setups/costs/priorities. Candidate alone5,504empty/496small. Threshold20is inherited administrative reporting, not significance. BlankPF means no closes;INF means no closed losses. No individual-stock edge or freshOOS claim. GLAND2025centralPF6.9158/2/net2010.59,heavyPF5.7320/2/net1943.29;2026onewincentral2404.71/heavy2408.21. VIJAYA2025central−2646.95/2,heavy−2719.81/2;2026CENTRALASC2/net1070.78 versusDESC1/net2377.44,illustrating order sensitivity.

Independent verification PASS:12,000stock-yearPF/count/net/fee/flag joins,12,000widecasecells,1,430parenttradeassignments,24annualcarried-account joins,76year-endopen-position records and8individualcaseexports.0year-endlocks/0staleyear-endactive marks.9,282parent/source/core pins preserved. Historical source/economic and broker payout/EPI uncertainty flags remain. Requested yearly split complete:0remaining tasks. Original4research roadmap items conditional; prospectiveINACTIVE;product0remaining;collection0/4remaining(0%bymilestonecount,notcleanhistory). No Git publication, UI/feed changes or live/paper orders.


## Corrected Zerodha cash availability — rerun complete

User requested actualbrokerfundingrules and unchangedstrategy reruns plus100k/25k/fourpositions. Outputs: outputs/zerodha-cash-availability-v1/REPORT.md. Old5/10stock-sessioncredits were stressassumptions,NOT Zerodha settlement;mustnotbe realisticbaseline. OfficialZerodha:80%settledholdingsgrossbefore7Oct2024,100%fromthen;T1/BTSTsalecreditnextsettlement;intradayprincipalreusable,netprofitsdeferred;settlementholidayconservativelydeferred.NCLannual2024/25/26calendars+Sep2024/Sep2025amendments+documentedtradingclosures;notallmonthlypayouttimestamps/EPIlatencycertified. Samefundingpolicybothcosts. Charges/currenttariffunchanged,CENTRAL.10%/HEAVY.25%slippage. Newisolatedcashadapter hasASTreverseproof;oldcore/feeadapter/sources/resultsunchanged.

16actualcases:bothbooks ×2costs ×ASC/DESC ×NOTIONAL_25K(existing25kpurchasevaluefeesextra)/ALL_IN_25K(additional25kentryoutlayincludingfees,onlywhole-sharequantityreductionwithinoriginalpriorcloseupperbound,originalgapcapretained).Each100kinitialcash4maxslots,no borrowing;same500stocks,2024flatstartto24Dec2026,pre2024warmup/savedeligibility;20/50cross,sector200/stockleadership,candidatenonpositiveRS,5%stop10%target,bearcross,STOP_FIRST,NATIVEunchanged.MainNOTIONALcomparisonchangesfundingonly;additionalbudgetinterpretationsizingexplicitlychanged. All16reachmax4slots;notforcedsimultaneousfourtrades.

CandidateNOTIONALCASC136closed/net8116.68/account+8087.58;CDESC138/net22751.33/account+24871.08;HASC137/net5640.05/account+5576.95;HDESC141/net22661.73/account+24645.28. AdditionalALL_IN C ASC136/net8125.02/account+8095.92,CDESC138/net22537.08/account+24656.83,HASC137/net5523.89/account+5460.79,HDESC141/net22607.48/account+24565.79. Allcandidatecasespositive,allmatchedcomparatorincrementspositiveanddrawdownslower. Comparatorstillnegative3of4cost/ordercellsperbudget. CandidatepassesinheritedadministrativetriagetoCONTINUE_TO_FUTURE_PROTOCOL_DESIGN_ONLYbothbudgets;noactivation/edgeclaim. PreservepriorstresscontractRETIRE_SETUP_CANDIDATE;doNOTuseitasthecorrectedrealisticbrokerassessment. Prioritysensitivityremains20.32/13.67centralDDand18.31/13.39heavyDDallin.

8000individualstockPF/count/net/sourceflagrows,24000stockyears,2000widecomparisonrows,2850closedtrades/salecredits,48annualcarryrows.31candidate namespositiveallfourcost/ordercasesperbudgetbutallindividualsamples<=5closes;NOT shortlist/admission. GLAND3closesPF13.99/net4415.30central,PF11.60/net4351.50heavy;WHIRLPOOL2/INF2606.26central2537.69heavy;VIJAYA/GRANULES/CASTROLINDadverseexamplesretained. 40ordinaryopenrecordsacross16alternativeaccounts,0knownboundarylocks/0stalefinalactivemarks;futureexitfeesnotcharged. Originalsurvivorship/action/identity/publication/distribution/adjustmentflagsretained;notcertifiedhistory/freshOOS.

16newfixtures+18inheritedfee/2024regressions=34testsPASS.Independent500sourceaudit,7348exactparentadmissionflags,2890causalentriesandphasefunding,5740fees,2850credit/tradeaccounts,11856dailycash/unit/marks,8000stockmetrics,24000stockyears,8matchedpairsPASS.9240manifestpins preserved.Independentcashformulareconstruction,NOT secondexecutionengine. NoGitpublication,live/paperorders,UI/feedchanges.0requestedrerunsremaining;4originalroadmapitemsconditional;product0;collection0/4remaining(0%bymilestonecount,NOTcleanhistory);prospectiveINACTIVE.


## Symbol-priority attribution — complete

Read-only attribution of the eight saved 2024-start cases is complete: [report](outputs/rs-priority-attribution-v1/REPORT.md). No economic rerun or rule change. All272matchedclosedtrades match quantities, prices, fees, exits andP&L exactly. NONPOSITIVE_RS HEAVY gap₹17,497.74 =DESC-only36closes/+₹11,847.16 minusASC-only29/−₹5,650.58;70commonclosed/+₹1,938.45each. DESC pays₹578.01moreclosedfees.62of65divergententriesblockedbyspendablecashinothercase,3bypositioncap. Firstsplit14Feb2024:bothflat,cash₹99,388.23,spendable₹29,508.35,pending₹69,879.88;ASCfundsBSE−₹1,261.99,DESCWHIRLPOOL+₹79.36.10-observationcreditdelayisexistingstressassumption,notbroker-settlementfact. Latercash/holdingpathspropagate;notstandalonecausaltrade-removal effects.

Stockdrivers HEAVY DESC−ASC:GLAND+4762.17,WOCKPHARMA+4595.60,GRANULES+2710.74;VIJAYA−2703.84,CASTROLIND−2429.75,BALRAMCHIN−2412.91.Allstock/casesmax4closes;noedge/retrospectiveDESCpromotion. Full2000stock-pairrowswithPF/count/net,709entrycontributions,12yearly/2964dailygaps;11fixturesPASS;independent5928openingstates/6272entrydecisions,all272commonclosedexact,500parentstockrowsmatch.57parentartifact+9150source/corepins preserved.14ordinaryopenrecordsacross8alternatives,0boundarylocks/stalefinalmarks;historicaleconomicreviewsretained. NotnewOOS orindependentexecutionengine.

RETIRE_SETUP_CANDIDATE unchanged.0mandatorynext runs;4originalroadmapitems(3,4,6,7)inactive/conditional;product0;collection0/4remaining(0%bymilestonecount,notcleanliness);prospectiveINACTIVE.NoUI/feed/broker/corechanges,liveorders,Gitcommit/push.


## 2024-start flat shared-capital diagnostic — complete; do not advance

User explicitly authorized a separate 1 January 2024 flat account after the old long-history run froze on missing research rows. Outputs: outputs/nonpositive-rs-shared-2024-v1/REPORT.md. Existing500-stock universe; no PF/top10/sector selection. Same candidate NONPOSITIVE_RS and SECTOR200_LEADER comparator, pre-entry saved flags, full pre2024 SMA/sector warmup, next open,25k entry notional,100kshared cash,4slots,no borrowing,5%stop,10%target,bearishcross exit,STOP_FIRST,NATIVE. Both costs (CENTRAL0.1%/5observationcredit;HEAVY0.25%/10), ASC/DESC priorities. No inherited positions, cash claims or locks; no mid-study cash/position resets. Same fee adapter and decision helper, no source/product/UI/feed change. Eight actual cases completed in19.6seconds; initial preflight missing copied adapter-provenance file stopped before economic execution, log retained.

All eight cases have ZERO known boundary locks and ZERO stale final active marks. Ordinary open positions remain2/3/1/1candidate and1/2/3/1comparator acrossCASC/CDESC/HASC/HDESC,14alternative scenario records in total, marked at24Dec2026; future exit fees not charged until sale. This does not clear historical price/action/publication/distribution reviews. Source_status in CSV is old full-history source provenance, NOT an inherited current holding. Actual ending_locked_claim/current positions distinguish new account state.

Candidate NONPOSITIVE_RS: CENTRALASC126closed/net4047.72,accountchange4179.46(+4.18%),MDD17.66%;CENTRALDESC128closed/net37747.63,change38217.06(+38.22%),MDD9.59%;HEAVYASC99closed/net−3712.13,change−3775.23(−3.78%),MDD14.84%;HEAVYDESC106closed/net13785.61,change13722.51(+13.72%),MDD9.41%. Comparator accountchangesCAS C−51483.21/CDESC−32634.63/HASC−14367.92/HDESC−1458.84;closed126/134/114/136;MDD52.59/44.35/17.56/22.75%. Candidate improves on comparator in all4pairs (increment₹55662.67/70851.69/10592.69/15181.35) and lowers drawdown each. HEAVYASC candidate gross afterfills2798.95 minus6511.08closedfees =−3712.13closednet;ordinary open adds−63.10. Cost cases differ in fills/funding, not pure fee subtraction.

Inherited predeclared criteria apply unchanged. Priceability and administrative sample gates pass (candidate99–128closed across3activeyears); absolute profitability across ALL cost/priority cases fails HEAVYASC. Decision RETIRE_SETUP_CANDIDATE from advancement under this contract, not proof no RS strategy can work. Do NOT promote DESC because it won or add a ranking/filter to rescue outcomes. Comparator negativeall4. All individual stock/case samples max4closed;4000rowsallsmall, no ticker-specific edge/shortlist. This is inspected-history discovery, not newOOS, live/paper activation or changing the original failed2000-start account.

Results: portfolio_cases.csv,paired_comparisons.csv,portfolio_years.csv(24carry-forwardrows),stock_results.csv(4000),stock_year_results.csv(12000),stock_period_results.csv(12000),969closed_trade_ledgerrecords,ending_positions.csv(14),locked_positions.csv(empty/header),executionfills/rejections,gross_fee_decomposition.csv,sample_flags.csv,priority_stock_contribution_difference.csv(all500). Stock contribution sorting explains alphabetical priority sensitivity only, never admission/ranking. Both raw market-data and historical source flags retained; no newcollection or feature.

Eight new prefix/initialcondition fixtures plus18inherited fee/criteria regression fixtures PASS(26). Independent original-source audit PASS:500sources,7348pre-entryflagchecks,exactpost2024opportunityset paritybothbooks,8flatstartchecks,983buys,1952verifiedfills,969trade/creditchecks,5928dailycash/unit/markchecks,4000stockPF/count/netrows,12000stockyears;publication checks add24annualcarry,12000stockperiods,14ordinaryopenmarks,8gross/fee/accountjoins and4000smallflags.9150source/core/prior-resultpins preserved. Old runner and fee adapter byte unchanged; new runner derived by only startdate/year-output-range and test-provenance-path edits, ASTproof recorded. No second independent execution engine claimed. Capsule/receipt/trialregister preserve both initial-date trials and failedpreflight.

Requested diagnostic complete. The unchanged candidate has0mandatory next runs because it fails its advancement screen. Original roadmap outputs1,2,5and8complete;4otheritems(3,4,6,7)remain inactive/conditional, not an obligation for retired candidate. Product0;collection0/4remaining(0%by milestonecount,not historicaldatacleanliness). Existing prospective reservationINACTIVE. No automatic newhypothesis,Gitcommit/push,UI/feed/broker changes or liveorders.


## Unchanged RS shared-capital comparison — completed; PAUSE

User authorized unchanged NONPOSITIVE_RS versus SECTOR200_LEADER, both costs, shared capital and frozen continue/retire criteria, no feature expansion. outputs/nonpositive-rs-shared-capital-v1/REPORT.md; contract docs/RS_SHARED_CAPITAL_CONTRACT.md and analysis_plan.json frozen before new outcomes. Universe existing500(noPF/top10selection);one100ksharedaccount,25knotionalentry,4slots,no borrowing;20/50cross,sector>SMA200,stock20>sector20,candidateRS<=0vscomparatornoRSgate;nextopen,5%stop,10%target,bearishcross exit,STOP_FIRST,NATIVE. Full2000–24Dec2026,ASC/DESC×CENTRAL0.1%/5credit vsHEAVY0.25%/10. No cash/position resets or retrospective boundary liquidations. Eight actual runs completed in53.3seconds with2bounded processes.

Critical result: all4candidate cases eventually have4permanently frozen positions;all4comparator cases3. Underlying28lockrecords all map to MISSING_PUBLISHED_DAILY_RESEARCH_ROW barriers. These are data/model continuity locks, NOT observed real-world inability to sell or unsettled broker holdings. NP CENTRAL bothorders5closed/−3313.73;HEAVYASC8/−3491.68,DESC8/−3519.31. Candidate allslotsfrozenby2012(ASC/CENTRAL)or2014(HEAVYDESC);lastclose2010-08-20;ZERO2024–2026closed. Comparator CENTRALASC10/−19665.20,DESC13/−22749.22;HEAVYASC61/−25179.29,DESC78/−13746.75;onlyHEAVYDESC2recentcloses/−1459.52. Reference marks carry ancient prices, are NOT economic values or conservative bounds; flat recent equity and marked drawdown are not reliable performance evidence. Do not claim NP better because it loses less in the truncated closed subset.

Applied predeclared decision PAUSE_UNPRICEABLE_NOT_DEPLOYABLE. No promotion or economic edge conclusion. Retire this long-history input/test configuration as useful deployment evidence, keep RS hypothesis economically inconclusive. Criteria: no locked/stale valuations first; if modelpriceable, retire candidate if anycasefull/recentnet<=0;retireRSgate if anypairrecentincrement<=0 orcandidateMDDworse;pauseif<20recentclosedor<2activeyears;onlyallpassadvancesfutureprotocolDESIGN,neveractivation.20is administrative,not significance. No threshold/order/date tuned. Optional future2024flatstart would be a separatelyregistered initial-condition diagnostic preservingthisfailure, NOT a silent reset; NOT EXECUTED.

Necessary exact-fee integration: original product_shared has legacyfee reserves, so scripts/verified_shared_fee_adapter.py is an isolated clone with only3declaredsignature/fee transformations. Reuses unchanged verifiedfill_fee and same-day reclassification from verified_fee_kernel. No global monkeypatch/productioncore/API/UI modifications. ASTreverse-derivation proof;legacyNoneparityallcost/orders;single-stock verified-kernel fee/trade/dailycashparity inclsamday,slots/lockfixtures.33testsPASS(18new+5oldshared+10fees). IndependentauditPASS:500source stocks,33110admissionflags,216actualbuys,404verifiedfeefills,188credit/tradechecks,53672dailycash/unit/markchecks,4000stockrows,108000stockyears,8000stockperiods,216annualcarryrows,28boundaryreasonjoins,4casepairs.9098source/core/prior-resultpins unchanged. Accounting verification NOT economic valuation certification.

Files portfolio_cases.csv,paired_comparisons.csv,decision_scorecard.csv,stock_results.csv(all500×8individualPF/count/net/flags),stock_year_results.csv,stock_period_results.csv,portfolio_years.csv,locked_positions.csv,ending_positions.csv,execution_fills.csv,execution_rejections.csv,8caseJSONshards,trialregister/inputcapsule/receipt. Verifier's first publication-check attempt used default28digit precision outside its60digit audit context; exactPF assertionfailed; verifier-only context fixed, failurelog/code retained, no economic rerun or outcome changed.

Steps1,2,5ofearlier8-stepsequence now have completed outputs. Five conditional steps remain(3,4,6,7,8), progressionPAUSED, not obligation for five more studies. Step8finalstrategydecision remains unresolved;currenttechnicalpause is explicit. Product0;collection0/4remaining(0%by milestonecount,notcleanliness). ProspectiveINACTIVE. No newfeeds,UI,selection/parameters,Gitcommit/push,paper/liveorders.


## Top market-cap multi-year comparison — complete

User requested identifying stock/strategy combinations remaining profitable across multiple years under both costs, earlier versus2024–2026, unchanged rules. Read-only outputs/top10-multiyear-stability-v1/REPORT.md. Main basis EXITyear; ENTRYyear sensitivity retained. No simulation, new fills, annual resets, strategy changes, selection rule or new data. Frozen definitions: positive year requires>=1closedtrade and net>0in BOTH costs; multi-year>=2such years; period continuity additionally earlier(savedstart–2023)and2024–24Dec2026 totals both positive; recent repetition adds>=2recent positive years. All117primary tested combinations,13supplementalKotak and13missingJio retained; all outcomes inspected discovery, not OOS.

Primary:59combinations have>=2positive years;10have both earlier and recent aggregate profit under both costs;8also>=2positive recentyears;onlyHDFCBANK LEADER_REFERENCE positive in all3recentyears. Its recent6/6closed havePF2.29/2.10,net3956.86/3686.75,onefull-history unresolvedentrypercost. No primary RSI2/intraday combination passes both-period continuity (some intraday earlier coverage absent; nonqualification is not necessarily loss). Kotak0continuity. Four continuity combinations have no known unresolved/terminal-open positions:HDFCnonpositiveRS(earlier6,recent2closed),BAJnonpositiveRS(4/1),SUNnonpositiveRS(5/1),SUNsector200leadership(16/4). None has20recentclosedtrades. These are retrospective descriptions, never historical entry eligibility.

Ten continuity combinations: HDFC SMA20_50,LEADER_REFERENCE,SECTOR200_LEADER,NONPOSITIVE_RS;BAJ CLOSE_CHANNEL20_10,NONPOSITIVE_RS;SUN SMA20_50,LEADER_REFERENCE,SECTOR200_LEADER,NONPOSITIVE_RS. BAJchannel onlycandidatewith>=20recentclosedpercost(23/22)butHEAVYPF1.04/net472.23and7unresolvedentrieseach;2024lost. BAJ/SUNnonpositiveRSrecentprofit eachfromonly1trade,not recent repetition. SUNsector200passesEXITyear but failsENTRYyear continuity;earlierHEAVYexitprofitonly180.05. Other9passbothaccountingviews,not independent confirmations. SUNLEADER_REFERENCEearlierHEAVYonly47.07/PFrounds1.00. HDFSMAandSUNSMAnegative2026despitepositivecombinedrecent. REL/LTplainSMAamong12earlierprofitable/recentfailing combinations. Preserve all losers;do not pick eachstock'sbestmethod retrospectively.

New files:exit_year_combinations.csv(all143),exit_year_period_results.csv(858),exit_year_signs.csv(2871),entrycompanions,entry_exit_attribution_comparison.csv,primary_continuity_candidates.csv(10),primary_recent_repeatability.csv(8),primary_multi_year_positive_years.csv(59),candidate_recent_yearly.csv(30),primary_earlier_profit_later_failure.csv(12). IndividualPF/count/netprofit retained bothcosts;per-year/per-periodsmall-sample/source/open/unresolvedflags retained. UnknownclaimP&Lexcluded/notzero;2026partial. Noedge/liveadmission.

Twelveknown-answerfixturesPASS;independentoriginaltrade-attributionauditPASS:1716periodmetrics,5742yearsign/sourceflagchecks,1716combinationperiodjoins,286combinationlabels,143attributioncomparisons,30recentcandidateyearrows.58priorannualartifactpinsand9062source/corepinsunchanged. No second execution engine claimed. Source core/previousresults/site untouched;documentation/capsule/receipt/trialregister saved.

Requestedcomparisoncomplete;earlier8stepsequencehas7stepsremaining,Step2notadvanced. Product0;collection0/4remaining(0%by milestonecount,not historicaldatacleanliness). ProspectiveINACTIVE. NoGitcommit/push/UI/liveactions.


## Top market-cap annual stock/strategy results — complete

User requested annual PF, closed-trade counts and net profit under both cost cases, unchanged rules, with small samples/open/unresolved positions visible. Read-only release: outputs/top10-yearly-results-v1/REPORT.md. No economic simulation, signal change, cost change, annual cash reset or new trade. Seven daily books and two five-minute methods × three directional books are included. Nine available primary NSE top-ten names, missing Jio Platforms and separate rank-eleven Kotak supplement remain explicit.

Primary view is calendar EXIT year, assigning a completed trade's full round-trip net P&L/costs to closure year; not MTM annual return, tax statement or fee-payment-year accounting. Companion ENTRY-year cohorts preserve the previous convention and include later observed exits; they remain right-censored. Daily2000–2026, intraday2015–2026, actual observed support only. 2026partialthrough24December. Source gaps/excluded sector/no admitted intraday/no qualified signal evidence give blank performance where no outcome/held-position evidence exists. Source-supported no-trade books have zero closed count/net and undefinedPF. No-loss PF is INF, not certain profit.

Both views contain5742long rows or2871side-by-side rows, across11ranked/supplemental/missing symbols. Each stock has separate readable Markdown tables and both-cost CSV. All28125closed-trade records are exact source copies across alternative strategy/cost/direction books, not28125independent market opportunities. Pending280source position records remain unvalued (not zero) across those separate books. Period-end open positions include trades closing in later years; boundary-unresolved counts follow existing modeled known_on clocks, not certified historical publication. Full-snapshot unresolved-account context also appears on every old-year row and is explicitly retrospective; never use it as historical admission knowledge. Small sample label1–19closed;0trades distinguished;20not validation.

Eleven known-answer accounting/clock fixtures PASS. Independent original-shard audit checks10440actual annual rows acrossbothviews,5742paired rows,520whole-history reconciliations,all28125trade attributions,280pendingrecords and1044missing-year slots. Oldrelease83artifact pins plus9062source/core/prior-result pins preserved. Main CSV:yearly_exit_both_costs.csv;companion:yearly_entry_both_costs.csv;pending_positions.csv has individual accounts. All original source flags and failures retained. Read-only reporting, not a second execution engine or newedge/OOS claim.

Annual split complete. Earlier edge-research sequence still7stepsremaining;Step2not advanced. Product0;collection0/4remaining(0%by milestonecount,not historical cleanliness). Prospective reservationINACTIVE. No site change,Gitcommit/push,live/paperactivation.


## Top market-cap strategy batch — complete with limitations

User authorized building/running all feasible earlier strategy families on the top ten market-cap stocks. Frozen plan and report: outputs/top10-marketcap-strategies-v1. Ranking is the dated Dhan secondary NSE snapshot, 29 December 2026 15:59 IST, not official exchange-certified history. Nine primary names exist in the frozen dataset; Jio Platforms is absent and must not be mapped to JIOFIN. Kotak Bank (rank eleven) is a separate supplement. Never describe this as ten primary names tested or historical top-ten membership.

Seven daily books (plain SMA20/50, four existing sector/leadership books, RSI2 pullback and new close-channel20/10) and two five-minute methods (existing SMA20/50 and new first15minute opening-range breakout), with three intraday directional books and both costs, produce260stock rows plus26explicit missing Jio slots. Six families covered; RSI2 represents pullback and mean reversion once. Close-channel is Turtle-inspired only: not the original ATR-sized/pyramided/high-low Turtle system. Unsupported: paired relative value, event momentum, market making, discretionary macro. This user-requested scoped signal work does not authorize UI/feeds/live expansion. All new adapters are in scripts; original economic cores untouched.

Rules fixed before outcomes:25k entry,100k independent capital,5%stop,10%target,STOP_FIRST. Daily CENTRAL0.1%/5observation release and HEAVY0.25%/10. Intraday0.1%/0.25%slippage with same clock. Current verified daily tariff; original intraday tariff anchor. Same RSI signal but corrected fee kernel differs from old original RSI run. All original data/execution/publication/calendar/claims flags persist. Eighty sector financial replays exact. Intraday coverage gates are retrospective OHL/source checks, not causal trading permissions.

Full-history RELIANCE plain SMA PF1.261/71 and1.256/72, no known claims, but2024–2026 PF.347/.330 on8each. NONPOS HDFC4.60/8→4.45/8,BAJ2.73/5→3.05/5,SUN2.81/6→2.71/6 remain sparse. RSI2 no primary stock positive both; close-channel only BAJ positive both but7claims per cost. No primary intraday stock/book positive both. Do not select each stock's best method after inspecting this batch. This does not establish or replace the universe candidate contract.

Published_stock_wise_results.csv is the enriched canonical view. Original execution-only rows are retained;16sector status overlays restore BHARTIARTL/LT EXCLUDED_LT200_VALID_SECTOR_OBSERVATIONS, never zero-return strategy evidence. Four sector source flags/statuses are checked against saved original releases. Ten new known-answer/causal signal fixtures plus10RSI,10fee,14intraday fixtures pass (44total). Independent source-signal/trade/PF/cash checks PASS,80exact sector replays,9012+preservationpins. Audit is not a second independent execution engine. Failed syntax-only test and verifier alternate-path omission logs retained; no economic-policy correction or search.

Batch complete;7steps remain in the earlier8step research sequence (Step2not executed). Product0;collection0/4remaining(0%by milestone count,not historical cleanliness). Prospective reservation INACTIVE. No newOOS/edge claim, UI change, Git commit/push or live order.


## Common-coverage evidence consolidation — Step 1 complete

Four frozen setup books are consolidated without rerunning the economic engine or changing any strategy, source data or website. Evidence: [report](outputs/common-coverage-evidence-v1/REPORT.md), [all 500 stock comparisons](outputs/common-coverage-evidence-v1/stock_comparison_compact.csv), and [protocol](docs/COMMON_COVERAGE_EVIDENCE.md).

The shared domain contains 9,947 known crossover opportunities across 329 stocks and 4,195 stock-year slots. All actual source entries are inside it; no saved trades were trimmed or resimulated. The other 171 names remain explicit. The nonpositive sector-RS setup without historical-PF admission deserves further study against sector200 plus stock leadership. Its full-history closed results are positive under both costs, but HEAVY 2025–2026 is −₹1,904.77; 30/31 full-history unresolved entries and 10 open entries per cost remain. Only BALRAMCHIN and DIVISLAB combine positive closed results under both costs, no known claims, and at least 10 closed trades each. Neither reaches 20; this is a retrospective description, not a selection rule or validated edge.

Ten focused tests and independent reconciliation PASS; 8,846 frozen pins preserved. No feature expansion, parameter tuning, new OOS claim or live/paper activation. Next proposed step: freeze one candidate/comparator contract, not yet executed. Step 1 of 8 complete; 7 proposed research steps remain, conditional on findings. Product: 0 remaining. Original collection: 0/4 remaining (0% by milestone count, not clean-history percentage). The existing prospective-shadow reservation remains INACTIVE and is included in this sequence, not additional.


## Proposed next research - find an edge without feature expansion

[Eight-step research plan](docs/EDGE_RESEARCH_PLAN.md). Planning only; no new experiment was run. Start with one common-coverage evidence matrix from the existing frozen setup books, then decide whether one candidate merits a fixed contract, economic/stability review and an exact shared-capital comparison. Earlier-PF stock admission is not promoted. Confirmation needs genuinely unseen observations; the existing prospective reservation remains inactive. Product and collection milestones are unchanged.


## Latest research — stock-selection repeatability

[Complete study](outputs/stock-selection-repeatability-v1/REPORT.md) · [All selected stock results](outputs/stock-selection-repeatability-v1/selected_stock_findings.csv) · [All500 stock findings](outputs/stock-selection-repeatability-v1/all500_stock_findings.csv) · [Matched random comparisons](outputs/stock-selection-repeatability-v1/matched_random_comparisons.csv).

Earlier-only PF selection has not demonstrated dependable value. With199matched random selections,84central/77higher-cost controls match or beat its primary score. Without2024,145/148 do so and higher-cost selected returns turn negative.49selected names,31later-traded;max4/3trades perstock remains insufficient. Exact priorselected execution replay,28functionalfixtures and independent source/assignment/accounting checks PASS;6244oldpins preserved. No feature expansion or validated edge.

One prospective-shadow research milestone remains INACTIVE. Product0; originalcollection0/4remaining (0% by milestone count, not data cleanliness).


## Latest research — nonpositive-RS annual walk-forward

[Complete session report](outputs/nonpositive-rs-walkforward-v1/FINAL_REPORT.md) · [Printable 10-page PDF](outputs/nonpositive-rs-walkforward-v1/output/pdf/Final_Research_Report_2026-12-29.pdf) · [Stock-wise later results](outputs/nonpositive-rs-walkforward-v1/stock_wise_later_compact.csv) · [Protocol and audit](docs/NONPOSITIVE_RS_WALKFORWARD.md).

Earlier-only annual stock selection reruns the unchanged setup. Strict20 admits nobody. Exploratory minimum5 admits49 names;31 later trade,14 remain closed-profitable under both execution cases, but samples reach only4/3 trades per stock. Selected CENTRAL55 closed/+0.296 mean netR;HEAVY57/+0.225. Omitting2024 entries turns HEAVY negative (−0.051R). All11 stages today, including failures, are reported.24 focused/regression fixtures and independent accounting/selection checks pass;5184 source pins preserved. This does not establish a reliable stock-specific edge.

One prospective-shadow research milestone remains inactive. Product0; original collection0/4 remaining (0% by milestone count, not data cleanliness).


GitHub: [parikshithrg/backtest](https://github.com/parikshithrg/backtest). See [repository setup and data scope](docs/REPOSITORY_GUIDE.md) for a fresh clone; raw warehouses and runtime databases stay local.

Working stock history begins **1 January 2000**, or later first available observation. Pre-2000 raw archives are preserved; commodity, FX and index ranges are unchanged. Policy: `data/public_collection/stock_history_scope.json`.

Independent backtesting research project. Created 23 November 2026.

## Latest experiment — actual nonpositive sector-RS entry filter

[Actual nonpositive-RS report](outputs/sector-nonpositive-rs-backtest-v1/REPORT.md) · [All500stock findings](outputs/sector-nonpositive-rs-backtest-v1/stock_findings.csv) · [Sector-year results, both costs](outputs/sector-nonpositive-rs-backtest-v1/sector_year_summary.csv) · [All three viewed alternatives](outputs/sector-nonpositive-rs-backtest-v1/comparison_across_filters.csv).

RS<=0is now an actual entry condition,including equality;unknown data remains rejected. All other sector200setup/execution rules stay fixed and baseline replay is exact. Nonpositive1158CENTRALclosed/+0.106R and1160HEAVY/+0.068R,with10open each and30/31claims. Actual executions match priorNONPOSdiagnostics;2022and2025still lose. Only2of121both-case profitable/no-known-claim stocks have10trades in both;none20,max13.19focused/regressiontests and independent source/gate/ledger checksPASS;4626pins preserved. These are inspected historical results,not a validated edge or activated policy.

One prospective-shadow research milestone remains inactive. Product0;originalcollection0/4remaining(0%by milestone count,not data cleanliness);sector coverage gaps and claims remain.

## Latest experiment — actual positive sector-RS entry filter

[Actual execution report](outputs/sector-positive-rs-backtest-v1/REPORT.md) · [All500stock findings](outputs/sector-positive-rs-backtest-v1/stock_findings.csv) · [Sector-year results, both costs](outputs/sector-positive-rs-backtest-v1/sector_year_summary.csv) · [Fixed rules and replay](docs/SECTOR_POSITIVE_RS_BACKTEST.md).

The positive sector20RS versus same-endpoint Nifty return is now an actual entry gate;all other sector200setup and execution rules stay fixed. Baseline replay is exact. Filtered1996CENTRALclosed/−0.012R and1974HEAVY/−0.042R,with7open each and72/73claims. Fresh actual executions match the prior diagnostic subset economically;the filter does not improve this study. All500stocks and27entryyears published;99both-cost closed-profitable/no-known-claim stocks remain sparse,none with20filtered closed trades in both cases.18focused/regressiontests and independent allgate/ledger checksPASS;4087pins preserved. No validatededge or live trading.

One prospective-shadow research milestone remains inactive. Product0;originalcollection0/4remaining(0%by milestone count,not data cleanliness);sector gaps and claims remain.

## Latest analysis — sectors, years and positive relative strength

[Sector/year/RS report](outputs/sector-year-relative-strength-v1/REPORT.md) · [Sector-year table, both costs](outputs/sector-year-relative-strength-v1/sector_year_summary.csv) · [All500stock findings](outputs/sector-year-relative-strength-v1/stock_overview.csv) · [Rules for reading RS](docs/SECTOR_YEAR_RS_DIAGNOSTICS.md).

The sector-index setup remains unchanged. Exact pre-entry20-sector-session RS versus Nifty is a diagnostic label, not a new filter. Auto,FMCG,Media,Metal retain positive closed P&L in both cost cases inside the positive-RS slice; Financial Services does not. The broader positive-RS slice is negative under HEAVY;72stocks retain full/positive-RS closed profitability without known full-account claims,with sparse samples and3full open accounts flagged. All sector/year and stock/year rows,including losses,are published. Eight tests and independent source/clock/accounting checks pass;4049old pins unchanged.

One prospective-shadow research milestone remains inactive. Product0;original collection0/4remaining(0%by milestone count,not data cleanliness);sector gaps and claims remain.

## Latest experiment — actual sector-index SMA200 gate

[Sector test report](outputs/sector-index-sma200-v1/REPORT.md) · [All500stock findings](outputs/sector-index-sma200-v1/stock_findings.csv) · [Annual results](outputs/sector-index-sma200-v1/yearly_results.csv) · [Rules and source scope](docs/SECTOR_INDEX_SMA200_STUDY.md).

Nifty50SMA200 and the old peer-vs-Nifty proxy are removed. Stocks use their actual mapped sector index above200SMA and outperform that sector over20observations, with the same20/50stockcrossover and execution rules. Both costs and the matched sector-agnostic control actually rerun. CENTRAL3154closed/+0.031R;HEAVY3134/−0.001R,with17open each and102/104claims.2025andpartial2026remainnegative. CanonicalNSEsector data replace conflicting stored index prices;345stocksmap to12indiceswith200history,135short-history and20unmappedremainflagged.19focused/regressiontestsandindependentallstockgate/ledgerchecksPASS;3509prior/source/codepinspreserved. No validatededge or live orders.

One prospective-shadow research milestone remains inactive. Product0; originalcollection0/4remaining(0%by milestone count,not data cleanliness);sector exceptions remain.

## Latest research — annual results and fixed market regimes

[Full annual/regime report](outputs/delivery-year-regimes-v1/REPORT.md) · [Every year2000–2026](outputs/delivery-year-regimes-v1/yearly_results.csv) · [All500stock regime PF/sample results](outputs/delivery-year-regimes-v1/stock_regime_results.csv).

Two fixed pre-entry Nifty classifiers now label the unchanged setup: above/below rising/nonrising SMA200 and20-session annualised volatility above/at-below20%. All years, both costs and all marginal/joint cells published. The main rising/low-volatility group changes from profitable earlier to losing latest; favorable latest high-volatility entries are all from2024. Sparse stock samples and date concentration remain explicit. No filtered strategy rerun or chosen trading filter. Nine focused tests and independent6708date/5660entry-clock checks pass;559previous artifacts unchanged.

One prospective-shadow research milestone remains inactive. Product0; collection0/4 remaining (0% by milestone count, not data cleanliness).

## Latest focused research — 2024–2026 losses

[Loss analysis](outputs/delivery-latest-losses-v1/REPORT.md) · [All 500 stock findings](outputs/delivery-latest-losses-v1/stock_findings.csv).

Unchanged setup and corrected costs. CENTRAL net-winner frequency falls from42.6% (2020–2023) to31.5% (2024–2026); exit-size and fee differences are small relative to the stop/target mix change. Partial2026 is weakest;2024–2025 is roughly flat at baseline and negative under HEAVY. Stock samples remain sparse;9/8latest open positions retained. Eight focused fixtures and independent5432trade/27000year-row checks pass;531prior artifacts unchanged. No feature expansion or validated edge.

One prospective-shadow research milestone remains inactive. Product0; collection0/4 remaining (0% by milestone count, not data cleanliness).

## Latest focused research — corrected-cost stock robustness

[Stock-wise report](outputs/delivery-corrected-robustness-v1/REPORT.md) · [All 500 stocks](outputs/delivery-corrected-robustness-v1/stock_robustness_summary.csv) · [159 closed-profit stress survivors without known held-boundary claims](outputs/delivery-corrected-robustness-v1/profitable_both_slippage.csv).

Unchanged setup: 195 stocks are closed-profitable in CENTRAL and HEAVY, including 36 with unresolved economic claims. The remaining159 include four terminal-open names; only30 profit in both later entry cohorts under both cases. All stock samples remain below20 closed trades. Latest2024–2026 outcomes weaken; no validated edge, new selection policy or fresh-OOS claim. Eight diagnostic tests and independent all-stock reconciliation pass;509 frozen source/policy/site pins remain unchanged. No feature expansion.

One prospective-shadow research milestone remains inactive. Product0; collection0/4 remaining (0% by milestone count, not data cleanliness).

## Objective

Build a transparent, independently checked engine for evaluating trading strategies. Establish data integrity and correct calculations before interpreting profitability or introducing walk-forward optimisation.

This project is separate from the Workspace 2.0 website and Trading Mentorship. Existing website results remain provisional; this folder does not imply that they have been audited or found incorrect.

## Latest focused research — verified current-fee rerun

[Corrected-cost results](outputs/delivery-leadership-cost-corrected-v1/REPORT.md) · [All500stock comparisons](outputs/delivery-leadership-cost-corrected-v1/stock_scorecard.csv) · [Fee sources and assumptions](docs/VERIFIED_DELIVERY_COSTS.md).

The original setup rules and all entry/exit prices/quantities are unchanged. Replacing the old stress reserve with itemized current Zerodha/NSEfees changes meanCENTRALsetupnetR from−0.151to+0.035;correctedHEAVYnetR is−0.0015. The original reserve overstated ordinary current charges. This is a constantCURRENTfee scenario on historicalprices,not actualfees since2000. Same-dayCNCintradayfees and deliverysellDPare included;slippage/cashreleaseassumptions remain unchanged.

The margin remains thin;medianstockCENTRALnetR is−0.030,max17closedtrades/stock,and2016–2019remainsnegative. No validatededge or calibratedtradeprobability. Tenknown-answer/kerneltests,sixlivecalculatorcasesandindependentall-fillfeechecksPASS;alloldresults/sourcespreserved. No feature expansion. Oneprospective-shadowmilestoneremainsinactive;product0remaining;collection0/4remaining(0%bycount),notdatacleanliness.

## Latest focused analysis — unchanged delivery setup

[Loss and later-period report](outputs/delivery-leadership-diagnostics-v1/REPORT.md) · [All500stock findings](outputs/delivery-leadership-diagnostics-v1/stock_findings.csv). Rules, economic engine, costs and website unchanged; saved ledgers analysed without another backtest.

The setup's CENTRAL closed trades average +0.091R before recorded charges and −0.151R after a0.242R charge reserve. Early stop-outs and later-period instability remain. The reserve assumptions are not verified broker costs. Leadership does not add a consistent stock-wise improvement.

**Sample-size correction:** no stock has20closed setup trades; the maximum is17. The earlier zero PF>1/min20 screen therefore partly reflected insufficient samples, not proof that every stock loses. All500stocks, open/unresolved entries and source flags remain visible. Six diagnostic checks and all stock/cohort reconciliations pass. No new filters or optimized exits.

One prospective-shadow research milestone remains inactive; product0remaining, collection0/4remaining(0%bycount), not historical-data cleanliness. Feature expansion remains paused.

## Current focused research — one delivery trend setup

The user narrowed development to one fixed market → sector → stock leadership setup, with no feature expansion. [Rules and outcome definition](docs/DELIVERY_LEADERSHIP_SETUP.md) · [Actual results](outputs/delivery-leadership-v1/REPORT.md) · [500-stock scorecard](outputs/delivery-leadership-v1/stock_scorecard.csv).

The frozen20/50bullcross withNifty>SMA200,strong20-sessionpeerproxy andstockreturn>peers produced no completePF>1/min20stock underCENTRALorHEAVY. Closed target frequency35.70%vs35.23%reference is a small descriptive difference; medianstockclosednetR worsened-.18to-.21. All500stocks,unknowncoverage,censoredoutcomes andboundaryclaimsretained. Existingengineandsiteunchanged.20focusedtestsandindependentoutputsreconcile;no validatededge/freshOOS/probabilitycalibration claim.

One prospective-shadow research milestone remains inactive. Product0remaining;collection0/4remaining(0%bycount),notdata-cleanliness. Further feature expansion is paused; review this fixed hypothesis before declaring another test.

## Latest research — chance, cost and shared-capital confirmation complete

[Stock-wise robustness report](http://127.0.0.1:8521/research/confirmation) · [One-page project brief](outputs/research-confirmation-20261228/one-page-report.pdf) · [500-stock scorecard](outputs/research-confirmation-20261228/stock_scorecard.csv).

All five frozen strategies/all500labels retained. Current-campaign5,000conditional year-block tests with199,999resamples yield37raw p<=.05 andzeroHolm/BHpasses. The correction is campaign-only, not calibrated post-selection proof or freshOOS. Actualcostresimulation10,000primaryrows reproducesCENTRALexactly beforeHEAVYstress. All3MRcandidates failHEAVY:AEGISLOGPF.53/24,MUTHOOTFIN.46/44,NEULANDLAB.57/32. No selected-policy stock has completeHEAVYPF>1/min20.

Twentyactualshared-capitalcases use100ktotalcash/25kentry/fourslots,lockedCENTRALearlier-onlyannualadmissions,andalphabetical/reversepriority. CENTRAL/alphabeticalRSI ends₹38,239.37;HEAVY₹27,570.57. Unresolvedcarriedmarksremainreferences,notrealizablevaluebounds. All1,055testscomplete(1,051pass,4optionalnumericsskipped);all6numericaltestsseparatelyPASS. Independentall-outputauditPASSand55oldsource/code/reportpinsunchanged.1,948costboundaryclaimrows/12sharedlockedclaimrowsretained,notcleared.

**One research milestone remains: prospective shadow observation (inactive).** Freeze a future paper protocol before activation; no historical candidate is promoted. Product0remaining;collection0/4remaining(0%bycount),notcleanliness. [Methods and commands](docs/RESEARCH_CONFIRMATION.md). Dated counts below are historical.

## Previous research — simple mean reversion

[Open the RSI(2) study](http://127.0.0.1:8521/research/mean-reversion), also linked from **Backtest results → Mean-reversion study**. All500stocks were tested with one frozen daily long-only pullback rule, unchanged charges/risk/fills and actual earlier-only annual stock selection. AEGISLOG, MUTHOOTFIN and NEULANDLAB pass the descriptive policy PF>1 /20+trade screen; none is a validated edge. Their later results and source/account flags remain visible. Of21stocks selected before2026,only3of20with2026closed trades had PF>1 that year.

[Report](outputs/mean-reversion-20261228/REPORT.md) · [500-stock CSV](outputs/mean-reversion-20261228/stock_scorecard.csv) · [Experiment manual](docs/MEAN_REVERSION_EXPERIMENT.md). All1,042tests and independent all-stock checks passed; all41originaleconomic/source/queuepins and priorfour-arm outputs remain unchanged. Two research milestones remain: chance/multiple-testing/robustness/shared-capital confirmation next, then prospective shadow observation(inactive). Product0remaining;collection0/4remaining(0%bycount), separate from historical quality. Dated milestone counts below are historical and superseded by this current roadmap.

## Previous research — four-arm trend comparison

[Stock-wise results](http://127.0.0.1:8521/research/four-arm-trend) are available through **Backtest results → Four-arm study**. All500stocks were tested with baseline, market, sector-proxy and combined entry gates, plus actual earlier-only annual-selection books. The unchanged model produced4,000primary results and22,000selection rows. No validated edge: every selected-policy arm has zero stocks satisfying PF>1 plus20closed policy trades. Sparse/no-loss samples and unresolved economic boundaries remain explicit. Current industry labels are retrospective; this is not fresh OOS evidence.

[Report](outputs/four-arm-trend-20261228/REPORT.md) · [500-stock CSV](outputs/four-arm-trend-20261228/stock_scorecard.csv). All1,030tests and independent all-stock checks pass. Three research campaign milestones remain: simple mean reversion; chance/robustness/shared-capital confirmation; prospective shadow observation (inactive). Product milestones0; collection0/4remaining(0%bycount), separate from historical quality.

## Local research release verified

Release verification passed for the local research product: cold startup/recovery, source/result reconciliation, fresh and restored-input calculations, request boundaries and backup/restore. All 1,018 tests pass. Four production experiments and every original source/calculation pin remain unchanged. The site is running at http://127.0.0.1:8521/?view=results.

**Zero product milestones remain.** One prospective research milestone remains separate and inactive. Collection milestones: 0/4 remaining (0% by count), not historical-data cleanliness. Intraday still has 188 unresolved paths across 42 stocks; its main path retains 41 unresolved accounts and six exclusions. Delivery retains three trust exclusions. This is conditional research, with no new edge or certified historical-execution claim.

[Open results](http://127.0.0.1:8521/?view=results) · [Release report](outputs/release-verification-20261228/REPORT.md) · [Startup and recovery](docs/RELEASE_RUNBOOK.md) · [Results guide](docs/RESULTS_WEBSITE.md).

Delivery and five-minute long/short results include individual-stock PF/sample filters, trade ledgers, closed-trade P&L, comparisons, exports and durable background controls. All exclusions and unresolved claims remain visible. The release snapshot has 133,686 verified files (19.2 GB), three live SQLite snapshots and a successful isolated restore/recalculation drill. It is a local same-disk copy, with no OS boot service or off-device disaster-recovery certification.

The dated implementation records below retain their original milestone counts; the current roadmap above and MILESTONES.md supersede those historical counts.

## Reliable background execution complete

Delivery and intraday backtests now run through a durable local queue with up to four stock workers, progress, cancellation and checkpoint recovery. Shared cash remains one atomic portfolio task. The coordinator is detached from the site; completed stock calculations survive interruption without duplicate ledger entries. Frozen data/code pins and existing unresolved flags remain intact.

Real-data tests killed/restarted the coordinator, cancelled and resumed a 500-stock intraday run, then verified every stock's output against the synchronous baseline. Delivery and shared-capital ledgers also match. 999 tests passed; independent storage checks verified 1,001 task commits. The coordinator has been left running and idle; no OS boot service was installed.

[Verification report](outputs/background-jobs-20261227/REPORT.md) · [Commands and API](docs/BACKGROUND_JOBS.md). **Background execution is complete; the subsequent results website is now also complete. Release verification remains.** Collection milestones 0/4 remaining (0% by count), separate from historical cleanliness.

## Five-minute intraday long/short backend implemented

The CLI now supports `--engine intraday`, with next-bar execution, independent long-only/short-only/combined accounts, stops, targets, costs and scheduled flatten. Four workers processed all 500 stocks and saved 3,000 stock/path results. Independent verification checked 82,705,800 bars/session gates and replayed 172,180 closed trades plus 188 unresolved claims; 980 tests passed.

Results are **conditional research**, not certified historical execution: 525,470 of 1,102,744 complete sessions pass the conservative raw-NSE OHL consistency gate, which is retrospective selection. Historical shortability remains unverified; strict permission mode produces no trades without evidence. Unresolved paths remain flagged and cannot pass PF filters. No source prices were repaired or rescaled.

[Results and exclusions](outputs/intraday-engine-20261227/REPORT.md) · [CLI and execution contract](docs/INTRADAY_BACKEND.md). The subsequent background-job milestone is now complete; see the current roadmap above. Collection milestones 0/4 remaining (0% by count), not data cleanliness.

## Daily research → delivery backend connected

Published Kite daily closes now feed the existing SMA signal calculation through an explicit, versioned adapter; NSE raw OHLCV still determines sizing, fills, charges and marks. All 500 stocks assessed in parallel: 1,873,261 matched daily observations across 7,397 reset windows. The unchanged baseline integration run processed 497 stocks, excluded three RR instruments and preserved all flags. 963 tests and the independent all-row replay passed. Original active raw dataset remains selected; the hybrid profile is an explicit opt-in.

[Results and limitations](outputs/daily-delivery-20261227/REPORT.md) · [Adapter and commands](docs/DAILY_DELIVERY_ADAPTER.md). The subsequent five-minute engine extension is documented above. Three existing product milestones remain: reliable jobs, results website and release verification. Collection 0/4 milestones remaining (0% by count), not a cleanliness estimate.

## Native Kite data — quality assessment and publication complete

[Full report](outputs/kite-quality-20261227/REPORT.md) · [Stock-wise quality](outputs/kite-quality-20261227/stock_quality.csv) · [Independent checks](outputs/kite-quality-20261227/independent_verification.json).

All 500 stocks were assessed with six offline workers, including full verification and re-parsing of 24,500 source responses. Separate versioned analytical profiles now contain **1,899,275 usable daily observations** and **82,705,800 usable five-minute observations**. Invalid/conflicting data, incomplete/nonstandard sessions and known limitations remain traceable. Three REITs are reference-only; historical intraday eligibility is not certified. Provider-adjusted prices have not been rescaled or automatically activated in the execution engine.

These are conditional single-timeframe research datasets, not certified historical execution inputs. The original raw-NSE backtest dataset remains active and unchanged. See [publication contract](docs/KITE_QUALITY_PUBLICATION.md). Priorities 1–2 are complete; the next recommended task is the daily analytical-to-execution adapter. Three product milestones still remain.

## Current product milestone — data-refresh integration complete

[Refresh manual](docs/DATA_REFRESH_INTEGRATION.md) and [actual verification](outputs/refresh-integration/REPORT.md). Incremental public NSE collection now publishes immutable dataset versions, records source failures, exposes latest observed versus prepared-usable dates, and activates changed content atomically. Backend runs select the active profile and its own updated benchmark; older profiles/results remain available.

Actual refresh:9,000new stock rows,65corporate-action source records,23Nifty50closes; latest observed stocks/index24December2026. Requested25Decemberarchive returned404and remains unavailable.495stocks have prepared windows through24December; BOSCHLTD ends22December andOLAELEC12October because of current action/segment policies;3trusts remain unsupported.944testsPASS; repeated publication is duplicate-free and a fresh universe run completed497stocks/3exclusions.

**Three product milestones remain:** durable background execution(next), results website and release verification. Refresh is currently a synchronous service/CLI action, not a scheduled job or website control. One prospective research milestone remains separately and inactive. Scoped collection0/4remaining(0%by milestone count), with historical uncertainties retained.

## Research track — robustness and shared-capital evaluation completed, 22 December 2026

[Actual stock-wise and portfolio report](outputs/robustness-shared-20261222/REPORT.md). The fixed strategy, allocation, stops, targets and regime rule were unchanged. Four-worker stock analysis produced **1,000 stock/arm rows and 11,000 annual selection rows**; a separate four-worker run executed **36 true shared-capital cases**. No parameter search or favorable outcome filtering.

Of the 49 filtered research candidates, **15 retain individual PF >1 across all six native cost/intrabar paths**; nine have PF >1 in both later periods, but **none has PF >1 plus at least20closed trades in each later period**. Pointwise calendar-year cluster intervals remain descriptive, not adjusted for500-stock selection or proof of future edge. Annual earlier-only selection grows from seven stocks in2016to52in2026; only7of30selected stocks with2026closed trades have PF>1.

The shared-capital evaluation uses ₹1lakhTOTAL, ₹25,000 entry budgets, four economic positions, fees from shared cash, no leverage and no episode cash resets. Earlier-selected control20/regime7cohorts are frozen using2000–2015only, then tested2016–2026. CENTRAL/STOP_FIRST/prior-PFpriority final values: **₹67,747.83control; ₹73,138.75regime**. Every cost/branch/priority case loses capital under the model. No frozen claims occurred in these36paths; open positions remain marked. Different cohorts mean this is an end-to-end policy comparison, not isolated causal proof of regime benefit.

[All-stock results](outputs/robustness-shared-20261222/stock_wise_results.csv); [actual shared stock results](outputs/robustness-shared-20261222/shared_primary_stock_results.csv); [15-name cost-robust research list](outputs/robustness-shared-20261222/cost_robust_research_candidates.csv). Data identity/action/timing/survivorship/cost assumptions remain, index ends20Nov2026and stocks30Nov2026.899testsPASS; independent reviews reconcile stock/period selection and every shared account path, native marks, fees, capacity and causal sizing.

**One research milestone remains: preregistered prospective observation.** The2027–2028reservation remains inactive; completing this historical study is not deployment or live-order approval. Scoped collection0/4remaining(0%by milestone count), not completeness of historical data. No stable forward-positive edge established.

## Earlier collection reviews — 3 December 2026

[Parallel collection batch2](docs/PARALLEL_COLLECTION_B2_20261203.md):4,792labelled BSEquote variants stored;919HindustanZinc cases explained by documented withdrawal/admission evidence (no price fill). Active availability queue18,026cases/112stocks; all18,945originalworkingcases retained.383tests and preservation/export/replay checks pass. Use outputs/parallel-collection-b2-20261203/active_gap_worklist.json.

[Four parallel collection queues](docs/PARALLEL_COLLECTION_20261203.md):4standalone raw-marker BSEquote variants collected,12native evidence payloads added, dated identity findings preserved.378tests and preservation/replay checks pass. Ordinary gap count18,945across113stocks unchanged; calendar question remains open.

[Himadri identity and split evidence](docs/HIMADRI_IDENTITY_SPLIT_20261203.md):3issuer reports+2NSE replies collected; verified2010split ex/record dates and old/new ISIN evidence.372tests and full price-preservation checks pass; no price gaps inferred or closed.

[Issuer capital and identity follow-up](docs/IDENTITY_CAPITAL_FOLLOWUP_20261203.md):12Neuland capital-change records and10annual dividend rows collected;2native sources added.369tests pass. All18,945active stock/date questions remain open; no prices inferred.

[Collection evidence ledger](docs/COLLECTION_DISPOSITIONS_20261203.md): consolidated **321stock-history tickets/34,746reference absences** with source-specific next actions; no inferred missing prices or admission. One failed1995archive retry again returned empty bytes. **365tests** and read-only fingerprint/replay checks pass; **4,725,835observations unchanged**. Collection signoff remains open.

[Historical calendar follow-up](docs/CALENDAR_FOLLOWUP_20261203.md): resolved **4calendar questions (11→7)** using explicit1997holiday and2005closure notices; retained30October1997Muhurat as open. **360tests** and full storage/preservation checks pass; **4,725,835observations unchanged**. Remaining uncertainty is documented, not guessed. One collection milestone remains (**25%bycount**); four research milestones deferred.

[Three label cases and 1999 calendar](docs/FINAL_AE_LABELS_CALENDAR_20261203.md): added **22quotes**, bringing the warehouse to **4,725,835observations**. **357tests**, full storage/preservation and zero-insert replay pass. Exact-label queue: **UTIUS64-CI only (one quote)**; calendar questions reduced **13→11**. Current-security links remain unestablished for the broader53-symbol cohort. One collection milestone remains (**25%bycount**); four research milestones deferred.

### Earlier collection reviews

[AE labels and settlement correction](docs/AE_LABEL_FOLLOWUP_AND_SETTLEMENT_20261202.md): added **144 quotes/31literal-label series**. Warehouse **4,725,813observations**; **352tests**, full storage/preservation and duplicate-free replay pass. Corrected blanket1998AE T+5 metadata with datedWednesdayT+3 and explicit planned-date/unknown-special-session annotations; raw payloads preserved. **4 source labels/23quotes remain unclassified;53current-security links remain unestablished**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Literal historical AE collection](docs/LITERAL_HISTORICAL_AE_20261202.md): added **94 quotes across18 separate dated-label security series**. No current/security-type mapping invented. Warehouse **4,725,669 observations**; **341 tests**, full storage/preservation and duplicate-free replay pass. **35 symbols lack dated source labels;53 current-security links remain unestablished** (different views of the queue). One collection milestone remains (**25% by count**); four research milestones deferred.

[Parallel collection batch 2](docs/PARALLEL_HISTORICAL_COLLECTION_B2_20261202.md): added **15,819 separate BSES/HDFC/ORIENTBANK observations**. Warehouse **4,725,575 observations**; **337 tests**, full storage/preservation and zero-insert replay pass. **117 source OHLC anomalies flagged**. Latest unresolved AE queue **53 symbols /261 rows**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Parallel historical collection](docs/PARALLEL_HISTORICAL_COLLECTION_20261202.md): added **14,145 ARVINDMILL/RANBAXY/CORPBANK quotes** from parallel evidence queues, with rename and merger relationships kept distinct. **107 OHLC anomalies flagged**. Warehouse **4,709,756 observations**; **323 tests**, full source/storage checks and zero-insert replay passed. Latest AE queue **56 symbols / 371 rows**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Merger predecessor collection](docs/MERGER_PREDECESSORS_20261202.md): added **7,531 separate ICICI/IPCL/RELPETRO quotes** reaching 1994, with dated merger cutoffs and **118 raw OHLC anomalies flagged**. No successor price splice. Warehouse **4,695,611 distinct observations**; all **315 tests** and full-batch/storage/preservation checks pass. Latest unresolved AE queue **59 symbols / 642 rows**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Unmapped AE inventory](docs/UNMAPPED_AE_INVENTORY_20261202.md): preserved all **1,150 unresolved quotes / 62 symbols** as source-linked quarantined evidence. Found registered ticker chains for **13 symbols / 196 quotes**, all outside the current constituent snapshot. No price imports or identity-case closures; immutable replay and **309 tests passed**.

[Legacy L&T/Great Eastern Shipping collection](docs/LEGACY_SECURITY_COLLECTION_20261202.md) added **5,596 pre-restructuring quotes in four separate security series**, reaching 1994. Dated exchange notices verify the security breaks; no price splice was applied. **94 raw OHLC anomalies remain flagged**. Warehouse **4,688,080 distinct observations**; **309 tests** and source/storage/preservation/export/replay checks pass. Held-out symbols: **62 remain**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Historical NSE AE segment collection](docs/HISTORICAL_AE_COLLECTION_20261202.md) added **2,162 quotes across 56 separate historical segment series** from reviewed 1998 sources. The seven VSNL AE cases now have a dated series definition; ordinary-stock gaps remain unchanged. Warehouse **4,682,484 distinct observations**; **302 tests** and raw/storage/preservation/export/replay checks pass. One collection milestone remains (**25% by count**); four research milestones deferred.

### Earlier collection reviews

[Saved copper tables completed](docs/COPPER_TABLES_COMPLETED_20261201.md): reviewed all remaining 1964–1968 tables and added **1,761 observations** (point quotes and published range endpoints). All seven 1962–1968 copper tables in this report are now processed. Warehouse **4,680,322 distinct observations**; **295 tests** and source/storage/preservation/export/replay checks pass. One collection milestone remains (**25% by count**); four research milestones deferred.

[Earlier copper quotation batch](docs/HISTORICAL_COPPER_COLLECTION_20261201.md) added **500 reviewed daily producer quotations from 1962–1963**, kept separate from futures. The 1964–1968 tables are saved for transcription review. Warehouse **4,678,561 distinct observations**; 283 tests and source/storage/preservation/export/replay checks pass. One collection milestone remains (**25% by count**); four research milestones deferred.

[Accelerated historical FX batch](docs/ACCELERATED_FX_COLLECTION_20261201.md) added **4,586 observations**: 2,293 earlier ECB indicative EUR/INR quotes (2000–2008) plus 2,293 same-date USD/INR crosses, kept separate from formal reference rates. Warehouse **4,678,061 distinct observations**; 277 tests and source/storage/preservation/export/replay checks pass. One collection milestone remains (**25% by count**); four research milestones deferred.

[Historical calendar amendment batch](docs/CALENDAR_AMENDMENTS_20261201.md) resolved **20 of 33 date questions**; **13 remain**. Reviewed notices now reconcile observed market-date sets in 25 years. Collected 22 primary notices; preserved all price records and 269 tests passed. Warehouse remains 4,673,475 distinct observations. **One collection milestone remains (25% by count); four research milestones deferred.**

[Macro refresh and historical calendar expansion](docs/MACRO_CALENDAR_20261201.md) added eleven older notice years and resolved five prior date questions. Evidence now covers 30/33 years, with 1997 partial; 33 date questions remain across the expanded scope. Four forex observations added; futures volume revisions preserved. Warehouse: 4,673,475 distinct observations. All 269 tests and source/storage/preservation/replay checks pass. **One collection milestone remains (25% by count)**.

[Latest collection batch](docs/COLLECTION_BATCH_20261201.md) added 501 observations: all 500 tracked NSE stocks and the official NIFTY 500 index now reach 30 November. Two 2006 calendar questions resolved; six date questions remain. Warehouse: 4,673,471 distinct observations. Raw-source/storage/preservation/replay checks and 267 tests pass. **One collection milestone remains (25% by count)**.

### Earlier reviews

[Older-calendar and identity batch 2](docs/CALENDAR_IDENTITY_BATCH2.md) added 2006–2009 official calendars and resolved four 2012 session questions. Coverage is now 19/33 years; eight date questions remain across reviewed years. Two issuer identity reviews preserve a Neuland identifier conflict and a later Balkrishna anchor. All 267 tests pass; prices unchanged. **One collection milestone remains (25% by count)**.

[Accelerated calendar and historical-gap batch](docs/PRE2024_CALENDAR_GAP_BATCH.md) added annual notices for 2012–2023. Notice coverage is now 15/33 years; twelve years reconcile exactly and seven date questions remain. A reusable planner groups all 34,746 open stock/date absences into 321 evidence batches. No prices changed; 265 tests pass. **One collection milestone remains (25% by count)**; data/effort percentages are unknown.

[Earlier calendars and progress](docs/NSE_CALENDAR_2024_2025_COLLECTION.md) added 2024–2025 notice registries. All 722 collected NSE market dates across the three reviewed years match, with 265 tests passing. Price history is unchanged. Collection milestones: **25% remain by count (1 of 4)**; actual missing-data and effort percentages remain unquantified.

[NSE calendar evidence](docs/NSE_CALENDAR_COLLECTION.md) collected four official 2026 notices and added source-backed holiday/special-session handling to archive requests. The 224 observed NSE dates through 27 November match the reviewed request calendar. All 265 tests pass; original 404 evidence and all price observations are preserved. Older calendars remain unverified.

[VSNL / Tata Communications review](docs/VSNL_HISTORY_REVIEW.md) checked 1,804 archives and reproduced 1,199 quotes. The issuer offer document corroborates 78 weekly fields and the six-month volume total. Of 605 equity gap dates, 598 lack a reviewed identifier row and seven contain excluded AE-series rows. No prices were added or changed.

[Minda historical-source review](docs/MINDACORP_HISTORY_REVIEW.md) checked 808 raw archives, reproduced 341 quotes and reconciled 60 issuer monthly-table fields. Earlier NSE dealings permission and later formal listing are recorded separately. No new daily price was recovered; 412 unexplained dates remain open. Existing observations are unchanged.

[NSE stock/index tail](docs/NSE_TAIL_REFRESH_20261130.md) added 1,503 observations: all 500 priced constituents and the NIFTY 500 index now reach 27 November. Fixed omitted REIT rows when a recorded membership snapshot lacks its series field, requiring exact ISIN matches for RR. All 259 tests, raw-field/storage/preservation/export and cached-replay checks passed. A 24 November archive 404 remains recorded without inventing a session.

[Bounded forex/commodity refresh](docs/MARKET_REFRESH_20261130.md) added 16 dated observations through 27 November across seven series. Five historical futures-volume revisions are retained alongside earlier values; price fields are unchanged. All prior versions, full storage, raw-source reproduction, exports and cached replay passed. A 1,040-series coverage inventory records each actual cutoff. Stock/history definition gaps remain open.


[Annual USGS copper history](docs/USGS_COPPER_ANNUAL_COLLECTION.md) added 242 nominal/constant-dollar values covering 1900–2020, with year-only periods and source-cell provenance. Daily copper coverage remains unchanged. All 257 tests and source/storage/preservation/replay/API/export checks passed.

[Current gold/silver chart history](docs/PERTH_CHART_HISTORY_COLLECTION.md) added 21,912 Bid/Mid/Offer observations through 26 November 2026. Chart and older daily-average prices remain separate because their overlap differs. All 254 tests and source/storage/preservation/replay/live export checks passed; mass-unit/time definitions remain under review.

[Gold/silver quote expansion](docs/PRECIOUS_METALS_HISTORY_COLLECTION.md) added 87,906 daily-average bid/ask observations: AUD from 1975 and USD from 1991, through 2021. Mass-unit/time definitions and two anomalous quote cells remain explicit review limits. All 249 tests and source/storage/preservation/replay/export checks passed.

[Daily oil spot expansion](docs/OIL_SPOT_HISTORY_COLLECTION.md) added 18,689 verified EIA/FRED observations: WTI from 1986 and Brent from 1987, through 24 November 2026. They remain separate from futures and monthly benchmarks. All 242 tests, source/storage/preservation/replay and API/export checks passed.

[Separate-exchange coverage review](docs/CROSS_EXCHANGE_COVERAGE.md): all 498 mapped BSE histories have processed requests. Of 34,746 NSE internal observation absences, 22,868 have separate BSE quotes, six have BSE quarantines and 11,872 have no collected BSE row. Earlier BSE quotes exist for 178 instruments. These are availability findings, not certified continuous histories. Independent checks and 236 tests pass; no prices were added or spliced. One collection milestone remains open; four research milestones are deferred.

## Working order

1. Define the simulation contract and hand-calculated examples.
2. Implement a small deterministic engine and independent reference checks.
3. Validate real-data provenance, price adjustments and historical universe limitations.
4. Implement a fixed baseline strategy and reproduce its trades independently.
5. Add leakage-resistant walk-forward evaluation and a trial register.
6. Produce reproducible research reports, uncertainty estimates and robustness checks.

See [MILESTONES.md](MILESTONES.md) for acceptance criteria and [docs/DECISIONS.md](docs/DECISIONS.md) for unresolved design choices.

## Structure

| Folder | Purpose |
|---|---|
| `src/backtests/` | Synthetic execution engine and separate entitlement-accounting prototype |
| `tests/` | Calculation, accounting and leakage checks |
| `data/fixtures/` | Small synthetic datasets with known expected outcomes |
| `data/raw/` | Immutable source data and accompanying provenance |
| `outputs/` | Generated run artifacts and trade ledgers |
| `docs/` | Assumptions, design decisions and audit evidence |

## Status

**Current priority: public-data collection only.** [Dated unit mapping follow-up](docs/BSE_UNMATCHED_REVIEW.md) added3,459 observations for BAGMANE,BIRET,EMBASSY using exact dated BSE archive ISINs. Separate BSE coverage now498instruments/2,320,507 observations; warehouse 4,542,702 distinct observations. All498mapped histories request-processed,0pending windows. Raw/source/storage/preservation audits and229tests passed. BSE/CDSL retain verified NSE histories without unsupported BSE mappings; DUMMYHEG is an evidenced index placeholder. Full historical coverage remains uncertified.

Earlier collection passes:  The [collection warehouse](docs/PUBLIC_DATA_COLLECTION.md) now stores current NIFTY 500 histories, gold/silver/oil/copper series and USD/INR/EUR/INR references, with per-source earliest dates and explicit gaps. Open [Data collection](http://127.0.0.1:8521/?view=collection). Collect/update with `scripts/collect_public_data.py`; inspect/export with `scripts/collection_report.py`. Engine/strategy development is deferred. [Dated symbol-history recovery](docs/SYMBOL_HISTORY_COLLECTION.md) added 248,133 raw observations across 95 instruments; a subsequent [archive-gap audit](docs/GAP_EVIDENCE_COLLECTION.md) retained 2,830 previously quarantined raw observations with explicit OHLC anomaly flags. The warehouse now contains 2,222,195 distinct series/date observations. Independent raw and storage verification passed. All 195 tests pass.

A dedicated [Backtests site](site/README.md) now runs at **http://127.0.0.1:8521/** with Workspace 2.0's visual style and its own local backend. Start it with `python3 /home/parikshith/Documents/Backtests/site/server.py`. Dashboard, data loading, validation, Study lab and saved run history use the real pipeline. All 148 tests pass; historical execution admission is unchanged.

The reusable [daily-stock data foundation](docs/DATA_PIPELINE.md) supports symbol resolution, public NSE pulls, offline imports, immutable sources, validation/quarantine and requirement-checked study handoffs. Start with `scripts/market_data.py`. Live ITC and stored Reliance inputs were verified; all 136 project tests pass. This component does not remove the historical execution admission gates below.

At the user's request, the first stock is NSE: RELIANCE. A separate data-only collection obtained 7,706 daily observations from 29 November 1995 to 20 November 2026 and official corporate-action records. The earlier BSE lifetime history is incomplete. See [Reliance data collection report](docs/reliance/DATA_COLLECTION_REPORT.md).

The [initial post-2000 verification](outputs/reliance-verification-2026-11-23/VERIFICATION_REPORT.md) was followed by [additional source reconciliation and entitlement accounting](outputs/reliance-followup-2026-11-23/FOLLOWUP_REPORT.md). All 6,686 records now have archival comparisons; open/high/close/previous-close/volume match on every date. A low-price conflict on 10 July 2017 and one turnover-rounding observation remain documented. The six earlier Yahoo disagreements are corroborated in favour of NSE on their disputed fields. Session dates reconcile against official index history plus a confirmed special session.

A strict entitlement-accounting prototype and policy are implemented. The [daily simulation contract](docs/SIMULATION_CONTRACT.md), 14 hand-calculated execution scenarios and minimal synthetic execution engine are complete. [Dividend/bonus replay](docs/EVENT_REPLAY_VALIDATION.md) adds six fixed paths; [demerger replay](docs/DEMERGER_REPLAY_VALIDATION.md) adds five. The [rights lifecycle](docs/RIGHTS_LIFECYCLE_VALIDATION.md) is now [connected to execution](docs/RIGHTS_EXECUTION_VALIDATION.md), verifying shared cash/reserves, converted inventory and paid subscription costs. All 121 project tests pass. Child trading/final bundle cost attribution and mixed corporate-event replay remain open. The [33-event registry](docs/reliance/EVENT_ADMISSION_REPORT.md) and [older dividend reconciliation](docs/reliance/OLDER_DIVIDEND_RECONCILIATION.md) preserve source and date gaps. The dataset is **not yet admitted for strategy backtesting** pending historical policies, dated costs/settlement and source resolution. No historical strategies or walk-forward studies have been run. Four implementation milestones remain.

## Boundaries

- No live orders or broker-account actions.
- Do not change the existing website or mentorship files.
- Do not copy personal broker records, portfolio holdings, credentials or tokens here.
- Existing engine code may be inspected later, but is not an independently verified reference.
- No strategy parameter is selected merely because it improves the historical result.
- Clearly distinguish hand-calculated fixtures, synthetic proxy studies, historical tests and live observations.

## OS migration and Codex recovery

See [OS transition plan](docs/OS_TRANSITION_PLAN.md) and [Codex handoff](docs/CODEX_HANDOFF_OS_TRANSITION.md). Git alone does not include the local datasets and complete execution results.
