"""Build the airport and taxi comparison, population estimates and revision summary."""
import argparse
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path
from economic_output import load
from lease_mix import save


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def unique(items, key, value):
    if items.setdefault(key, value) != value:
        raise ValueError(f'Conflicting source rows for {key}')


def summary(rows):
    counts = {}
    for r in rows:
        unique(counts, (r['snapshot'], r['month'], r['type']), int(r['count']))
    for date in sorted({k[0] for k in counts}):
        result = dict(snapshot_date=date, november_calendar_ended='yes' if date > '2026-11-30' else 'no')
        for kind in ('New', 'Renew'):
            label = kind.lower() + '_'
            values = [counts[date, f'2026-{month}', kind] for month in ('09', '10', '11')]
            result.update(zip([label+m for m in ('sep', 'oct', 'nov')], values))
            result[label+'autumn'] = sum(values)
        result['all_autumn'] = result['new_autumn'] + result['renew_autumn']
        yield result


def population(rows):
    estimates = {}
    for row in rows:
        if row['period_end'] == '24:00':
            date = row['snapshot_date']
            unique(estimates, date, int(row['period_end_population_count']))
            unique(estimates, date, int(row['daily_population_count_after_increase']))
    dates = ['2024-12-31', '2025-03-31', '2025-06-30', '2025-09-30', '2025-12-31',
             '2026-03-31', '2026-04-30', '2026-05-31', '2026-06-30', '2026-07-31',
             '2026-08-31', '2026-09-30', '2026-10-31', '2026-11-30', '2026-12-29']
    for date in dates:
        value = estimates[date]
        previous = str(int(date[:4])-1) + date[4:]
        yield dict(date=date, resident_estimate=value,
                   change_since_dec_2025=value-estimates['2025-12-31'] if date >= '2025-12-31' else '',
                   same_date_previous_year_change=value-estimates[previous] if previous in estimates else '')


def taxi_data(source):
    fleets = defaultdict(dict)
    repeats = set()
    for r in source:
        day = r['report_date'][:10]
        month = day[:7]
        if not '2025-01' <= month <= '2026-11':
            continue
        carrier = r['fleet_name']
        if carrier in fleets[month]:
            repeats.add(month)
        unique(fleets[month], carrier, (day, int(r['fleet_size']), int(r['trips_num'])))
    # November was withheld from the article. Verify the exception directly
    # on the archived source before using these results to describe that file.
    if '2026-10' in fleets or '2026-11' in fleets:
        oct_fleet = {k: v[1:] for k, v in fleets['2026-10'].items()}
        nov_fleet = {k: v[1:] for k, v in fleets['2026-11'].items()}
        if len(oct_fleet) != 5 or nov_fleet != oct_fleet:
            raise ValueError('October and November fleet evidence changed. Check the RTA vintage.')
        print('Verified October and November 2026 fleet sizes and trips for all five operators.')
    for month, carriers in fleets.items():
        if month == '2026-11':
            continue
        if len(carriers) != 5:
            raise ValueError(f'Expected five taxi operators in {month}')
        day, = {v[0] for v in carriers.values()}
        flag = 'identical_rows_deduplicated' if month in repeats else 'ok'
        if day == '2026-03-30':
            flag = 'report_dated_march_30'
        yield month, (sum(v[2] for v in carriers.values()), day, sum(v[1] for v in carriers.values()), flag)


def city(monthly, airport, fleet):
    dxb = {}
    kinds = ('Arrivals', 'Departures')
    for row in airport:
        kind = row['Title'].partition(' - ')[0]
        if kind in kinds and row['Title'] == kind+' - Dubai International Airport (DXB)':
            month = f"{row['Year']}-{int(row['Month_Number']):02d}"
            unique(dxb, (month, kind), int(row['Value']))
    trips = dict(taxi_data(fleet))
    history = {}
    metrics = ('new_leases', 'taxi_trips', 'dxb_passenger_movements')
    for r in monthly:
        month = r['month']
        if not '2025-01' <= month <= '2026-10':
            continue
        if month not in trips and month != '2025-05':
            raise ValueError(f'Missing taxi report for {month}')
        count, reported, vehicles, flag = trips.get(month, ('', '', '', 'no_rows'))
        values = int(r['new']), count, sum(dxb[month, k] for k in kinds)
        history[month] = values
        previous = history.get('2025'+month[4:], ()) if month.startswith('2026-') else ()
        result = dict(month=month, **dict(zip(metrics, values)))
        for i, name in enumerate(metrics):
            result[name+'_yoy_pct'] = (f'{100*(values[i]/previous[i]-1):.4f}'
                                       if previous and previous[i] and values[i] != '' else '')
        yield dict(**result, taxi_report_date=reported, taxi_fleet=vehicles, taxi_check=flag)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('monthly', 'vintage_months', 'airport', 'taxis', 'clock', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    save(args.output, 'revisions-public.csv', summary(read(args.vintage_months)))
    clock = json.loads(args.clock.read_text(encoding='utf-8-sig'))['populationLivePeriodDatas']
    save(args.output, 'residents.csv', population(clock))
    with gzip.open(args.taxis, 'rt', encoding='utf-8-sig', newline='') as f:
        save(args.output, 'city.csv', city(read(args.monthly), load(args.airport), csv.DictReader(f)))
