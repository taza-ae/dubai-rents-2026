"""Measure revisions in published Ejari snapshots. Contract identifiers stay in memory."""
import argparse, csv, gzip, re
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median
from seasonal import qualifies
from lease_mix import ROOMS

VINTAGES = ('2026-11-23','2026-12-01','2026-12-11','2026-12-22','2026-12-24','2026-12-29')
FIELDS = ('contract_start_date contract_reg_type_en property_usage_en '
          'ejari_bus_property_type_en no_of_prop ejari_property_type_en annual_amount '
          'actual_area contract_id project_number ejari_property_sub_type_en').split()


def read_release(folder):
    files = sorted(folder.glob('rent_contracts_*.csv.gz'))
    if len(files) != 11:
        raise ValueError('Expected 11 gzip parts for a single release')
    release = files[0].name.split('_')[2]
    prefix = files[0].name[:-11]
    if release not in VINTAGES or any(f.name != f'{prefix}{i:04d}.csv.gz' for i,f in enumerate(files,1)):
        raise ValueError('Verify the original part names')
    csv.field_size_limit(10_000_000)
    seen = set()
    ids = {}
    groups = defaultdict(lambda:[[],[],[],[]])
    for fp in files:
        with gzip.open(fp,'rt',encoding='utf-8-sig',newline='') as f:
            reader=csv.reader(f)
            head=next(reader)
            dt,reg,usage,kind,count,typ,annual,area,cid,project,sub=[head.index(k)for k in FIELDS]
            for r in reader:
                start=r[dt][:10]
                if not ('2019-01-01'<=start<='2026-12-28' and r[usage]=='Residential'
                        and r[kind]=='Unit' and r[count] in ('1','') and r[typ] in ('Flat','Studio')):
                    continue
                try:
                    price, sqm=float(r[annual]),float(r[area])
                except ValueError:
                    continue
                if not qualifies(price,sqm) or r[cid] in seen:
                    continue
                seen.add(r[cid])
                if start[:4] not in ('2025','2026') or start[5:7] not in ('09','10','11'):
                    continue
                if r[reg] not in ('New','Renew') or not r[cid]:
                    raise ValueError('Unexpected registration type or missing ID')
                ids[r[cid]]=(start[:7],r[reg])
                p=r[project].partition('.')[0]
                beds='0' if r[typ]=='Studio' else ROOMS.get(r[sub],'')
                if p and beds:
                    index=(int(start[:4])-2025)*2+int(r[reg]=='Renew')
                    groups[p,beds][index].append(round(price))
    matched=[cells for cells in groups.values() if all(len(c)>=5 for c in cells)]
    panel=[len(matched)]
    for i in [0,2]:
        gaps=[median(c[i])-median(c[i+1]) for c in matched]
        panel.extend((sum(v<0 for v in gaps), median(gaps)))
    print('Verified',release,len(ids),'autumn contracts',flush=True)
    return release,ids,panel


def by_month(release,current,previous):
    now=Counter(current.values())
    before=Counter(previous.values())
    kept=Counter(v for k,v in current.items() if previous.get(k)==v)
    changes=[]
    for month,kind in sorted(now):
        key=month,kind
        unchanged=kept[key]
        added=now[key]-unchanged
        removed=before[key]-unchanged
        assert now[key]-before[key]==added-removed
        changes.append([release,month,kind,now[key],*([added,removed,added-removed] if previous else ['','',''])])
    return changes


def save(path,header,rows):
    with path.open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def main(args):
    rows=[];table=[]
    prev={};dates=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for release,ids,panel in pool.map(read_release,args.directories):
            if dates and release<=dates[-1]:
                raise ValueError('Pass unique releases in chronological order')
            dates.append(release)
            changes=by_month(release,ids,prev)
            prev=ids
            rows.extend(changes)
            item=[release]
            for yr in ('2025','2026'):
                vals=[sum(r[3] for r in changes if r[1].startswith(yr) and r[2]==t) for t in ('New','Renew')]
                item.extend(vals+[sum(vals)])
            item.extend([item[i+3]-item[i] for i in [1,2,3]])
            item.extend(panel)
            table.append(item)
    args.output.mkdir(parents=True,exist_ok=True)
    save(args.output/'vintage-autumn.csv','snapshot new25 renew25 total25 new26 renew26 total26 new_delta renewal_delta combined_delta matched_groups cheaper25 median_gap25_aed cheaper26 median_gap26_aed',table)
    save(args.output/'vintage-months.csv','snapshot month type count added_to_cell left_cell net_change',rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directories',nargs='+',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--workers',type=int,default=1,choices=[1,2,3,4])
    main(parser.parse_args())
