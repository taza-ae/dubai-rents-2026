# Data guide

Taza Research · Dubai · 30 December 2026

[Study](STUDY.md) · [Machine-readable catalogue](catalogue.json) · [Reproduction instructions](analysis/README.md) · [Licence](LICENSE.md)

## Six-month comparison

[Download the 90 windows](data/six-month.csv) · [Monthly source](data/monthly.csv) · [Calculation](analysis/rolling.py)

The additional file is derived from the 43-table base release. The start and end months are inclusive. Each numeric column sums the same field in six consecutive rows of monthly.csv. The three main measures count qualifying new leases, renewals and both combined. The four alternative columns report new rows before filtering, qualifying new leases of 365 or 366 days, new leases naming individuals, and new leases excluding studios. These alternatives overlap.

The 90 overlapping windows cover the 95 complete months from January 2019 through November 2026. Each contract is counted by start date. Adjacent windows share five months. The record holds for qualifying new leases and for the subset lasting 365 or 366 days. The earlier peak remains higher when studios are excluded, when the sample is restricted to individuals or when raw rows are counted before screening. The register was extracted on 29 December and late registrations can change the ranking.

## Finding a table

Rows refer to aggregate observations. The same contracts appear in multiple summaries and sensitivity checks. Do not add the row counts across files to estimate the number of leases. Missing values are blank. Percentages are expressed in percentage units. Annual rents and amounts are in AED unless stated otherwise.

