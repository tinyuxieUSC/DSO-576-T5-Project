import json
import pandas as pd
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


def test_detail_hides_small_group_coverage_and_keeps_counts():
    app = AppTest.from_string(SOURCE).run()
    assert not app.exception
    tables = [element.value for element in app.dataframe]
    annotated = [table for table in tables if 'coverage_note' in table.columns]
    assert len(annotated) == 3  # version summary, full versions, weekly evidence
    for table in annotated:
        small = table.total_listens.between(1, 4)
        assert table.loc[small, 'coverage_note'].str.contains('hidden').all()
        assert table.loc[small, 'coverage'].isna().all()
        assert table.loc[small, 'total_listens'].notna().all()
        assert table.loc[table.total_listens.ge(5), 'coverage_note'].eq('').all()
        assert table.loc[table.total_listens.ge(5), 'coverage'].eq(1.0).all()
    weekly = annotated[-1]
    assert weekly.loc[weekly.total_listens.isna(), 'coverage_note'].eq('').all()
    assert weekly.loc[weekly.total_listens.isna(), 'coverage'].isna().all()


def test_weekly_coverage_shows_denominator_and_warning_in_tooltip():
    app = AppTest.from_string(SOURCE).run()
    assert not app.exception
    chart = app.get('vega_lite_chart')[-1]
    specification = json.loads(chart.proto.spec)
    tooltip = specification['vconcat'][1]['encoding']['tooltip']
    fields = {entry['field'] for entry in tooltip}
    assert {'week_start', 'coverage', 'total_listens', 'coverage_note'} <= fields
    assert any('Coverage is hidden' in caption.value for caption in app.caption)


def test_weekly_bars_do_not_stack_and_use_plain_language():
    app = AppTest.from_string(SOURCE).run()
    assert not app.exception
    spec = json.loads(app.get('vega_lite_chart')[-1].proto.spec)
    counts = spec['vconcat'][0]
    assert counts['encoding']['y']['stack'] is None
    assert counts['encoding']['color']['field'] == 'label'
    assert 'Total listens' in str(counts['transform'])
    assert 'Without usable recording MBID' in str(counts['transform'])


def test_weekly_charts_share_dates_and_trim_empty_outer_weeks():
    source = SOURCE.replace(
        "week_start=pd.date_range('2026-01-05', periods=6, freq='7D'),\n                         total_listens=counts+[float('nan')]",
        "week_start=pd.to_datetime(['2005-01-03','2026-01-05','2026-01-12','2026-01-19','2026-01-26','2026-02-02']),\n                         total_listens=[float('nan'),2,4,5,100,float('nan')]",
    )
    assert source != SOURCE
    app = AppTest.from_string(source).run()
    assert not app.exception
    spec = json.loads(app.get('vega_lite_chart')[-1].proto.spec)
    assert spec['resolve']['scale']['x'] == 'shared'
    import pyarrow.ipc as ipc
    frame = ipc.open_stream(app.get('vega_lite_chart')[-1].proto.datasets[0].data.data).read_all().to_pandas()
    dates = frame.week_start.dt.strftime('%Y-%m-%d').tolist()
    assert dates == ['2026-01-05','2026-01-12','2026-01-19','2026-01-26']
    assert frame.coverage.iloc[:2].isna().all()
    assert frame.coverage.iloc[2] == 1.0
