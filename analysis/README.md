# Reproduce Dubai apartment lease statistics

Taza Research · December 2026 · Python 3.9+ · Standard library only

## Run

1. Obtain the original gzip CSV parts for [Rent Contracts](https://data.dubai/en/l/468586) (29 December 2026, 11 parts) and [Projects](https://data.dubai/en/l/467654) (1 December 2026, one part) from Dubai Land Department via Data Dubai. Extract any outer archive. Keep the .csv.gz filenames and use one release per dataset. Later extracts may include late registrations and corrections.
2. Put all parts in one local directory. From this folder, run the command below. Replace the paths with your own. The script reads the files locally and writes aggregate tables to a new or empty directory. Allow roughly 2 GB of free memory.

```sh
python3 -B reproduce.py /path/to/archives --output results --check /path/to/published/csv
```

For a quick offline test without any archives, run `python3 -B -m unittest -v test_reproduction`.

Omit `--check` to calculate without a reference copy. With it, each generated value must match its published counterpart. The two monthly index files and comparisons include only rental columns or rows. In rent-indices.csv the script reconstructs only the Taza series. Sales require separate transaction archives. The script does not fetch files, send records or write individual leases.

## Checks for this release

- January 2019 to November 2026 covers 95 complete months. New leases peaked at 25,134 in October 2026, just above September's 25,065.
- Autumn 2026 had 70,717 new contracts and 78,531 renewals. In 2025 the counts were 62,514 and 88,433.
- The five-contract threshold yields 790 project and bedroom groups across 498 projects and 64,306 leases in the two autumns. New median rents were lower in 72 groups in 2025 and 485 in 2026. The median gap moved from +AED 6,000 to −AED 2,000.
- The register links 4,825 new autumn 2026 leases to 115 projects completed that year by the lease start date. Of those, 4,433 began in projects completed before September. See project-timing.csv and partition.csv. A lease start does not establish when someone moved.

## How to read the tables

Monthly counts use the first qualifying row per contract ID in filename and row order. The unit screen retains residential flats and studios with one unit or an empty unit count. Annual rent must be AED 8,000–3 million, area at least 18 m² and annual rent per square foot AED 15–700. Before-screen columns count rows after the unit screen and before price, area and ID checks. The corresponding field in segments.csv counts distinct new IDs. Its common-area column includes only the 112 registered areas with at least one qualifying new lease in each of the eight autumns. Autumn is September through November. Contract length includes both endpoints.

In contract-values.csv, annual_rent_aed sums annualised amounts. The contract_value_aed column sums the stated value for each full contract term. Neither measure tracks cash receipts. The script uses the original decimal amounts for both totals, counts missing values separately and distinguishes all durations from contracts lasting 365 or 366 days.

For comparisons, group by project number and bedroom count. Count studios as zero bedrooms. Drop unrecognised bedroom labels from these comparisons. Round rent to whole dirhams and area to square feet after screening. In each group, subtract the renewal median from the new-contract median. Give each qualifying group equal weight. Test thresholds of 3, 5 and 10 contracts in each of the four season and contract-type cells, with and without November. Bedroom tables omit categories with ten or fewer qualifying groups.

The project completion check joins on project number and registered area. Project names in Arabic provide an additional check. For the 15 neighbourhoods, districts.csv maps public project codes to Taza map areas. This editorial geography differs from administrative districts. To reproduce only the official-input calculations, run the scripts without this lookup. This omits only areas.csv.

Rental indices use separate log annual rent models for new and renewed contracts, with project-by-bedroom and monthly fixed effects from January 2024. Groups observed in a single month carry no identifying information. Rebase to the observation-weighted mean log level from December 2025 through February 2026. For display, index levels are saved to seven decimal places and then formatted to five. December 2026 appears only in comparisons restricted to the same early days in each month. These are Taza estimates. The official rental indices, passenger and taxi figures and earlier release snapshots require additional sources.

The three additional monthly columns count overlapping subsets of new contracts. The annual-term subset includes terms of 365 or 366 days counting both endpoints. The individual subset requires the tenant category Person. The non-studio subset excludes the Studio type and any subtype containing “studio”. From March through August 2026, the annual-term subset was down 1,404 and the individual subset down 975 year on year. September alone added 3,567 and 3,186 respectively.

## Additional analyses

[Seasonal and district checks](SEASONAL.md) cover the five release dates, including the sensitivity of monthly rankings to contracts with repeated floor areas and annual rents.

For the pooled and weighted median comparisons run the following in this directory with the 29 December release. The optional project lookup supplies the neighbourhood breakdown.

```sh
python3 -B lease_mix.py --archives /path/to/rent-parts --districts districts.csv --output mix-results
python3 -B -m unittest discover -v
```

The resulting tables are medians.csv, composition.csv, subgroups.csv and omit_project.csv. In medians.csv and subgroups.csv, observed counts each contract once. The common mix labelled both gives each group its share of all qualifying contracts over both autumns. A lease receives that share divided by the number of contracts in the group for its year and contract type. The weighted median is the first rent to reach half the total weight. At an exact half the two middle rents are averaged. The alternative mixes use equal group weights or contract totals from one reference year. Compare pooled and adjusted estimates on the same leases.

To reproduce the 374-project interactive comparison, run `python3 -B one_bedroom.py --archives /path/to/rent-parts --output one-bedroom-results`. The script generates one-bedroom-coverage.csv and one-bedroom-weights.csv with eight project weight choices. Each choice applies the same distribution to both kinds of lease.

Use `python3 lease_values.py /path/to/rent-parts --check /path/to/contract-values.csv --output lease-values.csv` to reconcile face values and annual amounts, and split nominal changes between counts and means.

The station comparison uses [Metro ridership by line](https://data.dubai/en/l/726514), release dated 30 December 2026. Run `python3 metro.py /path/to/metro_ridership_lines_2026-12-30_10-17-21_0001.csv.gz metro-stations.csv`. Each row compares Q2 and Q3 with the corresponding quarter of 2025.

## Rights

[MIT](LICENSE) covers the code. Credit Taza Research for the derived geography and published tables under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original data remain subject to their source terms.

### Reading changes in the register

Run `python3 -B revisions.py nov23 dec01 dec11 dec22 dec24 dec29 --output revisions` from this directory. Replace the six example directory names with the corresponding local 2026 Rent Contracts releases, in ascending order. Each directory must contain all 11 gzip parts for that date in their original order and naming. Use a fresh output directory. The default scans one release at a time. Higher worker counts use more memory. The 23 November file covers an unfinished month. Compare the five December releases to assess revisions after the end of November. A single available release can reproduce its row of totals but has no prior snapshot for changes.

`vintage-months.csv` counts qualifying IDs by month of contract start and registration type. An ID entering or leaving a cell can reflect an edit, an eligibility change or a change in coverage. Neither the entry date in the register nor the reason for the change is observed. `vintage-autumn.csv` sums both years separately inside each release. The differences subtract 2025 from 2026. Each release also gets its own matched sample, with at least five contracts per registration type in each autumn for a given project number and bedroom category. The two median gaps are annual AED, new less renewal, giving one vote to each eligible group. The set of eligible groups can change. These comparisons do not estimate a reporting delay. We have no equivalent December 2025 release for a comparison at the same reporting age.

### Is the autumn high sensitive to geography, repeated terms or the inclusion of November?

Run `python3 -B autumn_checks.py dec01 dec11 dec22 dec24 dec29 --output autumn-checks.csv`. Replace the directory names with the five complete 2026 releases as described above. Use a new output file. Each release is independent. Each sample compares the same months in all eight years. Every count is a number of new leases by start date.

* The baseline includes all qualifying areas. The geographic checks omit DLD area 339, then separately omit areas 339, 526, 330 and 409. These four had the largest full-season increases in 2026 over 2025 in the 29 December release. This selection is retrospective and fixed for all releases.
* Each below row excludes combinations of DLD area ID, studio flag, floor area and annual AED rent seen at least that many times in one or more of the eight years, within the specified window. All years lose the same combinations. The rule is recomputed for September and October alone. This differs from the two-year sensitivity check in repeated-values.csv. Repeated terms are not evidence of duplicate contracts.
* The two change columns use 2025 as the comparison. The previous high is the maximum for that row in 2019 through 2025. The final column subtracts that high from the 2026 total.

### Quarterly comparisons

To regenerate city-quarters.csv, run `python3 -B city_quarters.py data city-quarters.csv` with the directory containing monthly.csv, city.csv and metro-stations.csv. Each of the two quarters is compared with the same three months a year earlier. The quarterly growth rates use the sums of counts. We omit taxis here because the carrier file has no May 2025 observations. The third quarter and the autumn window both include September.

To regenerate quarterly-output.csv, run `python3 -B economic_output.py source.csv.gz quarterly-output.csv` using the quarterly constant-price GDP table from [Dubai Data and Statistics Establishment](https://data.dubai/en/l/726117) as available on 30 December 2026. The script also accepts a plain CSV or the original data array within the public JSON response. A given activity, year and quarter is counted once. Conflicting duplicates stop processing. Units are millions of AED at constant prices. Compare the first two quarters separately with the corresponding 2025 quarter and sum the levels for a first-half comparison. Market-price GDP includes net taxes on products. The article uses this series for consistency with the official first-half release. Basic-price GDP is provided separately. Growth is calculated from source levels and rounded once to one decimal place. The selected activities are components of GDP.

### Checking the official and project-based rent series

The [official level](https://data.dubai/en/l/250159075), [monthly change](https://data.dubai/en/l/250124720) and [annual change](https://data.dubai/en/l/248985492) are separate DDSE datasets. Download the reports available on 30 December 2026. Supply them below in that order as plain CSV, gzip CSV or the original JSON response. The script checks for conflicting repeated observations. The rates are taken directly from the official tables. Rounded published levels need not reproduce the rates exactly.

```sh
python3 -B official_indices.py levels.csv.gz monthly-change.csv.gz annual-change.csv.gz results/indices.csv rent-indices.csv
python3 -B rent_checks.py /path/to/rent-parts rent-checks.csv
python3 -B sale_checks.py /path/to/transaction-parts sale-checks.csv
```

Use the monthly rental index output from reproduce.py as the fourth input to official_indices.py. Rent-checks uses the same eleven Rent Contracts files and base screen as reproduce.py. It fits each specification separately. The main model uses **whole-unit annual rent** to the nearest AED. The per-square-foot variant divides the unrounded annual amount by the original square metres times 10.7639. The final variant restricts the whole-unit model to Person contracts of 365 or 366 days, inclusive. Identifiable count requires a project and a recognised bedroom category before variant-specific filters. Used count includes only records from groups appearing in at least two months of the fitted sample. An index group can contribute even when it appears in just one of the two months being compared. It contributes through other months. Rates in rent-checks use full-precision effects and can differ in the last decimal place from changes recalculated from displayed levels.

### Reproducing the sales columns

Use both original [Real Estate Transactions Details](https://data.dubai/en/l/470061) parts dated 29 December 2026. Sale-checks uses recorded price per square metre divided by 10.7639, rounded to the nearest AED per square foot after applying the screen. It keeps sales of units with positive worth, at least 18 m² of area, AED 150 to 20,000 per square foot and Residential or Hospitality use. It removes non-residential subtype labels listed in sale_checks.py, then keeps the first eligible row per transaction ID. It excludes off-plan registrations and requires a recognised bedroom count, pooling five through seven bedrooms. The main grouping uses project number or, when missing, area ID and building name. The two alternative models require residential use, with the stricter one also requiring a project number.

The main series with day limit 0 or 21 supplies price_index and price_observations in indices.csv or first-21-days.csv respectively. The seven-decimal levels are shown to five places in those tables. For comparisons.csv, use each model's own limit and compute the observation-weighted mean log index in each window. Subtract the earlier mean from the later mean, exponentiate, subtract one and multiply by 100. Use zero for full months, and 10, 15 or 21 for the November–December checks. Eligibility counts describe the common pool before model-specific coverage rules. The series excludes off-plan registrations but does not require evidence of an earlier sale.

### Rebuilding the combined tables

To create the complete versions of indices.csv, first-21-days.csv, comparisons.csv and rent-indices.csv, use a fresh destination folder and the inputs from the steps above.

```sh
python3 -B merge_indices.py results sale-checks.csv levels.csv.gz monthly-change.csv.gz annual-change.csv.gz combined --check /path/to/published/csv
```

Here results is the initial rental output from reproduce.py. The next three files after sale-checks.csv are the DDSE level, monthly change and annual change reports in that order. The optional check compares every field against the four published tables.

## Recreate the six-month series

From the repository root, use Python 3.9 or later. The supplied monthly counts are sufficient for this step.

```sh
python3 -B analysis/rolling.py data/monthly.csv six-month-check.csv
```

The script checks that the months are consecutive and each total equals new leases plus renewals. The first window covers January through June 2019. The last covers June through November 2026. Use the row twelve positions earlier to calculate a change from the same months of the preceding year. The overlapping windows are descriptive comparisons and cannot be added together.

## Rebuild all 44 published CSVs

Use Python 3.9 or later. All scripts use the standard library and local files. The calculation reads archived inputs from your own storage. It does not download records or require a network connection. Do not commit the archives or local path settings. Keep them outside this checkout.

1. Copy [inputs.example.json](inputs.example.json) to a private folder as inputs.json. Paths are relative to that file. Absolute paths also work.
2. Supply six separate directories of eleven Rent Contracts parts each. Use the dates in the filenames, including the unfinished 23 November release. The final directory must also contain the single Projects part of 1 December and both Transactions parts of 29 December. Keep their original names. The directory may contain other datasets but only one release of each input.
3. Use the three official residential unit index reports for levels, monthly and annual changes. For airport traffic and GDP, supply the DDSE data from 30 December. These five reports can be CSV, gzipped CSV or the original JSON object containing the data array. For the metro and taxi series use the original gzip CSVs. For population supply the archived Dubai Population Now response containing populationLivePeriodDatas. See [source links and field notes](../DATA.md).
4. Choose a new output directory. From analysis/, run the following commands.

```sh
python3 -B -m unittest discover -v
python3 -B rebuild.py /path/to/inputs.json /path/to/results --check ../data
```

The one-command build runs sequentially by default. Add `--jobs 4` on a machine with enough memory for four concurrent scans. The results/data directory contains all 43 base tables and six-month.csv. The intermediate directory contains only aggregate calculations. With `--check`, the comparison starts after the final table has been written. It checks row order, column names, missing values and numeric equality without a tolerance for rounding differences. A later Data Dubai extract may give different results, even for completed months. When a historical extract is unavailable, the archived CSVs and the offline tests remain usable. The offline tests alone do not recreate the register.

To compare an existing reconstruction, run `python3 -B compare_release.py /path/to/results/data ../data`. To run just the supplementary checks on the final Rent Contracts release, use `python3 -B matched_checks.py /path/to/rent-parts /path/to/new-folder`. This builds moving.csv, size.csv, project-mix.csv and one-bedroom-checks.csv.

### Specific conventions

- The matched checks use rounded annual rents and rounded square feet after the initial screening. A moving bill of AED 5,000 leaves a positive saving only when the median renewal exceeds the new median by more than AED 5,000. Exact ties have a separate column. The size check compares median area on new leases with median area on renewals in each autumn. Both must pass the same tolerance.
- In the one-bedroom size-band test, integer division by 100 groups floor areas from 700 through 799 square feet together, for example. Each retained project and size band requires at least five observations in each of four cells. The one-bedroom scenarios rerun the weighting after each restriction.
- The taxi series counts each operator once per month. Identical duplicates in April 2025 are collapsed. Missing May 2025 observations leave the May 2026 growth rate blank. March 2026 is dated 30 March. The October and November carrier values repeat across all five operators, so the comparison ends in October. Dubai International passenger movements sum arrivals and departures and exclude transit.
- Revisions-public.csv lists all six extracts for the 2026 autumn. Vintage-months.csv retains both autumns. The population table uses the end-of-day observation at 24:00 and compares calendar dates only when both appear in the snapshot.
