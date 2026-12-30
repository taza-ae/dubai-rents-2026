"""Make each chart's plotted values available in one small standalone table."""
import csv,io
from pathlib import Path
def build_chart_tables(read,web):
    monthly={r['month']:int(r['new']) for r in read('monthly')}
    def output(name,cols,values):
        f=web/('plot-'+name+'.csv')
        with f.open('w',encoding='utf-8',newline='')as h:
            c=csv.writer(h)
            c.writerow(cols.split())
            c.writerows(values)
        return f
    exports=[]
    def chart(name,cols,values):
        exports.append(output(name,cols,values))
    diffs=[(i,monthly[f'2025-{i:02d}'],monthly[f'2026-{i:02d}'])for i in range(3,12)]
    chart('seasons','month new_2025 new_2026 change_new',[(i,a,b,b-a)for i,a,b in diffs])
    chart('concentration','dld_area autumn_new_change_2026_vs_2025 september_change october_change november_change',concentration(read))
    all_groups=read('switches')
    n25=sum(int(v)for k,v in all_groups[0].items() if k!='new_vs_renewal_2025')
    n26=sum(int(r['lower_2026'])for r in all_groups)
    assert n25==72 and n26==485
    chart('renewal','year matched_groups lower_new_rent lower_new_pct lower_in_both',[(yr,790,k,round(k/790*100,1),int(all_groups[0]['lower_2026']))for yr,k in [(2025,n25),(2026,n26)]])
    completed=read('completed-projects')
    chart('supply','year projects_completed_jan_nov new_leases_sep_nov_linked_to_same_year_completion',[(r['year'],sum(int(t[r['year']])for t in completed),r['linked_to_project_completed_that_year_by_start_date'])for r in read('completion-link')])
    starts={int(t['completion_month']):int(t['new_autumn_leases'])for t in read('project-timing') if t['year']=='2026'}
    chart('april','month new_leases_starting projects_completed autumn_new_leases_from_completion_cohort',[(f"2026-{r['month']}",monthly['2026-'+r['month']],r['2026'],starts[int(r['month'])]) for r in completed])
    top=sorted((r for r in read('moving')if r['year']=='2026'and r['area']!='All'),key=lambda r:-int(r['groups']))[:7]
    top.sort(key=lambda r:-int(r['over_5000'])/int(r['groups']))
    earlier={r['area']:r['over_5000'] for r in read('moving') if r['year']=='2025'}
    chart('moving-areas','area matched_groups over_5000_autumn_2025 over_5000_autumn_2026',[(r['area'],r['groups'],earlier[r['area']],r['over_5000'])for r in top])
    return exports


def concentration(read):
    monthly={r['month']:int(r['new']) for r in read('monthly')}
    cities=[monthly[f'2026-{m}']-monthly[f'2025-{m}'] for m in ['09','10','11']]
    rows=[(r['area'],int(r['net']),*[int(r['delta_new_'+m]) for m in ['09','10','11']])
          for r in read('districts-100')[:4]]
    rest=[n-sum(r[j+2] for r in rows) for j,n in enumerate(cities)]
    rows.extend([('All other areas',sum(rest),*rest),('Dubai total',sum(cities),*cities)])
    assert all(r[1]==sum(r[2:]) for r in rows)
    assert sum(cities)==8203 and sum(rest)==3933 and rest[-1]==-228
    return rows
