"""Streamlit entry point: configuration, controls, shared selection, wiring."""
from datetime import date
from pathlib import Path
import streamlit as st
from outreach.setup import load_config, cli_args, DataFilters
from outreach.loader import open_prepared, get_data_status, get_client_metrics, get_version_metrics, get_weekly_metrics, get_account_distribution
from outreach.filters import rank_clients, rank_sensitivity, estimate_scenarios
from outreach import views

st.set_page_config(page_title='Client Metadata Outreach Prioritizer',page_icon='◈',layout='wide')
st.markdown('''<style>
.block-container{max-width:1400px;padding-top:2.3rem}h1{letter-spacing:-.045em;font-weight:650!important}
[data-testid="stMetricValue"]{font-variant-numeric:tabular-nums} [data-testid="stSidebar"]{border-right:1px solid #dce6e2}
</style>''',unsafe_allow_html=True)

@st.cache_data(show_spinner=False,max_entries=48)
def client_query(fingerprint,mode,query,budget,_data):
    return get_client_metrics(_data,query)

@st.cache_data(show_spinner=False,max_entries=64)
def detail_query(fingerprint,mode,query,client,grouping,budget,_data):
    return (get_version_metrics if grouping=='version' else get_weekly_metrics)(_data,query,client)


@st.cache_data(show_spinner=False,max_entries=64)
def distribution_query(fingerprint,mode,query,client,budget,_data):
    return get_account_distribution(_data,query,client)


@st.cache_resource(show_spinner="Preparing the demonstration sample…")
def prepare_portable_sample(config_path, source_signature):
    from outreach.prepare import prepare_data
    return prepare_data(load_config(config_path, "sample"))