| File | Rows | Contents | Rebuild with |
|:--|--:|:--|:--|
| [six-month](data/six-month.csv) | 90 | Rolling periods from monthly totals | [rolling](analysis/rolling.py) |
| [monthly](data/monthly.csv) | 95 | 95 months of new and renewed leases | [reproduce](analysis/reproduce.py) |
| [autumn](data/autumn.csv) | 8 | September to November counts in eight years | [reproduce](analysis/reproduce.py) |
| [segments](data/segments.csv) | 8 | Studio, tenant, geography and duration checks | [reproduce](analysis/reproduce.py) |
| [seasons](data/seasons.csv) | 4 | New leases in four calendar windows | [seasonal](analysis/seasonal.py) |
| [seasonal-audit](data/seasonal-audit.csv) | 80 | Seasonal totals by release and eligibility rule | [seasonal](analysis/seasonal.py) |
| [vintage-months](data/vintage-months.csv) | 72 | Changes in the set of contracts in each month | [revisions](analysis/revisions.py) |
| [vintage-autumn](data/vintage-autumn.csv) | 6 | Both autumns as seen in each release | [revisions](analysis/revisions.py) |
| [revisions-public](data/revisions-public.csv) | 6 | 2026 autumn totals at each of six observations | [context_tables](analysis/context_tables.py) |
| [autumn-checks](data/autumn-checks.csv) | 80 | Record tests after geography and repeated-term exclusions | [autumn_checks](analysis/autumn_checks.py) |
| [district-breadth](data/district-breadth.csv) | 35 | Gains and losses across administrative areas | [seasonal](analysis/seasonal.py) |
| [districts-100](data/districts-100.csv) | 77 | 77 DLD areas with at least 100 new starts in both autumns | [seasonal](analysis/seasonal.py) |
| [repeated-values](data/repeated-values.csv) | 32 | Recurring combinations of area, size and rent | [seasonal](analysis/seasonal.py) |
| [areas](data/areas.csv) | 15 | 15 neighbourhoods in the matched rent sample | [reproduce](analysis/reproduce.py) |
| [bedrooms](data/bedrooms.csv) | 4 | Typical gaps by number of bedrooms | [reproduce](analysis/reproduce.py) |
| [switches](data/switches.csv) | 3 | Groups switching between lower, equal and higher new rents | [reproduce](analysis/reproduce.py) |
| [sensitivity](data/sensitivity.csv) | 6 | Matched group thresholds with and without November | [reproduce](analysis/reproduce.py) |
| [moving](data/moving.csv) | 32 | Rent gaps exceeding hypothetical costs | [matched_checks](analysis/matched_checks.py) |
| [size](data/size.csv) | 12 | Sensitivity to differences in median area | [matched_checks](analysis/matched_checks.py) |
| [medians](data/medians.csv) | 14 | Observed and reweighted medians for city and matched samples | [lease_mix](analysis/lease_mix.py) |
| [composition](data/composition.csv) | 8 | How the two contract types divide between price groups | [lease_mix](analysis/lease_mix.py) |
| [subgroups](data/subgroups.csv) | 190 | Annual rents by bedroom count and neighbourhood | [lease_mix](analysis/lease_mix.py) |
| [omit_project](data/omit_project.csv) | 10 | Range after excluding one project at a time | [lease_mix](analysis/lease_mix.py) |
| [project-mix](data/project-mix.csv) | 10 | Raw and standardised annual rents | [matched_checks](analysis/matched_checks.py) |
| [one-bedroom-checks](data/one-bedroom-checks.csv) | 8 | Eight tests of one-bedroom eligibility | [matched_checks](analysis/matched_checks.py) |
| [one-bedroom-coverage](data/one-bedroom-coverage.csv) | 4 | One-bedroom coverage before and after matching | [one_bedroom](analysis/one_bedroom.py) |
| [one-bedroom-weights](data/one-bedroom-weights.csv) | 8 | Eight common project distributions | [one_bedroom](analysis/one_bedroom.py) |
| [completed-projects](data/completed-projects.csv) | 11 | Number of registered project completions | [reproduce](analysis/reproduce.py) |
| [completion-link](data/completion-link.csv) | 3 | New autumn contracts linked to completed projects | [reproduce](analysis/reproduce.py) |
| [project-timing](data/project-timing.csv) | 33 | Autumn contracts by month of project completion | [reproduce](analysis/reproduce.py) |
| [partition](data/partition.csv) | 3 | Breakdown of new contracts by completion timing | [reproduce](analysis/reproduce.py) |
| [contract-values](data/contract-values.csv) | 36 | Face value and annual amount in AED | [reproduce](analysis/reproduce.py) |
| [lease-values](data/lease-values.csv) | 24 | Contribution of volume and average amounts to value changes | [lease_values](analysis/lease_values.py) |
| [indices](data/indices.csv) | 35 | Annual rent and sale price indices excluding off-plan sales | [merge_indices](analysis/merge_indices.py) |
| [first-21-days](data/first-21-days.csv) | 36 | Constant day-of-month window including early December | [merge_indices](analysis/merge_indices.py) |
| [comparisons](data/comparisons.csv) | 30 | Price changes between comparable windows | [merge_indices](analysis/merge_indices.py) |
| [rent-indices](data/rent-indices.csv) | 23 | Official changes alongside the Taza rent model | [merge_indices](analysis/merge_indices.py) |
| [rent-checks](data/rent-checks.csv) | 138 | Three rental model specifications | [rent_checks](analysis/rent_checks.py) |
| [sale-checks](data/sale-checks.csv) | 429 | Sales screens and partial-month checks | [sale_checks](analysis/sale_checks.py) |
| [city](data/city.csv) | 22 | Apartment lease starts, taxis and Dubai International | [context_tables](analysis/context_tables.py) |
| [city-quarters](data/city-quarters.csv) | 10 | Year-on-year changes in housing and transport | [city_quarters](analysis/city_quarters.py) |
| [metro-stations](data/metro-stations.csv) | 53 | Station entries in Q2 and Q3 | [metro](analysis/metro.py) |
| [quarterly-output](data/quarterly-output.csv) | 18 | Real GDP and selected sectors in millions of AED | [economic_output](analysis/economic_output.py) |
| [residents](data/residents.csv) | 15 | End-of-day resident population estimates | [context_tables](analysis/context_tables.py) |

