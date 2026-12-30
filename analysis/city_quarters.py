"""Build comparable quarterly totals from three Taza Research aggregate tables."""
import argparse
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import csv


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def change(a, b):
    return ((Decimal(b) / Decimal(a) - 1) * 100).quantize(
        Decimal('0.0001'), rounding=ROUND_HALF_UP)


def quarter(rows, field, year, q):
    months = {f'{year}-{m:02}' for m in range(3*q-2,3*q+1)}
    selected = [r for r in rows if r['month'] in months]
    if len(selected) != 3 or {r['month'] for r in selected} != months:
        raise ValueError('Missing or duplicated month')
    return sum(int(r[field]) for r in selected)


def compare(folder):
    leases=read(folder/'monthly.csv')
    airport=read(folder/'city.csv')
    metro=read(folder/'metro-stations.csv')
    if len(metro)!=53 or len({r['station'] for r in metro})!=53:
        raise ValueError('Unexpected Metro coverage')
    rows=[]
    for q in (2,3):
        values={}
        for year in (2025,2026):
            a,b,c=[quarter(leases,field,year,q) for field in ('new','renewals','all')]
            if a+b!=c:
                raise ValueError('Contract totals do not reconcile')
            d=sum(int(r[f'q{q}_{year}']) for r in metro)
            e=quarter(airport,'dxb_passenger_movements',year,q)
            values[year]=(a,b,c,d,e)
        for metric,before,after in zip(('new','renewals','combined','metro_entries','dxb_movements'),
                                        values[2025],values[2026]):
            rows.append((metric,f'Q{q}',before,after,after-before,change(before,after)))
    return rows


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('aggregates',type=Path)
    parser.add_argument('destination',type=Path)
    args=parser.parse_args()
    results=compare(args.aggregates)
    with args.destination.open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('series quarter value_2025 value_2026 change yoy_pct'.split())
        w.writerows(results)
