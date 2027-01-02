# Dubai heads into 2027 with a record rebound in new apartment leases

**Taza Research** · Dubai, United Arab Emirates · 30 December 2026 · v1.2.0

**It took Dubai one summer to make up the ground it lost in spring. Then came its busiest autumn in eight years, with 70,717 new apartment leases, up 13.1% year on year.**

[Read the illustrated study](STUDY.md) · [Explore the numbers on Taza](https://taza.ae/research/press/dubai-rents-2026/) · [Download the six-language press kit](https://taza.ae/research/press/dubai-rents-2026/taza-dubai-2026.zip)

In September, Dubai set a monthly record for new apartment leases. In October, the city broke its own record.

Dubai recorded 70,717 new apartment leases from September to November 2026, up 13.1% year on year. The increase of 33,089 from spring to autumn was the largest in eight years of records. Renewals fell 11.2% year on year, taking the autumn total down 1.1% to 149,248. The figures are provisional.

![Spring, summer and autumn changes in new apartment leases](graphics/seasons-en.png)

<details>
<summary>Compare spring and autumn in all eight years</summary>

| Year | March to May | September to November | Increase in new leases |
|:--|--:|--:|--:|
| 2019 | 37,658 | 41,655 | +3,997 |
| 2020 | 28,526 | 52,037 | +23,511 |
| 2021 | 49,462 | 65,289 | +15,827 |
| 2022 | 49,685 | 56,304 | +6,619 |
| 2023 | 45,074 | 55,815 | +10,741 |
| 2024 | 43,235 | 55,422 | +12,187 |
| 2025 | 45,029 | 62,514 | +17,485 |
| 2026 | 37,628 | 70,717 | +33,089 |

Each year compares new apartment leases starting in September through November with those starting in March through May. The increase is measured in contracts. Seasonal patterns and a low spring base affect the comparison. The autumn count was 13.1% above autumn 2025. New leases include moves within Dubai. [Seasonal counts](data/seasons.csv) · [Monthly data](data/monthly.csv)

</details>

## The six months that set a record

![Dubai recorded 126,570 new apartment leases from June through November 2026.](graphics/six-month-en.png)

[All 90 periods](data/six-month.csv) · [Monthly records](data/monthly.csv) · [Reproduce the calculation](analysis/rolling.py) · [Chart credit](captions-en.txt)

| Apartment contracts starting in June through November | 2025 | 2026 | Year on year |
|:--|--:|--:|--:|
| New leases | 110,927 | 126,570 | +14.1% |
| Renewals | 166,620 | 154,450 | −7.3% |
| Both | 277,547 | 281,020 | +1.3% |

The previous high for new leases was **123,139** from September 2021 through February 2022. The new high is 3,431 above that mark. The increase in all contracts was smaller because renewals fell by 12,170 year on year.

<details>
<summary>How sensitive is the record to the choice of contracts?</summary>

The 90 overlapping windows cover the 95 complete months from January 2019 through November 2026. Each contract is counted by start date. Adjacent windows share five months. The record holds for qualifying new leases and for the subset lasting 365 or 366 days. The earlier peak remains higher when studios are excluded, when the sample is restricted to individuals or when raw rows are counted before screening. The register was extracted on 29 December and late registrations can change the ranking.

| June to November 2026 | Count | Rank across all 90 periods | Rank among eight June to November periods |
|:--|--:|--:|--:|
| New leases in the main sample | 126,570 | 1 | 1 |
| New leases lasting 365 or 366 days | 114,372 | 1 | 1 |
| New leases naming an individual | 90,894 | 2 | 1 |
| New leases excluding studios | 95,969 | 2 | 1 |
| New rows before screening | 129,275 | 3 | 1 |
| Renewals | 154,450 | 27 | 3 |
| New leases and renewals together | 281,020 | 5 | 1 |

Rank 1 means the highest number of starts. The samples overlap. [See the field definitions](DATA.md#six-month-comparison).

</details>

## Editions for newsrooms

All six editions report the same figures. Each includes short news copy, a stand-alone feature, the full text and 15 publication-size graphics. Every chart record links to the matching passage, an aggregate CSV and the underlying public sources. The two-page PDF and the data dictionary are in English.

| Interactive edition | Text for publication | Graphics and credits |
| --- | --- | --- |
| [English](https://taza.ae/research/press/dubai-rents-2026/) | [News](news-en.txt) · [Feature](feature-en.txt) · [Study](article-en.txt) | [Captions](captions-en.txt) · [Chart data](charts-en.json) · [Six-month chart](graphics/six-month-en.png) |
| [العربية](https://taza.ae/research/press/dubai-rents-2026/ar/) | [News](news-ar.txt) · [Feature](feature-ar.txt) · [Study](article-ar.txt) | [Captions](captions-ar.txt) · [Chart data](charts-ar.json) · [Six-month chart](graphics/six-month-ar.png) |
| [Русский](https://taza.ae/research/press/dubai-rents-2026/ru/) | [News](news-ru.txt) · [Feature](feature-ru.txt) · [Study](article-ru.txt) | [Captions](captions-ru.txt) · [Chart data](charts-ru.json) · [Six-month chart](graphics/six-month-ru.png) |
| [Deutsch](https://taza.ae/research/press/dubai-rents-2026/de/) | [News](news-de.txt) · [Feature](feature-de.txt) · [Study](article-de.txt) | [Captions](captions-de.txt) · [Chart data](charts-de.json) · [Six-month chart](graphics/six-month-de.png) |
| [Français](https://taza.ae/research/press/dubai-rents-2026/fr/) | [News](news-fr.txt) · [Feature](feature-fr.txt) · [Study](article-fr.txt) | [Captions](captions-fr.txt) · [Chart data](charts-fr.json) · [Six-month chart](graphics/six-month-fr.png) |
| [हिन्दी](https://taza.ae/research/press/dubai-rents-2026/hi/) | [News](news-hi.txt) · [Feature](feature-hi.txt) · [Study](article-hi.txt) | [Captions](captions-hi.txt) · [Chart data](charts-hi.json) · [Six-month chart](graphics/six-month-hi.png) |

## The spring shortfall disappeared over the summer

In April, Dubai recorded 3,041 fewer new apartment leases than a year earlier. Every month from June through November then finished ahead of the same month in 2025. September and October were the first two months in the series to exceed 25,000 new starts.

| September to November | 2025 | 2026 | Change | Year on year |
|:--|--:|--:|--:|--:|
| New leases | 62,514 | 70,717 | +8,203 | +13.1% |
| Renewals | 88,433 | 78,531 | −9,902 | −11.2% |
| **All apartment leases** | **150,947** | **149,248** | **−1,699** | **−1.1%** |

All three counts remain provisional. On 1 December the register put the shortfall at 9,741 contracts. Four weeks later, [revisions to both years](data/vintage-autumn.csv) had reduced it to 1,699. The autumn high for new leases held in [all five December extracts](data/autumn-checks.csv). Across January to November, the combined count rose 0.2% to 494,736.

We count qualifying Ejari contracts by start date. The sample covers residential flats and studios with one unit recorded or the unit count left blank. A tenant moving to another building in Dubai can generate a new lease. A contract count cannot tell us how many people arrived in the city.

## When would a tenant save money by moving?

The citywide median annual rent was AED 66,000 for a new lease and AED 60,000 for a renewal. Yet when we compared homes with the same bedroom count in the same project, the median rent on a new lease was lower in **485 of 790 groups**, up from 72 the previous autumn.

![Of 790 groups, the share with a lower median on new leases rose from 9.1% to 61.4%.](graphics/renewal-en.png)

Each group has at least five new leases and five renewals in both autumns. The comparison covers 64,306 contracts in 498 projects. The matched groups account for 31,314 contracts this autumn, or 21.0% of the total. Each group counts once. Flats in a group can differ in size, condition and view.

The [switching table](data/switches.csv) shows that 401 groups went from dearer new leases to cheaper ones, against just 10 going the other way. In another 58 groups new leases were cheaper in both years. The remaining 26 of the 485 had equal medians a year earlier.

| Neighbourhood | Groups | Median annual gap in 2025 | Median annual gap in 2026 | New lease cheaper by more than AED 5,000 in 2026 |
|:--|--:|--:|--:|--:|
| [Dubai Marina](https://taza.ae/research/press/dubai-rents-2026/?area=dubai-marina#compare) | 53 | +7,500 | −8,000 | 41 |
| [Business Bay](https://taza.ae/research/press/dubai-rents-2026/?area=business-bay#compare) | 65 | +4,000 | −5,620 | 36 |
| Jumeirah Lakes Towers | 44 | +6,125 | −5,000 | 20 |
| Dubai Silicon Oasis | 37 | +8,000 | +2,000 | 0 |

Amounts are in AED. We subtract the renewal median from the new median in each group, then take the median of those gaps. A negative number favours a new lease. Explore [all 15 neighbourhoods](data/areas.csv) or [14 moving-cost thresholds](data/moving.csv). The [77 administrative areas](data/districts-100.csv) use different boundaries and measure contract counts.

The median annual rent on new leases was more than AED 5,000 below the renewal median in 238 of 790 groups, up from 22 a year earlier. In another 43 the gap was exactly AED 5,000. For owners, every month a property stands empty changes the arithmetic. [Try a renewal price](https://taza.ae/research/press/dubai-rents-2026/#deal) or inspect the [99 hypothetical outcomes](renewal-example.csv).

## How the same leases can tell two stories

Among 14,153 one-bedroom leases in 374 projects, the median new rent was AED 2,000 higher than the renewal median. New contracts were more concentrated in expensive projects. We weighted each project by its share of all 29,385 qualifying contracts over the two autumns. Applying those weights to both types of lease put the new median AED 3,500 **below** the renewal median.

![The one-bedroom gap switches from plus AED 2,000 to minus AED 3,500 when the project mix is held constant.](graphics/mix-en.png)

[Check eight weighting choices](data/one-bedroom-weights.csv) · [Change the sample](data/one-bedroom-checks.csv) · [See which leases qualified](data/one-bedroom-coverage.csv)

With the strictest combination of contract duration, tenant category, months and minimum counts, only 32 projects qualified and the two adjusted medians were equal. The sample matters. These are comparisons of groups of homes. They do not track a specific tenant or establish an achievable rent for a particular flat.

## A city recovering at different speeds

In October, Dubai recorded 14.7% more new apartment leases and 2.7% more taxi trips than a year earlier. Arrivals and departures at Dubai International were still down 24.0%. The series measure different activities. None identifies the cause of the changes.

![October brought more new apartment leases and taxi trips than a year earlier while Dubai International passenger movements remained lower.](graphics/city-en.png)

[April and October data](data/city.csv) · [Quarterly comparisons](data/city-quarters.csv) · [53 metro stations](data/metro-stations.csv) · [Resident estimates](data/residents.csv)

## What Dubai takes into 2027

In March, Sheikh Mohammed bin Rashid Al Maktoum spoke of the UAE coming back stronger. In Dubai, one clue to the recovery was hiding in April’s figures. April was the quietest month for new apartment leases in the first 11 months of 2026. It was also the busiest for project completions.

Of the 30 projects completed that April across all property types, 19 accounted for 978 new apartment leases in the autumn. Even in the quietest month for leasing, Dubai kept making room.

### The view from Taza Research

After a spring as quiet as this one, Dubai came within 171 contracts of its best January to November on record. In those eleven months, 200,893 new apartment leases began in the city, up 6.6% on a year earlier. The record of 201,064 dates to 2021.

We believe Dubai is well placed for another year of strong growth in new apartment leases in 2027. Dubai had already made up the spring shortfall by the end of summer. Then came its busiest autumn in eight years of records. New leases rose year on year for six months running, even as growth eased to 3.6% in November.

A flat completed this year could be someone’s first home in Dubai in 2027. For a family a few streets away, the rent on that same flat could be the figure that persuades their landlord to offer a better deal.

> **Dubai is at its strongest when it gives people a reason to come and a reason to stay.**

[Cabinet remarks, 29 March](https://www.mediaoffice.ae/en/news/2026/march/29-03/mohammed-bin-rashid-chairs-uae-cabinet) · [Monthly completions](data/completed-projects.csv) · [Autumn lease matches](data/project-timing.csv)

### What followed each autumn?

In all six comparisons, new leases moved in the same direction year on year in autumn and in the first quarter that followed. After the three autumn increases, growth in the following first quarter ranged from 0.1% to 33.0%. Six observations give us little basis for predicting the pace of growth in 2027.

New apartment leases, change from the same months a year earlier. Each row pairs September to November with January to March of the following year.

Autumn | Sep–Nov | Next year | Jan–Mar
:-- | --: | :-- | --:
2020 | +24.9% | 2021 | +33.0%
2021 | +25.5% | 2022 | +0.1%
2022 | −13.8% | 2023 | −9.8%
2023 | −0.9% | 2024 | −0.7%
2024 | −0.7% | 2025 | −3.7%
2025 | +12.8% | 2026 | +3.2%

[Monthly source data](data/monthly.csv)

## Use the material

| For | Start here |
|:--|:--|
| News desks | [Short copy](news-en.txt), [feature](feature-en.txt), [briefing PDF](taza-dubai-2026-briefing-en.pdf) |
| Graphics desks | [Gallery](GRAPHICS.md), [captions and credits](captions-en.txt), [chart manifest](charts-en.json) |
| Data desks | [43 base tables and one derived table](DATA.md), [machine-readable catalogue](catalogue.json), [all CSVs](data/) |
| Researchers | [Methods and replication](analysis/README.md), [seasonal checks](analysis/SEASONAL.md), [checksums](SHA256SUMS) |

The [data catalogue](catalogue.json) also contains 18 year-on-year comparisons. For each observation, use the table ID to find the CSV, match the columns in `where` and read the specified `field`. Each comparison includes the dates, unit, limits and a link to the finding.

The lease series runs from January 2019 through November 2026. The release uses Dubai Land Department records dated 29 December 2026, a project register dated 1 December and the public series documented in [the source guide](DATA.md). Partial December comparisons are separate from the full-month series.

To check the files and run the offline tests from the repository root with Python 3.9 or later, use the standard library commands below.

```sh
python3 -B verify.py
python3 -B -m unittest discover -s analysis -v
```

For independent replication from the underlying archives, see [Rebuild all 44 tables](analysis/README.md#rebuild-all-44-published-csvs). The source records are not distributed here. Full replication requires the dated extracts, including releases that may no longer be available from the current catalogue.

## Version and citation

Version 1.2.0 brings all six editions, the [two-page briefing](taza-dubai-2026-briefing-en.pdf), the seasonal comparisons and the editorial outlook into line with the website. The underlying observations are unchanged. The permanent identifier [doi.org/10.5281/zenodo.25798623](https://doi.org/10.5281/zenodo.25798623) groups the editions. Use the [versioned release](https://github.com/taza-ae/dubai-rents-2026/releases/tag/v1.2.0) for these files.

## Credit and corrections

Credit the housing analysis to **[Taza Research (taza.ae)](https://taza.ae/research/press/dubai-rents-2026/), using Dubai Land Department data**. For multi-source graphics use the individual [chart credits](captions-en.txt). Link to the [study](https://taza.ae/research/press/dubai-rents-2026/) and mark any changes. The [reuse notice](LICENSE.md) covers the distinction between CC BY 4.0 material, MIT code and third-party sources.

For corrections, contact [Taza Research](mailto:info@taza.ae) with the file, row or chart and the figure in question.

---

Taza Research is a free, open-source project exploring how Dubai is changing, one building and one neighbourhood at a time. Explore the map, check our calculations or build on our work.

[Dubai map](https://taza.ae/) · [Study on GitHub](https://github.com/taza-ae/dubai-rents-2026) · [Rental yields](https://github.com/taza-ae/dubai-net-rental-yields) · [All repositories](https://github.com/taza-ae) · [Zenodo archive](https://doi.org/10.5281/zenodo.25798623)

**Made with ♥ in Dubai**
