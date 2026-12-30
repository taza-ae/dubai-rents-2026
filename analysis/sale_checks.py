"""Replicate the Taza sales index and check the impact of stricter coverage."""
import argparse, csv, gzip, math
from collections import Counter, defaultdict
from pathlib import Path
from rental_index import fit, level, MONTHS

ROOMS={'Studio':0, **{f'{i} B/R':min(i,5) for i in range(1,8)}}
OMIT={'Office','Shop','Show Rooms','Workshop','Warehouse','Clinic','Gymnasium',
      'Sized Partition','Building','Hotel'}
KEYS=('instance_date trans_group_en property_type_en actual_worth procedure_area '
      'meter_sale_price rooms_en property_sub_type_en property_usage_en transaction_id '
      'area_id project_number building_name_en reg_type_en').split()

def series(folder):
    files=sorted(folder.glob('transactions_*.csv.gz'))
    if [p.name for p in files]!=[f'transactions_2026-12-29_15-03-33_{n:04}.csv.gz'for n in (1,2)]:
        raise ValueError('Supply the two 29 December sales files')
    csv.field_size_limit(10_000_000)
    seen=set()
    blocks=defaultdict(lambda:defaultdict(dict))
    tally=Counter()
    for path in files:
        with gzip.open(path,'rt',encoding='utf-8-sig',newline='') as f:
            reader=csv.reader(f)
            h=next(reader)
            dt,ty,unit,val,area,price,room,sub,use,cid,district,pn,bld,reg=[h.index(k)for k in KEYS]
            for r in reader:
                d=r[dt][:10]
                if not ('2024-01-01'<=d<='2026-12-28' and r[ty]=='Sales' and r[unit]=='Unit'):
                    continue
                try:
                    total=float(r[val] or 0)
                    sqm=float(r[area] or 0)
                    rate=float(r[price])/10.7639
                except ValueError:
                    continue
                if not (150<=rate<=20000 and sqm>=18 and total>0 and
                        r[room] not in ('Office','Shop') and r[sub] not in OMIT and
                        r[use] in ('Residential','Hospitality')) or r[cid] in seen:
                    continue
                seen.add(r[cid])
                if r[reg].startswith('Off') or r[room] not in ROOMS:
                    continue
                p=r[pn].partition('.')[0]
                building=r[bld].strip()
                group=(p or ('B',r[district],building),ROOMS[r[room]])
                m=(int(d[:4])-2024)*12+int(d[5:7])-1
                day=int(d[8:10])
                value=math.log(round(rate))
                for limit in (0,10,15,21):
                    if (not limit and m==35) or (limit and day>limit):
                        continue
                    kinds=['main']
                    if r[use]=='Residential' and (p or building):
                        kinds.append('residential_named')
                    if r[use]=='Residential' and p:
                        kinds.append('residential_project')
                    for kind in kinds:
                        groupmonths=blocks[kind,limit][group]
                        count,s=groupmonths.get(m,(0,0.0))
                        groupmonths[m]=count+1,s+value
                    tally[m,limit,'eligible']+=1
                    tally[m,limit,'hospitality']+=r[use]=='Hospitality'
                    tally[m,limit,'missing_name_and_id']+=not (p or building)
                    tally[m,limit,'project']+=bool(p)
    rows=[]
    for (kind,limit),groups in sorted(blocks.items()):
        b,n=fit(groups,36 if limit else 35)
        base,_=level((b,n),(23,24,25))
        for i,v in enumerate(b):
            a=[tally[i,limit,k] for k in ['eligible','project','hospitality','missing_name_and_id']]
            rows.append([kind,limit,MONTHS[i],*a,n[i],f'{100*math.exp(v-base):.7f}'])
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('destination',type=Path)
    args=p.parse_args()
    result=series(args.directory)
    with args.destination.open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('specification day_limit month eligible project_number hospitality missing_name_and_id used_count price_index'.split())
        w.writerows(result)
