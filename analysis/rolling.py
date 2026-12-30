"""Rolling six calendar months in the published Dubai apartment sample."""
import csv
from pathlib import Path

def rolling(source, destination):
    with Path(source).open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    keys=['new','renewals','all','new_rows_before_screen','new_365_366_days','new_person','new_without_studios']
    expected = [f'{2019+i//12}-{1+i%12:02}' for i in range(95)]
    if [m['month'] for m in rows] != expected:
        raise ValueError('Expected consecutive months from 2019-01 to 2026-11')
    for m in rows:
        if int(m['all']) != int(m['new']) + int(m['renewals']):
            raise ValueError('Totals do not reconcile for '+m['month'])
        if any(int(m[k]) < 0 for k in keys):
            raise ValueError('Negative value for '+m['month'])
    windows=[]
    for i in range(5,len(rows)):
        series=rows[i-5:i+1]
        w=dict(start_month=series[0]['month'],end_month=series[-1]['month'])
        w.update({key:sum(int(m[key]) for m in series) for key in keys})
        windows.append(w)
    assert len(windows)==90
    with Path(destination).open('w',newline='',encoding='utf-8') as f:
        out=csv.DictWriter(f,fieldnames=list(windows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(windows)
    return windows


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('monthly', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    if args.monthly.resolve() == args.destination.resolve():
        parser.error('Choose a different path for the output.')
    rolling(args.monthly, args.destination)
