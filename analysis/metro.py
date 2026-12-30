"""Quarterly station entries, from Data Dubai dataset 726514. Python 3.9+."""
import csv, gzip, argparse, re
from collections import Counter
from pathlib import Path

def prepare(src, dest):
    totals = Counter()
    months = set()
    with gzip.open(src, 'rt', encoding='utf-8-sig') as handle:
        for row in csv.DictReader(handle):
            y,m = int(row['Year']),int(row['Month_Number'])
            if y not in (2025,2026) or not 4 <= m <= 9:
                continue
            key = y,m,row['Line'],row['Title']
            if key in months:
                raise ValueError('Repeated station and line in the same month')
            months.add(key)
            name = re.sub(r' - (Red|Green) Line$','',row['Title']).rstrip('* ')
            totals[name,y,(m+2)//3] += int(row['Value'])
    names = sorted(set(r[0] for r in totals))
    if len(months)!=660 or len(names)!=53:
        raise ValueError('Check release date and station coverage')
    with dest.open('x', encoding='utf-8', newline='') as handle:
        w=csv.writer(handle)
        w.writerow('station q2_2025 q2_2026 q2_yoy_pct q3_2025 q3_2026 q3_yoy_pct yoy_improved q3_below_2025'.split())
        for name in names:
            a,b,c,d=[totals[name,y,q] for q in [2,3] for y in [2025,2026]]
            if min(a,b,c,d)<=0:
                raise ValueError('Station-quarter missing')
            w.writerow([name,a,b,round(100*(b-a)/a,3),c,d,round(100*(d-c)/c,3),int(d*a>b*c),int(d<c)])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    prepare(args.input,args.output)
