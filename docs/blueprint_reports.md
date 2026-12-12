# Hong Kong Lying Flat research blueprint

Use the [canonical dataset](../data/master_data.json) for observations, the [research brief](master_brief.md) for editorial framing and the [design tokens](design_tokens.json) for publication styling. Cite the data year, population and unit beside every exhibit. Use the publication year separately where it differs from the data year. Preserve missing observations as blanks and round only for display.

## Master Excel database

Run from the project directory on Windows.

```powershell
$env:PYTHONPATH = (Resolve-Path .pylibs).Path
python scripts/build_excel.py
python scripts/verify_excel.py --save-calculated
```

The [builder](../scripts/build_excel.py) reads the canonical JSON and writes [HK_Lying_Flat_Master_Database.xlsx](../reports/HK_Lying_Flat_Master_Database.xlsx). The verifier uses desktop Excel to recalculate a disposable copy. The optional flag publishes Excel’s saved values alongside the live formulas. The six tabs use Georgia titles, Calibri tables, charcoal headers, paper striping and a crimson alert for entries above the PRH income cap.

| Worksheet | Tables, formulas and charts |
| --- | --- |
| `1_Executive_Dashboard` | Eight live headline values drawn from housing, labour and survey data. Four live indicators follow in C20:C23. Income cliff gap = 2025 ages 15–24 median earnings − 2026/27 one-person PRH income cap. Unemployment multiplier links to the ages 20–24/overall result. Demographia change = latest multiple ÷ MAX(2019–2025 multiples) − 1. Fertility change = 2025 TFR ÷ 2015 TFR − 1. The executive summary box frames the figures alongside the sampling and QPS caveats. |
| `2_Housing_PRH_SDU` | Demographia multiples and ranks, RVD price and rental indices, PRH income and asset limits, general waiting times and QPS backlog, plus SDU benchmarks. Within each RVD series, change = current index ÷ 2019 index − 1. For PRH limits, YoY = current ÷ prior − 1. Raw gaps stay blank. Calculated comparisons with missing inputs or zero denominators show `n.a.`. The SDU/overall area ratio is 11.0 ÷ 40.0 = 27.5%. A native line chart references D8:D14. A horizontal bar chart references C90:C92, which links to the PRH limit and the two C&SD youth wage medians. |
| `3_Wages_Labour_Demographics` | C&SD earnings excluding foreign domestic helpers (FDHs), the income cliff comparison, unemployment, weekly working hours, fertility, first marriage ages and net migration. Earnings growth = 2025 ÷ 2015 − 1. CAGR = (2025 ÷ 2015)^(1 ÷ elapsed years) − 1. The income comparison subtracts the linked HK$13,230 cap. IF on income ≤ cap flags whether an earnings benchmark meets the income test. Lingnan expenditure has a numerical comparison and an inapplicable income-test label. The unemployment ratio divides ages 20–24 by ages 15+ and retains gaps. A native column chart references fertility in C59:C65. |
| `4_Youth_Surveys_14` | Native table for S01–S14 with study title, year, organization, sample size, population, methodology, exact percentage, secondary findings and hyperlinked source. COUNTA counts IDs and SUM adds reported sample sizes. Participant overlap is possible. AVERAGE, MIN and MAX use S01–S03. The workplace headline AVERAGE uses S11–S13, which cover burnout and quiet quitting. ID-based INDEX/MATCH lookups keep the cohorts fixed when rows are sorted. Both averages are unweighted summaries of study headlines. The HKFYG negative life outlook series follows. |
| `5_East_Asia_and_Policies` | Five-region matrix covering local terms, triggers, behaviors, housing and welfare links, and institutional responses. Six HKSAR intervention entries pair program measures with empirical critiques. |
| `6_Sources_and_Caveats` | Full citations and DOI/URL links for A01–A10, ten cultural glossary entries with source-language spellings and pronunciation, and all five methodological limitations. |

## Academic and public exhibition deck

Use a 16:9 canvas, Georgia titles and Calibri labels. Use paper backgrounds, charcoal text, housing teal for market series and crimson for the PRH cap. Keep distinct units in separate panels and label bars from zero. Use the same slide order for both audiences. Put short citations on the slide and full references with survey methods in the speaker notes or exhibition companion material. Where the dataset supplies an organization homepage, label it as the publisher link.

