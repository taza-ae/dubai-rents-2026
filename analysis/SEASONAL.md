# Reproduce seasonal and district counts

Run `seasonal.py` with Python 3.9 or later. It uses the standard library and reads only the Dubai Land Department [Rent Contracts](https://data.dubai/en/l/468586) files. It runs locally and writes aggregate CSVs only. Keep the original 11 gzip CSV parts of each release in a separate folder, with their original names. The dates below refer to the filenames, which may differ from download dates. A newer extract cannot reconstruct an older release.

## Run

With the 29 December 2026 release, this command rebuilds four complete tables and the 16 rows of the seasonal audit for that date.

```sh
python3 -B seasonal.py data/2026-12-29 --output latest --check published
```

To rebuild all 80 rows of the seasonal audit, supply all five archived releases.

```sh
python3 -B seasonal.py data/2026-12-01 data/2026-12-11 data/2026-12-22 \
  data/2026-12-24 data/2026-12-29 --output full --check published
```

Replace the example folder names with local paths. Choose a new or empty output folder. The optional `--check` reads the published CSVs only after calculation. It compares every field, in order, for the releases supplied. Without the archives, run `python3 -B -m unittest -v test_seasonal` to test the rules on synthetic data.

## Counting rules

Count by contract start date. Keep residential units labelled Flat or Studio with one property or a blank property count. Annual rent must be AED 8,000–3,000,000, area at least 18 m² and annual rent per square foot AED 15–700, all inclusive. Use 10.7639 square feet per m². Read parts in numerical order and preserve row order within each part.

- **seasons.csv** counts new starts from the 29 December release. Compare January–February, March–May, June–August and September–November separately. December is omitted every year. Percentages compare 2026 with 2025.
- **seasonal-audit.csv** repeats these periods for each release. Keep the first qualifying New row per contract ID from 1 January 2019 through 30 November 2026, then apply each subsample separately. The annual sample counts terms of 365 or 366 days including both endpoints. The person sample uses the exact tenant label Person. The ex_studio sample excludes type Studio and any subtype containing “studio” regardless of case.
- **district-breadth.csv** compares September through November with the same months one year earlier. The year column gives the later year. For this and the next two tables, use the 29 December release and retain the first qualifying row per ID across New and Renew from 1 January 2019 through 28 December 2026 before selecting autumns. Each DLD area ID must reach the stated minimum of new starts in each autumn. Subgroup comparisons use the same area set. An increase is strictly positive. The median gives each area equal weight. Gains and losses are sums of positive and negative changes within that row’s area set.
- **districts-100.csv** ranks areas with at least 100 new starts in each of autumn 2025 and autumn 2026 by the change in new starts. The final four columns show renewal and combined counts for the same areas in each autumn. The table omits smaller areas. Citywide shares require the full sample.
- **repeated-values.csv** groups new starts by DLD area ID, studio status, unrounded area in square metres and unrounded annual rent. At each threshold, remove a group from both years if it meets or exceeds that count in either autumn separately. Monthly rows use the same exclusions. Zero retains all contracts. The two_pairs test removes only Al Mararr non-studios at 70 m² and AED 40,000 or AED 45,000. The Al Mararr test removes area ID 339 entirely. Shared values do not establish duplicate contracts.

The seasonal and district counting rules produced the same citywide new-start totals for all 24 autumn months in the 29 December files.
