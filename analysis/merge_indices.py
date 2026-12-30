"""Rebuild all four index tables from the rental results, sales checks and DDSE reports."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from decimal import Decimal
from math import log, expm1
from pathlib import Path
from official_indices import rows, collapse, combine


def times(label):
    if label == 'Dec 2025-Feb 2026':
        return ['2025-12','2026-01','2026-02']
    months,year=label.split()
    names='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    start,end=months.split('-')[0],months.split('-')[-1]
    return [f'{year}-{m:02}' for m in range(names.index(start)+1,names.index(end)+2)]


def average(values,period):
    block=[values[m] for m in times(period)]
    count=sum(int(r['used_count']) for r in block)
    return sum(int(r['used_count'])*log(float(r['price_index'])) for r in block)/count,count


def assemble(leases,sales,official):
    prices=defaultdict(dict)
    for r in rows(sales):
        if r['specification']!='main':
            continue
        block=prices[int(r['day_limit'])]
        if r['month'] in block:
            raise ValueError('Repeated sale month')
        block[r['month']]=r
    out={}
    for name,limit in [('indices.csv',0),('first-21-days.csv',21)]:
        out[name]=[]
        for r in rows(leases/name):
            sell=prices[limit][r['month']]
            out[name].append(dict(month=r['month'],price_index=f"{float(sell['price_index']):.5f}",
                                  price_observations=sell['used_count'],**{k:v for k,v in r.items() if k!='month'}))
    rent=rows(leases/'comparisons.csv')
    deals=[]
    for r in rent:
        if r['series']!='new':
            continue
        limit=0 if r['period']=='full' else int(r['period'].split()[1])
        a,n=average(prices[limit],r['from'])
        b,m=average(prices[limit],r['to'])
        deals.append(dict(r,series='price',pct_change=round(100*expm1(b-a),3),
                          earlier_observations=n,later_observations=m))
    out['comparisons.csv']=deals+rent
    tables=[collapse(rows(f))for f in official]
    out['rent-indices.csv']=list(combine(*tables,rows(leases/'rent-indices.csv')))
    return out


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for key in ('leases','sales','levels','monthly','annual','output'):
        parser.add_argument(key,type=Path)
    parser.add_argument('--check',type=Path)
    args=parser.parse_args()
    result=assemble(args.leases,args.sales,[args.levels,args.monthly,args.annual])
    args.output.mkdir(parents=True,exist_ok=True)
    for name,table in result.items():
        if args.check:
            reference=rows(args.check/name)
            if len(reference)!=len(table):
                raise ValueError(f'{name} row count differs')
            for i,(r,s) in enumerate(zip(reference,table),2):
                if r.keys()!=s.keys():
                    raise ValueError(f'{name} column names differ')
                for key in r:
                    if r[key]!=str(s[key]) and Decimal(r[key])!=Decimal(str(s[key])):
                        raise ValueError(f'{name} row {i} field {key} differs')
        with (args.output/name).open('x',encoding='utf-8',newline='')as f:
            writer=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(table)
        print(name,len(table))