| Slide | Argument and exhibit | On-slide citation and scope |
| --- | --- | --- |
| 1. Opting Out in a Hyper-Dense City | Title and two evidence callouts. Hong Kong’s 14.1× housing multiple and 59.7% pessimism about upward mobility frame the investigation. | Demographia 2026 edition, Q3 2025. HKFYG S07, late 2025 fieldwork. |
| 2. What counts as lying flat? | Evidence map connecting self-identification, stated willingness, workload boundaries and perceived mobility. Add cohort and question labels. | A01–A02, S01–S03, S07, S12. Study definitions and samples differ. |
| 3. Three questions, three cohorts | Horizontal dot plot for YWCA 27.0%, SoCO 23.0% and HKPH 30.5%, each with question and sample size. Beside the plot, report the 69% SoCO and 59.1% HKPH responses against the form of withdrawal asked about in each study. | S01–S03. Cohort observations with limited generalizability. |
| 4. The global affordability ranking | Chronological line chart for the 2019–2025 Demographia multiple. Annotate the 23.2× peak and 14.1× endpoint. Separate data years from report editions. | Demographia 2020–2026 editions. Use the canonical series year and the 16-year ranking context. |
| 5. Prices fell, rents recovered | Two aligned RVD panels showing percentage change from each index’s 2019 level. Label 2025 values of 290.1 for prices and 196.7 for rents. Leave visible gaps for missing years. | Rating and Valuation Department, 2019–2025. Each index is rebased using its own baseline. |
| 6. The one-person PRH income cliff | Horizontal earnings bars with a vertical cap reference. Annotate the HK$2,570 gap from the HK$15,800 ages 15–24 median. Show Lingnan expenditure as a separate benchmark marker and identify the UGC mean and JIJIS advertised midpoint by type. | HKHA 2026/27 limits, C&SD Table 210-06314A, Lingnan/Oxfam S06, JIJIS and UGC. A03 on public housing and savings. |
| 7. Space and cost in subdivided units | Area-proportional rectangles for 11.0 m² SDU median and 40.0 m² overall median. Mark 8.0 m² BHU minimum and show all-SDU and one-person rent burden as separate annotated values. | C&SD 2021 Census, Housing Bureau SDU and BHU benchmarks. Scope the overall median to Hong Kong dwellings. |
| 8. Two views of the public housing queue | Plot reported waiting times with a break between traditional AWT and composite CWT. Beside it, show the separate QPS snapshot of 80,600 applicants and the annual quota cap. | HKHA, End-2024 to Q3 2026. General CWT excludes non-elderly singles in QPS. |
| 9. Earnings rose while youth unemployment stayed higher | Two panels. Plot observed C&SD earnings by age and unemployment by age, with a 4.0× callout for ages 20–24 versus overall in 2025. Preserve missing age-specific rates. | C&SD Tables 210-06314A and 210-06401. LegCo A10. |
| 10. Long hours, burnout and quiet quitting | Show the 40-hour C&SD median and the over-48-hour comparison in one panel. Use separate, labelled bars for Jobsdb younger-worker burnout and Randstad Millennial quiet quitting. | C&SD Table 210-06312, Kisi, S11–S13 and A07–A08. Hours, burnout and disengagement use different populations and definitions. |
| 11. Pessimism alongside agency | Line chart for HKFYG negative life outlook in 2020, 2023 and 2025. Put the 59.7% mobility pessimism, 80.3% sense of usefulness and 83.5% support for lifelong learning beside the trend. | S07. Context from S05 and S09. A06 for the relative-deprivation framework. |
| 12. Marriage intentions and family formation | TFR line across observed years and paired median first-marriage ages. Show marriage and childbearing intentions in a separate panel. | C&SD demographics and HKFYG S08. Intentions and population rates use different measures. |
| 13. How adaptation looks in Hong Kong | Four illustrated examples using the glossary. Cover public-housing lying flat, slasher work, northbound consumption and runology. Use a signed bar inset for migration windows with no attribution to any one motive. | Cultural glossary, C&SD migration windows, S03, S06 and A01, A04. |
| 14. Hong Kong in regional context | Five-row matrix showing Hong Kong, Mainland China, Japan, South Korea and Western economies. Compare institutions and behaviors with qualitative labels. | Canonical comparative matrix, A02, A07 and A09. Terms are context-specific. |
| 15. Housing policy and who it reaches | Policy matrix for LPH, BHU and HOS/WSM/Starter Homes. Pair each design measure with its target group and limitation. | Canonical policy entries, Housing Bureau, HKHA and URA. A03 and A05 for related housing research. |
| 16. Youth pathways and their reach | Matrix for the Youth Development Blueprint, GBA Youth Employment Scheme and Youth Hostel Scheme. Pair offers and eligibility with the dataset’s critiques. | Canonical policy entries, HYAB, Labour Department, A09 and A10. |
| 17. Try the housing arithmetic | Walk through the calculator with a wage benchmark. Show cap distance, SDU rent burden and the illustrative deposit budget. Introduce the six-question diagnostic as an editorial exercise. | HKHA, C&SD, Demographia, S03, S06, S07 and S12. Label the scenario inputs beside the estimates. |
| 18. What the evidence supports | Close with cohort-specific withdrawal, the housing cliff and the distinction between QPS and the general queue. Show a compact methodology panel and point to the workbook for the complete bibliography. | S01–S03, HKHA and the five canonical limitations. Workbook carries S01–S14 and A01–A10. |

## Website calculator and diagnostic

