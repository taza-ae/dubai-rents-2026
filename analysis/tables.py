"""Counts, paired median gaps and project completions. MIT · Taza Research."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from typing import NamedTuple

AUTUMN = ("09", "10", "11")
YEARS = [str(y) for y in range(2019, 2027)]
TOP_AREAS = ("Al Mararr", "Business Bay", "Marsa Dubai")


def counts(data):
    rows, seasons, segments = [], [], []
    common = set.intersection(*(set(data.geography[y]) for y in YEARS))
    if len(common) != 112:
        raise ValueError("Expected 112 common areas. Check the source vintage.")
    for year in YEARS:
        for i in range(1, 12 if year == "2026" else 13):
            month = f"{year}-{i:02}"
            c = data.monthly[month]
            if not c["New"] or not c["Renew"]:
                raise ValueError("Missing monthly data. Check all release parts.")
            pct = "" if len(rows) < 12 else f"{(c['New'] / rows[-12]['new'] - 1) * 100:.3f}"
            rows.append(dict(month=month, new=c["New"], renewals=c["Renew"],
                             new_rows_before_screen=c["New_rows"],
                             renewal_rows_before_screen=c["Renew_rows"],
                             all=c["New"] + c["Renew"], same_month_last_year_pct=pct,
                             new_365_366_days=c["new_365_366_days"],
                             new_person=c["new_person"],
                             new_without_studios=c["new_without_studios"]))
        window = [row for row in rows if row["month"][:4] == year and row["month"][5:] in AUTUMN]
        season = {"year": year}
        for key in ("new", "renewals", "new_rows_before_screen", "renewal_rows_before_screen", "all"):
            season[key] = sum(r[key] for r in window)
        seasons.append(season)
        segment = {"year": year}
        for prefix, key in (("new", "new"), ("renew", "renewals")):
            for name, month in zip(("sep", "oct", "nov"), window):
                segment[prefix + "_" + name] = month[key]
            segment[prefix + "_autumn"] = season[key]
        n, c = season["new"], data.segment[year]
        segment.update(all_autumn=season["all"], new_person=c["person"],
                       new_other_or_unknown=n-c["person"], new_studio=c["studio"],
                       new_without_studios=n-c["studio"], new_365_366_days=c["year"],
                       new_365_366_days_without_studios=c["year_flat"],
                       new_330_400_days=c["band"],
                       new_112_common_areas=sum(data.geography[year][a] for a in common),
                       new_before_price_area_filters=c["before"])
        for area in TOP_AREAS:
            segment["new_" + area.lower().replace(" ", "_")] = c[area]
        segment["new_excluding_top3"] = n - sum(c[a] for a in TOP_AREAS)
        segments.append(segment)
    return rows, seasons, segments


class Pair(NamedTuple):
    project: str
    beds: int
    gap25: float
    gap26: float
    psf25: float
    psf26: float
    count25: int
    count26: int


def match(sample, november=True):
    """Return pairs with all four cells, retaining the smallest cell count."""
    groups = defaultdict(lambda: defaultdict(list))
    for lease in sample:
        if november or lease.month[5:7] != "11":
            groups[lease.project, lease.beds][lease.month[:4], lease.kind].append(lease)
    result = []
    for (pn, beds), cells in groups.items():
        minimum = min(len(cells[y, k]) for y in ("2025", "2026") for k in ("New", "Renew"))
        if minimum < 3:
            continue
        gaps, psf, sizes = [], [], []
        for year in ("2025", "2026"):
            a, b = cells[year, "New"], cells[year, "Renew"]
            gaps.append(median(x.amount for x in a) - median(x.amount for x in b))
            psf.append(median(x.amount/x.sqft for x in a) - median(x.amount/x.sqft for x in b))
            sizes.append(len(a) + len(b))
        result.append((minimum, Pair(pn, beds, *gaps, *psf, *sizes)))
    return result


def summary(pairs):
    return dict(groups=len(pairs), projects=len({p.project for p in pairs}),
                cheaper25=sum(p.gap25 < 0 for p in pairs), cheaper26=sum(p.gap26 < 0 for p in pairs),
                gap25=float(median(p.gap25 for p in pairs)), gap26=float(median(p.gap26 for p in pairs)),
                flipped_down=sum(p.gap25 > 0 > p.gap26 for p in pairs),
                flipped_up=sum(p.gap25 < 0 < p.gap26 for p in pairs),
                count25=sum(p.count25 for p in pairs), count26=sum(p.count26 for p in pairs))


def district_table(pairs):
    path = Path(__file__).with_name("districts.csv")
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        labels = list(csv.DictReader(f))
    names = {row["area"]: row["url"] for row in labels}
    roster = {pn: row["area"] for row in labels for pn in row["project_numbers"].split()}
    districts = defaultdict(list)
    for p in pairs:
        if p.project in roster:
            districts[roster[p.project]].append(p)
    return [dict(area=area, url=names[area], **summary(group))
            for area, group in sorted(districts.items())
            if len(group) >= 15 and len({p.project for p in group}) >= 5]


def pair_tables(sample):
    candidates = {n: match(sample, n) for n in (True, False)}
    primary = [p for n, p in candidates[True] if n >= 5]
    sensitivity = []
    for minimum in (3, 5, 10):
        for nov in (True, False):
            group = [p for n, p in candidates[nov] if n >= minimum]
            sensitivity.append(dict(minimum=minimum, november=nov, **summary(group),
                                    cheaper_psf25=sum(p.psf25 < 0 for p in group),
                                    cheaper_psf26=sum(p.psf26 < 0 for p in group)))
    bedrooms = []
    for beds in sorted({p.beds for p in primary}):
        group = [p for p in primary if p.beds == beds]
        if len(group) > 10:
            bedrooms.append(dict(beds=beds, **summary(group)))
    labels = ("lower", "tied", "higher")

    def tag(number):
        return labels[0 if number < 0 else 2 if number > 0 else 1]

    cells = Counter((tag(p.gap25), tag(p.gap26)) for p in primary)
    switches = [dict(new_vs_renewal_2025=old, **{s + "_2026": cells[old, s] for s in labels})
                for old in labels]
    tables = {"bedrooms.csv": bedrooms, "sensitivity.csv": sensitivity, "switches.csv": switches}
    districts = district_table(primary)
    if districts:
        tables["areas.csv"] = districts
    return tables


def aggregate_tables(data):
    monthly, autumn, segments = counts(data)
    complete, links, timing, partition = [], [], [], []
    for m in range(1, 12):
        month = f"{m:02}"
        complete.append(dict(month=month, **{y: data.complete[y, month] for y in YEARS[-3:]}))
    for season in autumn[-3:]:
        year = season["year"]
        link = {"year": year, "new_contracts": season["new"]}
        for name in ("has_project_number", "linked_project_and_area",
                     "linked_to_project_completed_that_year_by_start_date"):
            link[name] = data.links[year][name]
        link["distinct_projects"] = len(data.linked_projects[year])
        link["exact_arabic_name_also_matches"] = data.links[year]["exact_arabic_name_also_matches"]
        links.append(link)
        for m in range(1, 12):
            key = (year, f"{m:02}")
            timing.append(dict(year=year, completion_month=m, completed_projects=data.complete[key],
                               projects_with_new_autumn_leases=len(data.completed_projects[key]),
                               new_autumn_leases=data.by_completion[key]))
        early = sum(data.by_completion[year, f"{m:02}"] for m in range(1, 9))
        same = link["linked_to_project_completed_that_year_by_start_date"]
        linked = link["linked_project_and_area"]
        prior = data.links[year]["complete_by_start"]
        partition.append(dict(year=year, all_starts=season["new"], completed_jan_aug=early,
                              completed_sep_nov_by_start=same-early, completed_prior_years=prior-same,
                              linked_without_prior_completion=linked-prior,
                              unmatched=season["new"]-linked))
    values = [dict(year=year, period=period, term_days=days, type=kind, **totals)
              for (year, period, days, kind), totals in sorted(data.values.items())]
    return {"contract-values.csv": values, "monthly.csv": monthly, "autumn.csv": autumn, "segments.csv": segments,
            "completed-projects.csv": complete, "completion-link.csv": links,
            "project-timing.csv": timing, "partition.csv": partition,
            **pair_tables(data.sample)}
