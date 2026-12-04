import json

from streamlit.testing.v1 import AppTest


SOURCE = '''
import pandas as pd
from outreach.views import detail
row = dict(client='example', rank=1, client_type='regular', score=1.0,
           total_listens=112, distinct_accounts=100, affected_accounts=0,
           coverage=1.0, with_recording_mbid=112, missing_recording_mbid=0,
           absent_recording_mbid=0, invalid_recording_mbid=0,
           unknown_account_listens=0, unknown_version_listens=0)
counts = [1, 2, 4, 5, 100]
versions = pd.DataFrame(dict(client_version=['v1','v2','v4','v5','v100'],
                            total_listens=counts, missing_recording_mbid=[0]*5,
                            coverage=[1.0]*5))
weeks = pd.DataFrame(dict(week_start=pd.date_range('2026-01-05', periods=6, freq='7D'),
                         total_listens=counts+[float('nan')],
                         missing_recording_mbid=[0]*5+[float('nan')],
                         coverage=[1.0]*5+[float('nan')], partial_week=[False]*6))
sensitivity = pd.DataFrame([dict(client='example', rank=1, score=1.0)])
detail(row, versions, weeks, sensitivity)
'''


def test_detail_hides_low_count_rates_and_keeps_the_counts_visible():
    app = AppTest.from_string(SOURCE).run()
    assert not app.exception

    tables = [element.value for element in app.dataframe]
    annotated = [table for table in tables if 'coverage_note' in table.columns]
    assert len(annotated) == 3  # version gaps, all versions, and weekly evidence
    for table in annotated:
        small = table.total_listens.between(1, 4)
        assert table.loc[small, 'coverage_note'].str.contains('hidden').all()
        assert table.loc[small, 'coverage'].isna().all()
        assert table.loc[small, 'total_listens'].notna().all()
        normal = table.total_listens.ge(5)
        assert table.loc[normal, 'coverage_note'].eq('').all()
        assert table.loc[normal, 'coverage'].eq(1.0).all()

    weekly = annotated[-1]
    assert weekly.loc[weekly.total_listens.isna(), 'coverage_note'].eq('').all()
    assert weekly.loc[weekly.total_listens.isna(), 'coverage'].isna().all()
    assert any('Coverage is hidden for groups with fewer than 5 listens' in item.value
               for item in app.caption)


def test_weekly_chart_tooltip_keeps_the_rate_denominator_and_caution():
    app = AppTest.from_string(SOURCE).run()
    assert not app.exception
    chart = app.get('vega_lite_chart')[-1]
    spec = json.loads(chart.proto.spec)
    tooltip = spec['vconcat'][1]['encoding']['tooltip']
    fields = {entry['field'] for entry in tooltip}
    assert {'week_start', 'coverage', 'total_listens', 'coverage_note'} <= fields