Load [quiz_engine.js](../web/quiz_engine.js) as a browser script. The exhibition calls `window.HKLyingFlatEngine.calculateHousingCliff(inputs)`, `getDiagnosticQuestions()` and `scoreDiagnostic(answers)`, using question IDs as keys in the answer object. Use `calculateHousing(inputs)` for numeric results and source IDs. The diagnostic also accepts an array of answer IDs in question order. The module makes no network requests. Currency inputs are nonnegative HKD numbers with at most two decimals. Supply age in whole years and hours between zero and 168.

### Housing arithmetic

| Output | Calculation and interpretation |
| --- | --- |
| PRH limit distances | With monthly income I and current savings S, display I − HK$13,230 and S − HK$295,000. Positive means above the relevant cap. Equality meets the entered-amount threshold. Current savings supply a partial proxy for net assets. The Housing Authority assesses full eligibility on its applicable definitions. |
| Reverse Meritocracy Dead Zone | Flag HK$13,230 < I ≤ HK$35,000. The upper bound is an editorial scenario supplied in the brief. It carries no mortgage-approval implication. An income at HK$13,230 passes the income screen. |
| Rent burden | With monthly rent R, compute R ÷ I and display the signed percentage-point differences from 37.9% for one-person SDUs and 32.0% for all SDUs. If I is zero, mark these comparisons unavailable. |
| Illustrative ownership target | Apply the 14.1× 2025 Demographia multiple to 12 × the C&SD overall 2025 median monthly earnings of HK$22,200, yielding a HK$3,756,240 price proxy and a HK$375,624 deposit at 10%. Demographia uses household income. This scenario substitutes individual earnings because the dataset supplies no corresponding household median or observed price for a private 40 m² flat. Present 40 m² as an overall Hong Kong dwelling-area reference. |
| Living-cost comparison and saving capacity | Display I − HK$16,789, the difference from the 2023 Lingnan/Oxfam mean for sampled working youth aged 18–29 earning below HK$20,000. The expense floor is max(R, HK$16,789). This assumption avoids adding rent on top of an aggregate benchmark without a component breakdown. Monthly saving = max(0, min(10% × I, I − expense floor)), with the rate allowance rounded down to cents. The 10% saving ceiling is an illustrative budget setting. |
| Years to the deposit | Remaining deposit = max(0, HK$375,624 − S). Divide by 12 × monthly saving. Return zero when savings cover the deposit, and leave the horizon unavailable if there is a shortfall and monthly saving is zero. Hold earnings, costs and prices fixed and omit fees, returns, interest and mortgage payments. |
| Age and weekly hours | Show the corresponding 2025 earnings median for ages 15–24 or 25–34 and whether the user’s age falls within Lingnan’s 18–29 range. Hours output gives signed gaps from the C&SD 40-hour median excluding FDHs and the ILO 48-hour benchmark. The excessive-hours flag requires strictly more than 48 hours. Attribute the 29.9% comparison to Kisi’s Hong Kong full-time worker measure. |

### Six-question orientation diagnostic

Ask about a PRH-related pay rise, extra work, rising living costs, learning, housing plans and the priority between competing goals. Each question gives one response per profile. A selected response adds one point to its associated profile. The highest score leads. For a tie, show all leaders and use the latest answer among the tied profiles, beginning with the stated priority, to select the leading description. Scores summarize the six choices. Profile descriptions and tie rules are editorial and have no validated psychometric weights or population estimates.

| Orientation | Survey context |
| --- | --- |
| Strategic Minimalist / Quiet Opt-Out | S03 found 30.5% would consider PRH-linked lying flat. S12 reported 45.0% of Millennials had quiet quit. [HKPH](https://www.hkph.org) · [Randstad Hong Kong](https://www.randstad.com.hk) |
| Pragmatic Striver Under Strain | S06 reports HK$16,789 in average monthly living costs. S07 records 59.7% pessimism about upward mobility. S12 supplies workplace boundary context. [Lingnan and Oxfam](https://commons.ln.edu.hk/ccrd_report/4) · [HKFYG](https://www.hkfyg.org.hk) · [Randstad Hong Kong](https://www.randstad.com.hk) |
| Border-Arbitrage & Slasher Adapter | S06 supplies the budget context for seeking other work arrangements. A04 examines residential preferences of young professionals in Hong Kong and Shenzhen. The glossary defines slasher work. [Lingnan and Oxfam](https://commons.ln.edu.hk/ccrd_report/4) · [Ma, Chan and van Ameijde](https://www.doi.org/10.55412/12.03) |
| Traditional Mobility Pursuer | S03 reports 59.1% would not cut pay for PRH. S07 reports 80.3% feel useful and 83.5% value lifelong learning. [HKPH](https://www.hkph.org) · [HKFYG](https://www.hkfyg.org.hk) |

Run `node --test scripts/test_quiz_engine.cjs` to check source parity, calculator boundaries and the diagnostic.
