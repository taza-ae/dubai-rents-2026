"""Dubai quarterly real GDP at market and basic prices and selected sectors. DDSE dataset 726117."""
import argparse
import csv
import gzip
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

INDICATORS = ('GDP at Market Prices', 'GDP at Basic Prices', 'Net taxes on products', 'Accommodation and food service activities',
              'Financial and insurance activities', 'Real estate activities')


def values(rows):
    unique = {}
    for r in rows:
        title, year, q = r['Title'], int(r['Year']), int(r['Quarter_Number'])
        if title not in INDICATORS or year not in (2025, 2026) or q not in (1, 2):
            continue
        k = title, year, q
        value = Decimal(str(r['Value']))
        if unique.setdefault(k,value) != value:
            raise ValueError('Conflicting source levels')
    for title in INDICATORS:
        for period,months in [('Q1',(1,)),('Q2',(2,)),('H1',(1,2))]:
            a,b=(sum(unique[title,y,q] for q in months) for y in (2025,2026))
            pct=((b/a-1)*100).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)
            yield title,period,a,b,pct


def load(path):
    if path.suffix=='.json':
        return json.loads(path.read_text(encoding='utf-8-sig'),parse_float=Decimal)['data']
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('destination',type=Path)
    args=parser.parse_args()
    results=list(values(load(args.source)))
    with args.destination.open('x',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('measure period aed_million_2025 aed_million_2026 yoy_pct'.split())
        writer.writerows(results)
