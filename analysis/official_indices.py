"""Combine three DDSE unit rent series with two Taza annual changes."""
import argparse, csv, gzip, json
from decimal import Decimal
from pathlib import Path

TYPES = ('Units - New', 'Units - Renew')


def rows(path):
    if path.suffix=='.json':
        return json.loads(path.read_text(encoding='utf-8-sig'),parse_float=Decimal)['data']
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def collapse(records):
    cells={}
    for r in records:
        month=f"{int(r['Year']):04}-{int(r['Month_Number']):02}"
        typ=r['Type']
        if typ not in TYPES or not '2025-01'<=month<='2026-11':
            continue
        key=month,typ
        value=Decimal(str(r['Value']))
        if not value.is_finite() or cells.setdefault(key,value)!=value:
            raise ValueError('Conflicting or non-finite official data')
    return cells


def combine(levels,mom,yoy,taza):
    months=[f'{y}-{m:02}' for y in (2025,2026) for m in range(1,13) if (y,m)!=(2026,12)]
    expected={(m,t)for m in months for t in TYPES}
    if not set(levels)==set(mom)==set(yoy)==expected:
        raise ValueError('Missing unit series or month')
    bymonth={r['month']:r for r in taza}
    for m in months:
        row={'month':m}
        for key,typ in zip(('new','renew'),TYPES):
            for suffix,cells in [('level',levels),('mom_pct',mom),('yoy_pct',yoy)]:
                row[f'ddse_{key}_{suffix}']=float(cells[m,typ])
            name=f'taza_{key}_yoy_pct'
            if m in bymonth and name in bymonth[m]:
                row[name]=bymonth[m][name]
            else:
                before=f'{int(m[:4])-1}'+m[4:]
                field=key+'_index'
                row[name]=round(100*(float(bymonth[m][field])/float(bymonth[before][field])-1),3)
        row['ddse_yoy_new_less_renew_pp']=float(yoy[m,TYPES[0]]-yoy[m,TYPES[1]])
        yield row


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['levels','monthly','annual','taza','destination']:
        p.add_argument(key,type=Path)
    args=p.parse_args()
    cells=[collapse(rows(f)) for f in (args.levels,args.monthly,args.annual)]
    out=list(combine(*cells,rows(args.taza)))
    with args.destination.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(out)
