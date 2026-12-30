"""Rebuild the 43 aggregate tables and the six-month comparison from archived releases, using only local files."""
import argparse
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from compare_release import verify

HERE = Path(__file__).resolve().parent
VINTAGES = ('2026-11-23', '2026-12-01', '2026-12-11', '2026-12-22', '2026-12-24', '2026-12-29')
OTHERS = ('levels', 'monthly_change', 'annual_change', 'airport', 'taxis', 'metro', 'population', 'gdp')


def inputs(manifest):
    paths = json.loads(manifest.read_text(encoding='utf-8'))
    paths = {k: (manifest.parent / paths[k]).resolve() for k in VINTAGES + OTHERS}
    for day in VINTAGES:
        folder = paths[day]
        files = list(folder.glob('rent_contracts_*.csv.gz'))
        if len(files) != 11 or any(not f.name.startswith('rent_contracts_'+day+'_') for f in files):
            raise ValueError(f'Expected one complete 11-part release dated {day}')
    latest = paths[VINTAGES[-1]]
    for prefix, count in [('projects_2026-12-01_', 1), ('transactions_2026-12-29_', 2)]:
        if len(list(latest.glob(prefix+'*.csv.gz'))) != count:
            raise ValueError('Missing DLD archive files for '+prefix)
    for key in OTHERS:
        if not paths[key].is_file():
            raise FileNotFoundError(paths[key])
    return paths


def run(name, *params):
    print('Rebuilding', name, flush=True)
    subprocess.run([sys.executable, '-B', HERE/(name+'.py'), *params], check=True)


def rebuild(paths, folder, jobs):
    folder.mkdir(parents=True, exist_ok=False)
    d = [paths[k] for k in VINTAGES]
    raw = d[-1]
    temp = folder/'intermediate'
    temp.mkdir()
    def task(name, *params):
        return (name, *params)
    tasks = [
        task('seasonal', *d[1:], '--output', temp/'seasonal'),
        task('revisions', *d, '--output', temp/'revisions'),
        task('autumn_checks', *d[1:], '--output', temp/'autumn-checks.csv'),
        task('reproduce', raw, '--output', temp/'rents'),
        task('rent_checks', raw, temp/'rent-checks.csv'),
        task('lease_mix', '--archives', raw, '--districts', HERE/'districts.csv', '--output', temp/'mix'),
        task('one_bedroom', '--archives', raw, '--output', temp/'one'),
        task('matched_checks', raw, temp/'matched'),
        task('lease_values', raw, '--output', temp/'lease-values.csv'),
        task('sale_checks', raw, temp/'sale-checks.csv'),
        task('metro', paths['metro'], temp/'metro-stations.csv'),
        task('economic_output', paths['gdp'], temp/'quarterly-output.csv'),
    ]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(run, *args) for args in tasks]
        for result in futures:
            result.result()
    run('merge_indices', temp/'rents', temp/'sale-checks.csv', paths['levels'],
        paths['monthly_change'], paths['annual_change'], temp/'merged')
    run('context_tables', temp/'rents/monthly.csv', temp/'revisions/vintage-months.csv',
        paths['airport'], paths['taxis'], paths['population'], temp/'context')
    output = folder/'data'
    output.mkdir()
    for source in sorted(temp.rglob('*.csv')):
        if source.parent == temp/'rents' and (temp/'merged'/source.name).is_file():
            continue
        dest = output/source.name
        if dest.exists():
            raise ValueError('Overlapping output '+dest.name)
        shutil.copyfile(source, dest)
    run('city_quarters', output, output/'city-quarters.csv')
    run('rolling', output/'monthly.csv', output/'six-month.csv')
    if len(list(output.glob('*.csv'))) != 44:
        raise ValueError('Incomplete aggregate output')
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--jobs', type=int, default=1, choices=(1, 2, 3, 4))
    parser.add_argument('--check', type=Path, help='Compare after all 44 tables have been written')
    args = parser.parse_args()
    results = rebuild(inputs(args.inputs), args.output, args.jobs)
    if args.check:
        verify(results, args.check)
