"""Offline file integrity and cross-table checks for all six editions."""
import csv
import hashlib
import json
import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'analysis'))
from chart_tables import build_chart_tables
from negotiation import scenarios
from compare_release import compare
from rolling import rolling


def require(test, message):
    if not test:
        raise ValueError(message)


def file(path):
    f = (ROOT/path).resolve()
    require(ROOT in f.parents, 'Invalid relative file path')
    return f


def rows(stem):
    with file('data/'+stem+'.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check():
    sums = (ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    for line in sums:
        digest, name = line.split('  ', 1)
        require(hashlib.sha256(file(name).read_bytes()).hexdigest() == digest, name)
    print('Checked', len(sums), 'SHA-256 digests')
    catalog = json.loads(file('catalogue.json').read_text(encoding='utf-8'))
    require(len(catalog['tables']) == 43, 'Aggregate table count')
    findings = catalog['findings']
    require(len(findings) == len({x['id'] for x in findings}) == 18, 'Finding count')
    for item in findings:
        require(item['table'] in {t['id'] for t in catalog['tables']}, item['id'])
        records = rows(item['table'])
        values = []
        require(len(item['observations']) == 2, item['id'])
        for year, obs in zip(('2025', '2026'), item['observations']):
            require(obs['start'].startswith(year) and obs['end'].startswith(year), item['id'])
            match = [r for r in records if all(r[k] == v for k, v in obs['where'].items())]
            require(len(match) == 1, item['id'])
            value = float(match[0][obs['field']])
            require(value == obs['value'], item['id'])
            if 'groups_compared' in item:
                require(int(match[0]['groups']) == item['groups_compared'], item['id'])
            values.append(value)
        require(values[1] - values[0] == item['change'], item['id'])
    print('Verified all 36 observations in 18 comparisons against exact CSV cells.')
    count = cells = 0
    for table in catalog['tables']:
        data = rows(table['id'])
        require(len(data) == table['rows'], table['id'])
        require(list(data[0]) == table['columns'], table['id'])
        require(file(table['script']).is_file(), table['script'])
        count += len(data)
        cells += len(data)*len(data[0])
    print(f'{count:,} rows and {cells:,} fields in 43 aggregate tables')
    m = rows('monthly')
    require(len(m) == 95 and m[0]['month']=='2019-01' and m[-1]['month']=='2026-11', 'Monthly coverage')
    for r in m:
        require(int(r['new'])+int(r['renewals'])==int(r['all']), r['month'])
    for r in rows('autumn'):
        group = [v for v in m if v['month'][:4]==r['year'] and v['month'][5:] in ('09','10','11')]
        for k in ('new','renewals','all'):
            require(sum(int(v[k]) for v in group)==int(r[k]), 'Autumn reconciliation')
    require(sum(int(x['all']) for x in m[-11:])==494736, 'January to November total')
    require([int(x['new']) for x in rows('autumn')[-2:]]==[62514,70717], 'New leases')
    require([int(x['renewals']) for x in rows('autumn')[-2:]]==[88433,78531], 'Renewals')
    starts = {x['month']: int(x['new']) for x in m}
    def period(year, first, last):
        return sum(starts[f'{year}-{i:02d}'] for i in range(first, last + 1))
    gains = [period(y, 9, 11) - period(y, 3, 5) for y in range(2019, 2027)]
    require(gains == [3997, 23511, 15827, 6619, 10741, 12187, 17485, 33089], 'Autumn gains')
    require(period(2026, 1, 11) == 200893 and period(2021, 1, 11) == 201064, 'Eleven months')
    pairs = []
    for y in range(2020, 2026):
        autumn = period(y, 9, 11) / period(y - 1, 9, 11) - 1
        quarter = period(y + 1, 1, 3) / period(y, 1, 3) - 1
        pairs.append((round(100 * autumn, 1), round(100 * quarter, 1)))
    require(pairs == [(24.9, 33.0), (25.5, 0.1), (-13.8, -9.8), (-0.9, -0.7), (-0.7, -3.7), (12.8, 3.2)], 'Six quarterly comparisons')
    areas = rows('districts-100')
    changes = sorted(int(x['net']) for x in areas)
    require(len(areas) == 77 and sum(n > 0 for n in changes) == 47 and sum(changes[-4:]) == 4270, 'Areas')
    revisions = rows('revisions-public')
    require(len(revisions) == 6, 'Six DLD snapshots')
    for r, v in zip(revisions, rows('vintage-autumn')):
        require(r['snapshot_date']==v['snapshot'] and r['all_autumn']==v['total26'], 'Revisions')
    tests = [r for r in rows('moving') if r['area']=='All']
    require([int(x['over_0']) for x in tests]==[72,485], 'Matched groups')
    require(int(tests[1]['groups'])==790 and int(tests[1]['over_5000'])==238, 'Moving threshold')
    one = next(x for x in rows('project-mix') if x['category']=='1BR' and x['year']=='2026')
    require(float(one['pooled_gap_aed'])==2000 and float(one['fixed_gap_aed'])==-3500, 'Project mix')
    for language in ('en', 'ar', 'ru', 'de', 'fr', 'hi'):
        graphics = json.loads(file('charts-'+language+'.json').read_text(encoding='utf-8'))
        require(len(set(v['id'] for v in graphics)) == len(graphics) == 15, 'Chart count')
        captions = file('captions-'+language+'.txt').read_text(encoding='utf-8')
        for item in graphics:
            require(item['language'] == language, 'Edition')
            require(item['file'] == 'graphics/'+item['id']+'-'+language+'.png', 'File name')
            require(item['caption'] in captions and item['url'] in captions, 'Caption')
            png = file(item['file']).read_bytes()
            require(png.startswith(bytes.fromhex('89504e470d0a1a0a')), item['id'])
            require(struct.unpack('>II',png[16:24]) == (2400,1350), item['id'])
            require(file(item['table']).is_file(), item['table'])
    with tempfile.TemporaryDirectory() as directory:
        dest = Path(directory)
        windows = rolling(file('data/monthly.csv'), dest/'six-month.csv')
        compare(dest/'six-month.csv', file('data/six-month.csv'))
        require(len(windows) == 90 and windows[-1]['new'] == 126570, 'Rolling series')
        require(windows[-1]['new'] > max(w['new'] for w in windows[:-1]), 'Rolling high')
        plots = build_chart_tables(rows, dest)
        require(len(plots) == 6, 'Derived plot count')
        for p in plots:
            compare(p, file('graphics/'+p.name))
        compare(scenarios(dest), file('renewal-example.csv'))
    print('Verified autumn totals, revisions, moving costs, project weights, 90 charts in six editions, 90 six-month windows, six plot tables and 99 example rows.')


if __name__ == '__main__':
    check()