def main():
    args=cli_args()
    # Streamlit Cloud may run this entry point from the repository root.
    # Use the bundled sample only when the default config is absent there.
    if args.config == 'config.toml' and not Path(args.config).exists():
        cloud_config = Path(__file__).resolve().parent / 'config.cloud.toml'
        if cloud_config.is_file():
            config = load_config(cloud_config, 'sample')
            watched = [config.path, Path(__file__).resolve().parent / 'outreach/data_rules.py', *config.inputs()]
            signature = tuple((str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in watched)
            prepare_portable_sample(str(cloud_config), signature)
            args.config, args.mode = str(cloud_config), 'sample'
    st.caption('METABRAINZ · OUTREACH PLANNING')
    st.title('Client metadata outreach prioritizer')
    st.write('Choose which observed ListenBrainz client maintainer to investigate first for better recording identifiers.')
    try:
        config=load_config(args.config,args.mode)
        data=open_prepared(config)
        status=get_data_status(data)
    except (ValueError,OSError,KeyError) as e:
        st.error(str(e))
        st.code(f'python -m outreach.prepare --config "{args.config}" --mode {args.mode or "sample"}')
        return
    d=config.defaults
    with st.sidebar:
        st.header('Decision settings')
        st.badge(f'{data.mode.upper()} DATA',color='blue' if data.mode=='sample' else 'green')
        dates=st.date_input('Inclusive UTC playback dates',value=(status.start,status.end),min_value=status.start,max_value=status.end)
        exclude=st.toggle('Exclude classified importers',value=d['exclude_importers'])
        floor=d['minimum_accounts_floor']
        default_minimum=max(d['minimum_accounts'],floor)
        if '_valid_minimum_accounts' not in st.session_state:
            st.session_state['_valid_minimum_accounts']=default_minimum
        requested_minimum=st.number_input('Minimum distinct accounts',min_value=0,value=default_minimum,step=1)
        if requested_minimum < floor:
            minimum=st.session_state['_valid_minimum_accounts']
            minimum_error=f'Minimum distinct accounts must be at least {floor}. Keeping the previous valid minimum of {minimum:,}.'
        else:
            minimum=int(requested_minimum)
            st.session_state['_valid_minimum_accounts']=minimum
            minimum_error=None
        reach=st.slider('Affected-account reach weight (%)',0,100,round(d['reach_weight']*100))/100
        st.caption(f'Missing-ID volume weight: {1-reach:.0%}')
        target=st.slider('Scenario target coverage (%)',0,100,round(d['target_coverage']*100))/100
        st.caption(f'Using minimum distinct accounts: {minimum:,}. Account floor: {floor}. This is not an anonymity guarantee.')
    if minimum_error:
        st.error(minimum_error)
    if len(dates)!=2:
        st.info('Choose both endpoints of the playback date range.')
        return
    try:
        query=DataFilters(dates[0],dates[1],exclude,int(minimum))
        with st.spinner('Querying prepared aggregates…'):
            metrics=client_query(data.fingerprint,data.mode,query,data.memory_budget_mb,data)
    except (ValueError,MemoryError,OSError) as e:
        st.error(str(e))
        return
    ranked=rank_clients(metrics,reach)
    choices=ranked.client.tolist()
    removed={}
    detail_client=st.session_state.get('detail_client')
    if detail_client is not None and detail_client not in choices:
        removed.setdefault(detail_client,set()).add('Client detail')
        st.session_state['detail_client']=None
    if 'comparison_clients' in st.session_state:
        comparison_clients=st.session_state['comparison_clients']
        for client in comparison_clients:
            if client not in choices:
                removed.setdefault(client,set()).add('comparison')
        st.session_state['comparison_clients']=[c for c in comparison_clients if c in choices]
    if removed:
        previous_counts=st.session_state.get('_eligible_client_accounts',{})
        criteria=(f'playback dates {query.start} to {query.end}; importer exclusion '
                  f'{"on" if exclude else "off"}; minimum {minimum:,} distinct accounts')
        notices=st.session_state.setdefault('_selection_filter_notices',[])
        for client,locations in sorted(removed.items()):
            places=' and '.join(sorted(locations))
            last_count=previous_counts.get(client)
            count_note=f' Last shown: {last_count:,} distinct accounts.' if last_count is not None else ''
            notices.append(f'{client} was removed from {places} because it no longer meets the active filters '
                           f'({criteria}).{count_note}')
    st.session_state['_eligible_client_accounts']={
        row.client:int(row.distinct_accounts) for row in ranked.itertuples(index=False)
    }
    notices=st.session_state.get('_selection_filter_notices',[])
    if notices:
        st.warning(' '.join(notices))
        if st.button('Dismiss selection notice',key='dismiss_selection_filter_notice'):
            st.session_state['_selection_filter_notices']=[]
            st.rerun()
    with st.sidebar:
        selected=st.selectbox('Inspect a client',choices,index=None,placeholder='Select a candidate',key='detail_client')
        clients=st.multiselect('Compare two or three clients',choices,max_selections=3,key='comparison_clients')
    st.caption(f'{data.mode.upper()} · {status.accepted:,} accepted source events · playback {query.start} → {query.end} · importer exclusion {"on" if exclude else "off"}')
    st.caption(views.LIMITATION)
    if data.mode == 'sample':
        st.caption('Sample scope: listens were submitted on one day; playback dates can span many years. The playback filter does not change the submission day.')
    with st.expander('Source provenance, quality, and methodology'):
        st.write('Submission collection interval(s):',status.provenance['source_intervals'] or ('One submission day in the course sample; exact interval unavailable' if data.mode == 'sample' else 'Unknown'))
        st.write('Available observed playback dates:',f'{status.start} → {status.end}')
        st.write('Prepared fingerprint:',data.fingerprint)
        st.json({'quality':status.provenance['quality'],'accepted':status.accepted,'rejected':status.provenance['rejected'],
                 'inputs':status.provenance['input_records'],'classification':config.classification,'aliases':config.aliases})
        for warning in status.warnings: st.warning(warning)
        st.caption(views.FORMULA)
    scenarios=estimate_scenarios(ranked,clients,target)
    row=ranked.loc[ranked.client==selected].iloc[0].to_dict() if selected in choices else None
    versions=weeks=distribution=None
    try:
        if row:
            versions=detail_query(data.fingerprint,data.mode,query,selected,'version',data.memory_budget_mb,data)
            distribution=distribution_query(data.fingerprint,data.mode,query,selected,data.memory_budget_mb,data)
            if (query.end-query.start).days>=7:
                weeks=detail_query(data.fingerprint,data.mode,query,selected,'week',data.memory_budget_mb,data)
    except (MemoryError,OSError,ValueError) as e:
        st.error(str(e))
        return
    metadata={'mode':data.mode,'fingerprint':data.fingerprint,'playback_start':str(query.start),'playback_end':str(query.end),
              'source_files':[Path(i['path']).name for i in status.provenance.get('inputs',[])],
              'source_intervals':status.provenance['source_intervals'],'accepted_events':status.accepted,
              'exclude_importers':exclude,'minimum_accounts':minimum,'account_floor':d['minimum_accounts_floor'],
              'reach_weight':reach,'volume_weight':1-reach,'target_coverage':target,'methodology':views.FORMULA,
              'limitations':views.LIMITATION+' '+views.SCENARIO_WARNING,'account_counts_note':views.NONADDITIVE,
              'warnings':status.warnings,'comparison_clients':clients,
              'version_evidence':versions.to_dict('records') if versions is not None else []}
    tabs=st.tabs(['Shortlist','Client detail','Scenario comparison','Briefing'],key='active_tab',on_change='rerun')
    with tabs[0]:
        clicked=views.shortlist(ranked,d['shortlist_size'])
        if clicked and clicked!=selected:
            # Apply before the next run's selector is instantiated.
            st.session_state['_pending_client']=clicked
            st.rerun()
    with tabs[1]:
        views.detail(row,versions,weeks,rank_sensitivity(metrics,[0,.5,1,reach]),distribution,
                     f'SAMPLE: listens were submitted on one day; selected UTC playback dates {query.start} to {query.end}.' if data.mode == 'sample'
                     else f'FULL mode; UTC playback {query.start} to {query.end}.')
    with tabs[2]: views.comparison(scenarios)
    with tabs[3]: views.briefing(ranked,row,scenarios,metadata)

if '_pending_client' in st.session_state:
    st.session_state['detail_client']=st.session_state.pop('_pending_client')
    st.session_state['active_tab']='Client detail'
main()
