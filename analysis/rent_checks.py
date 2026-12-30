"""Rebuild the monthly annual-rent and per-square-foot comparison from DLD records."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
import gzip
from pathlib import Path
from math import expm1, log
from reproduce import HEADERS, BEDROOMS, amounts, in_scope
from rental_index import fit, MONTHS

def insert(block, group, month, amount):
    n,s=block[group].get(month,(0,0.0))
    block[group][month]=(n+1,s+log(amount))

def calculate(directory):
    files=sorted(directory.glob('rent_contracts_*.csv.gz'))
    if len(files)!=11 or not all(p.name==f'rent_contracts_2026-12-29_15-14-04_{n:04}.csv.gz'
                                 for n,p in enumerate(files,1)):
        raise ValueError('Use all eleven original 29 December parts')
    csv.field_size_limit(10000000)
    seen=set()
    samples=defaultdict(lambda:defaultdict(dict))
    totals=Counter()
    ready=Counter()
    for path in files:
        with gzip.open(path,'rt',encoding='utf-8-sig',newline='') as f:
            reader=csv.reader(f)
            header=next(reader)
            cid,dt,end,reg,use,typ,qty,kind,sub,annual,sqm,tenant,_,_,proj,_,_=[header.index(k)for k in HEADERS]
            for r in reader:
                start=r[dt][:10]
                if not in_scope(start,r[use],r[typ],r[qty],r[kind]) or r[cid] in seen:
                    continue
                if not amounts(r[annual],r[sqm]):
                    continue
                seen.add(r[cid])
                if not '2024-01-01'<=start<'2026-12-01':
                    continue
                i=(int(start[:4])-2024)*12+int(start[5:7])-1
                series={'New':'new','Renew':'renew'}[r[reg]]
                totals[series,i]+=1
                pn=r[proj].partition('.')[0]
                beds=0 if r[kind]=='Studio' else BEDROOMS.get(r[sub])
                if not pn or beds is None:
                    continue
                ready[series,i]+=1
                rent=float(r[annual])
                area=float(r[sqm])*10.7639
                g=pn,beds
                insert(samples[series,'annual'],g,i,round(rent))
                insert(samples[series,'annual_per_sq_ft'],g,i,rent/area)
                if r[end] and r[tenant]=='Person' and (date.fromisoformat(r[end][:10])-date.fromisoformat(start)).days in (364,365):
                    insert(samples[series,'annual_person_365_366'],g,i,round(rent))
    results=[]
    for (series,measure),groups in sorted(samples.items()):
        beta,counts=fit(groups,35)
        for i in range(12,35):
            results.append([MONTHS[i],series,measure,totals[series,i],ready[series,i],counts[i],
                            counts[i-12],round(100*expm1(beta[i]-beta[i-1]),4),
                            round(100*expm1(beta[i]-beta[i-12]),4)])
    return results

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('destination',type=Path)
    args=parser.parse_args()
    rows=calculate(args.directory)
    with args.destination.open('x',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('month type specification screened_count identifiable_count used_count prior_year_used_count mom_pct yoy_pct'.split())
        w.writerows(rows)