## Input guide

The final rent extract is dated 29 December 2026. The six archive directories also cover the 23 November and 1, 11, 22 and 24 December releases. For exact replication, match the release dates in the filenames. The latest download can contain revised observations.

| Input key | Dataset |
|:--|:--|
| Six dated folders | [Ejari rental contracts](https://data.dubai/en/l/468586) |
| 29 December folder | [Completed and other registered projects, 1 December](https://data.dubai/en/l/467654) |
| 29 December folder | [Real estate transactions](https://data.dubai/en/l/470061) |
| levels | [Official residential rent index](https://data.dubai/en/l/250159075) |
| monthly_change | [Monthly change in residential rents](https://data.dubai/en/l/250124720) |
| annual_change | [Annual change in residential rents](https://data.dubai/en/l/248985492) |
| airport | [Dubai International passenger movements](https://data.dubai/en/l/726710) |
| taxis | [Taxi fleet and trips by operator](https://data.dubai/en/l/469849) |
| metro | [Metro station entries](https://data.dubai/en/l/726514) |
| population | [Dubai Population Now](https://data.dubai/en/population-now) |
| gdp | [Quarterly GDP at constant prices](https://data.dubai/en/l/726117) |

The population calculation uses the archived [population clock response](https://data.dubai/o/dda-population-clock/v1.0/population-live). The interactive online clock changes over time. The RTA carrier file is dated 24 December 2026. Public DDSE series were checked on 30 December. For rental and transaction estimates, the accompanying scripts state the eligibility rules and rounding steps.

## Reading the fields

**1.** Dubai Land Department. Rent Contracts, https://data.dubai/en/l/468586, 29 December 2026. Files monthly and autumn count unique contracts. In monthly, same_month_last_year_pct is the annual percentage change in new leases alone. The final three fields in monthly identify new starts lasting 365 or 366 days, those naming an individual and those excluding studios. These groups overlap. The columns marked rows_before_screen count rows before price, size and duplicate checks. The main filter keeps residential flats and studios recorded as a single unit or with unit count blank, floor area at least 18 square metres, annual rent AED 8,000–3,000,000, annual rent per square foot AED 15–700. The first and last full months are January 2019 and November 2026. Dates are inclusive.

**2.** Segments splits autumn counts by recorded tenant type, studio status, term and area. Categories overlap. A term includes both endpoints. The 112 common areas have new leases each autumn. The top three are the areas with the largest absolute year-on-year increase in 2026. Revisions-public recounts the same 2026 period in six snapshots. The 23 November extract covers a partial month. The five December extracts show how the count changed after November ended.

**3.** Dubai Land Department. Real Estate Projects, https://data.dubai/en/l/467654, 1 December. Completed-projects counts distinct projects across types with status FINISHED by reported completion month. Of 70,717 new starts in autumn 2026, 36,341 matched a project by number and registered area regardless of its completion year. Within this group, 4,825 leases began on or after a project completion in 2026. Project-timing describes that smaller subset. Arabic project names also agreed on the 4,825 linked same-year records. Project completion is not a handover date for a particular apartment.

**4.** Areas, bedrooms, switches and sensitivity compare both autumns. The project lookup for areas, moving and subgroups is analysis/districts.csv in the research repository. In moving, All includes groups outside the 15 neighbourhoods. Switches uses 2025 for rows and 2026 for columns. The higher-to-lower cell contains 401 groups and the lower-to-higher cell contains 10. The matched sample covers 31,314 of the 149,248 autumn 2026 contracts. A group requires at least five contracts of each type in each autumn unless a different threshold is given. Bedrooms 0 means studio. Gap is the median of the differences in annual medians in AED, new minus renewal, across groups. Cheaper counts negative differences. Equal medians are ties. Flipped_down goes from positive to negative and flipped_up the reverse. PSF uses annual rent divided by rounded square feet. The alternative excluding November uses September and October in both years. The area list covers only the 15 eligible neighbourhoods also in the Taza yield study, https://taza.ae/research/dubai-net-yields-2026/.

**5.** Dubai Land Department. Real Estate Transactions Details, https://data.dubai/en/l/470061, 29 December. Rental models use log annual rent for the entire unit. The separate sales model uses log sale price per square foot. All use project-by-bedroom group and calendar month effects. One-month groups are uninformative. Rentals need a project number. Sales can fall back to area and building name, exclude off-plan registrations and require eligible units of at least 18 square metres and AED 150–20,000 per square foot. The sales series does not require proof of an earlier sale. The weighted geometric mean from December 2025 to February 2026 is 100. Windows in comparisons use observation-weighted log levels. First-21-days refits using days 1–21 of every month. December is provisional.

**6.** DDSE residential unit series in rent-indices, base 2024. Levels https://data.dubai/en/l/250159075, monthly https://data.dubai/en/l/250124720, annual https://data.dubai/en/l/248985492. The Taza columns are separate estimates. The final column gives the difference between official annual rates in percentage points.

**7.** City compares each series with its own prior year. DXB passenger movements are arrivals plus departures, https://data.dubai/en/l/726710. Taxi trips are RTA carrier totals, https://data.dubai/en/l/469849. Blank cells indicate missing comparisons. May 2025 taxi data were unavailable. The March 2026 taxi report is dated 30 March. November figures duplicate October for every carrier and are excluded.

**8.** Project-timing groups each year's January to November completions by month and counts linked autumn leases beginning on or after completion. Partition assigns every new autumn lease to exactly one row category. Linked_without_prior_completion includes later or unconfirmed completion dates. Unmatched records cannot be assigned to older or newer homes.

**9.** Contract-values reports the sum of registered contract amounts and, separately, the sum of annualised rents in AED. The 365–366-day selection uses inclusive start and end dates. Annualised rent and cash actually received are different concepts. January–November figures include the autumn months.

**10.** Seasons compares like calendar periods, counting new leases only. Seasonal-audit repeats this calculation for five December releases and four overlapping samples. All includes studios, annual restricts terms to 365 or 366 days inclusive, person selects the recorded tenant type Person, and ex_studio omits leases labelled Studio in the type or subtype. Each period compares 2026 with 2025 in the same release. The months in revisions-public use a different set of releases, including a partial November.

**11.** Moving counts groups where the median renewal rent less the median new rent strictly exceeds the hypothetical one-off cost in AED at the top of each column. A tie gives no first-year saving. Size limits the percentage difference between group median sizes by contract type in both years. These are group comparisons, not individual offers.

**12.** Dubai Population Now, https://data.dubai/en/population-now. Residents uses end-of-day estimates available on 30 December, including revised earlier observations. The last point is 29 December. Population change includes births, deaths and net migration. For historical totals see https://data.dubai/en/l/1904428.

**13.** Dubai Data and Statistics Establishment, https://data.dubai/en/l/726117. The headline GDP series is at constant market prices. Sector growth compares real output in the same periods of 2025 and 2026. The series used here ends in June 2026.

**14.** District-breadth covers DLD areas with at least the indicated number of new contracts in both autumns. Districts-100 lists the 77 with at least 100 in each of 2025 and 2026. Net is the change in new contracts and delta_combined also includes renewals. Source area names may differ from neighbourhood labels on the interactive map. The four largest increases are ranked across all areas. The change in all other areas includes those below the threshold.

**15.** Repeated-values tests the effect of dropping every combination of registered area, studio flag, floor area and annual rent observed at least 20, 50, 100, 250 or 500 times in either autumn. A combination that meets the threshold is dropped in both years. The two_pairs rows exclude the two 70-square-metre non-studio combinations in Al Mararr priced at AED 40,000 and AED 45,000 a year. Al Mararr rows exclude that entire DLD area. Zero is the published baseline with no additional exclusion. This is a sensitivity test. Repeated terms do not establish duplication.

**16.** Monthly revisions can be traced in revisions-public. September and October 2026 together had 104,781 starts including renewals, against 102,371 in 2025. The November totals were 44,467 and 48,576. In releases dated 1 and 29 December, November 2026 renewals moved from 19,317 to 23,949.

**17.** Project-mix reports pooled and fixed-composition medians for the same matched contracts. For group g, its weight is its autumn 2025 and autumn 2026 count across both types combined divided by total counts in the relevant comparison. Each observation in a year and contract type receives that group weight divided by the number of leases in its group in that year and type. This is a descriptive reweighting. It cannot make individual units identical or isolate an effect of renewing. Gaps are new minus renewal. The mix chart presents the one-bedroom example.

**18.** Medians, subgroups and composition show the observed and weighted comparisons. In the mix column, both uses four cells per group, two contract types in each of the two autumns. Equal gives every group equal weight. Year labels select that year's volumes as common weights. Omit_project drops each matched project in turn and reports the range of differences. In the composition table, the prior autumn pooled median defines the price threshold. It is used for illustration only.

**19.** One-bedroom-checks changes one or more eligibility rules and recomputes each project’s weight using the remaining contracts in both years. Minimums apply separately to each type in each autumn. Person uses the tenant category and 365–366 days count both endpoints. The 100-square-foot check compares groups defined by both project and size band.

**20.** One-bedroom-coverage counts all eligible one-bedroom starts, those with a project number and the subset with at least five contracts of each type per project per autumn. One-bedroom-weights keeps the same 374 projects and contracts while changing the weight assigned to each project. All pools both contract types and years, equal gives every project the same weight, a year alone uses both contract types from that year and the remaining labels select one type and year. Amounts are annual AED. The autumn 2026 unweighted medians were AED 72,000 for new leases and AED 70,000 for renewals.

**21.** Lease-values independently checks the nominal amounts in contract-values. For each period and contract type, the change in count times the average of the two means plus the change in mean times the average of the counts equals the change in total. Means are arithmetic. The full contract value covers its entire agreed period, even past 2026.

**22.** Metro-stations compares fare gate entries, https://data.dubai/en/l/726514. Red and Green line records are summed at the shared stations. The improvement flag compares year-on-year growth rates for the second and third quarters from the unrounded counts. Counts are entries and can include repeat travellers.

**23.** Dubai Department of Economy and Tourism. Dubai Consumer Confidence Index, Q3 2026, 9 December 2026, https://www.dubaidet.gov.ae/en/research-and-insights/dubai-consumer-confidence-index-q3-2026. The Personal Financial Index on page 10 moved from 112 to 135. Survey design and sample are on pages 16 and 17. This is a 23-point change in sentiment.

**24.** Vintage-autumn recalculates the full September to November comparison for both years in each release. The combined shortfall narrowed by 8,042 between 1 and 29 December. The 2026 total rose by 8,298 and the 2025 total by 256. Each release has its own set of project and bedroom groups meeting the minimum of five contracts of each type in each autumn. The median gaps are annual AED for new leases less renewals. The 23 November release predates the end of the season.

**25.** Vintage-months compares each month and type with the preceding release in the table. An ID entering or leaving that cell may reflect a correction or a change in coverage. The records do not show when each contract first entered the register. We have no matching December 2025 snapshot to compare reporting at the same interval after November.

**26.** Autumn-checks uses identical calendar windows in each year from 2019 through 2026 and repeats the test in five releases. Outside_339 removes Al Mararr. Outside_four removes areas 339, 526, 330 and 409 in every year. These were the largest year-on-year gains in September to November in the final release. We selected them after observing the results. The test shows where growth was concentrated. It does not estimate demand in their absence.

**27.** The below rows in autumn-checks exclude matching combinations of DLD area, studio status, floor space and annual amount from every year if the count reached the specified threshold in any single year. For the shorter window, only September and October contribute to the threshold. This eight-year screen is stricter than the two-year test in repeated-values. It examines whether the record survives, without implying any lease was invalid. Previous_high is the largest count from 2019 through 2025 under the same rule.

**28.** Plot-concentration reports annual changes in the number of new leases, by start month and for the whole autumn. Dubai total includes the four named areas and all other areas. The November count is provisional.

**29.** For local coverage, districts-100 includes both autumn totals by type for each area. The area_id column gives the Land Department code. For example, https://taza.ae/research/press/dubai-rents-2026/?dld=445#local selects Jabal Ali First. Replace 445 with another code from this table to link to that area. The areas are administrative units. Do not substitute the name of a nearby development.

**30.** City-quarters compares April through June and July through September with the same months of 2025. Combined means new leases plus renewals. Metro counts are entries. DXB adds arrivals and departures at Dubai International, excluding the separate transit field. Movements may include the same person more than once. Each series uses its own year-earlier denominator. Do not add the third quarter to the autumn total because September appears in both.

**31.** Quarterly-output gives real output in AED millions as published by the Dubai Data and Statistics Establishment, https://data.dubai/en/l/726117. Market-price GDP includes net taxes on products. Basic-price GDP excludes them. Figures may differ by AED 0.01 million when rounded components are added. The first-half sum at market prices rounds to AED 473 billion, down 2.3% in line with the 28 October release, https://www.digitaldubai.ae/newsroom/news/dubai%27s-gdp-reaches-aed473-billion-in-h1-2026. Sector figures are already included in GDP. They are not measures of employee earnings. Only the first two quarters of 2026 were available on 30 December. We calculated percentage changes directly from the levels.

**32.** The 29 March quotation comes from the official English text published by the Government of Dubai Media Office. It concerns the UAE. Housing findings are by Taza Research. The UAE Ministry of Foreign Affairs reported the 28 February attacks and the 30 December phone call. The latter account describes a conversation. It does not announce a peace agreement.

**33.** Dubai’s Public Debt Management Office published the 2027–2029 budget announcement on 13 December 2026. AED 119.086 billion is planned expenditure for 2027 alone. The 54% share covers the combined economy, infrastructure and transport allocation. Neither figure is a spending target for housing alone.

**34.** Rent-checks compares three models. Annual uses the annual amount rounded to an AED. Annual_per_sq_ft divides the original annual amount by the original floor area in square feet. Annual_person_365_366 uses annual rents on contracts naming an individual and lasting 365 or 366 days inclusive. Screened_count is the full monthly count after the unit, amount, floor space and ID checks. Identifiable_count additionally requires a project and a recognised bedroom count, including studios. Used_count counts observations in groups spanning at least two months in that specification. Prior_year_used_count is for the same month one year earlier. Rates here use unrounded month effects.

**35.** Sale-checks shows the monthly sales index under three coverage rules. Main includes residential and hospitality units. Residential_named requires residential use and a recorded project number or building name. Residential_project requires residential use and a project number. Eligible, project_number, hospitality and missing_name_and_id describe the common pool before these additional restrictions. Used_count is specific to each fitted sample. Day_limit zero excludes December 2026. Other values truncate every month at the stated day. No missing project and building combination occurred in the screened sales.

**36.** Growth plots the annual changes for Units - New and Units - Renew from November 2025 to November 2026, taken from the DDSE columns of rent-indices. The gap in July was 0.03 percentage points in favour of renewals, rising to 3.02 in November. A growth rate cannot establish which group had a higher rent level. The DDSE series and the Taza estimates have different coverage and methods.

## Additional files

The six plot tables under graphics/ are compact extracts for the charts. They are separate from the 43 analytical tables. The 99 rows of [renewal-example.csv](renewal-example.csv) represent hypothetical offers. They should never be combined with observed leases. See [the editorial guide](PRESS.txt).
