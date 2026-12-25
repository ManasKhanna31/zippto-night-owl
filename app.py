import csv
from pathlib import Path
import streamlit as st
from explore import get,show,cities,ask,money

st.set_page_config(page_title='Zippto | Night Owl',layout='wide')
def read(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))

policy={row['city']:{k:float(v) for k,v in row.items() if k!='city'} for row in read('policy')}
tests={row['metric']:{k:float(v) for k,v in row.items() if k!='metric'} for row in read('experiment')}
base='https://manaskhanna31.github.io/zippto-night-owl/'
repo='https://github.com/ManasKhanna31/zippto-night-owl/blob/main/'
st.markdown("""<div style="background:#102c40;color:white;padding:22px 26px;border-radius:13px;border-left:6px solid #4ed1ad">
<div style="font-size:12px;letter-spacing:2px;color:#99efd2">ZIPPTO &nbsp; / &nbsp; NIGHT OWL &nbsp; • &nbsp; 28 SEP – 22 NOV 2026</div>
<div style="font-size:30px;font-weight:700;line-height:1.3;margin:9px 0">Nights lost ₹6.32 lakh in eight weeks</div>
<div style="color:#deebf5">The waiver lifted frequency by 14.86%. Each assigned user generated ₹3.78 more before fees, but gave up ₹16.25 in fees.</div></div>""",unsafe_allow_html=True)
st.markdown(f'[CFO memo]({base}memo.pdf)　 [Full report]({base}report.pdf)　 [12 answers + SQL]({repo}answers.md)　 [Fast view]({base})')
ops,pricing,growth,chat,audit=st.tabs(['Operations','Pricing decision','Experiment','Ask the data','Audit & SQL'])

with ops:
    c=st.columns(4)
    city=c[0].selectbox('City',['All',*cities])
    band=c[1].selectbox('Hour band',['Night','Day','All'])
    week=c[2].selectbox('Launch week',['All',*range(1,9)])
    arm=c[3].selectbox('Experiment',['All','free_delivery','control'])
    from explore import rows
    store='All'
    if city!='All':
        store=st.selectbox('Store',['All']+sorted({v['store_id'] for v in rows if v['city']==city and v['band']==band and v['store_id']!='All'}))
    r=get(city,band,week,arm,store)
    if r:
        for col,(key,val) in zip(st.columns(6),show(r).items()):
            col.metric(key,val)
        st.caption(f"{city} / {store} • {r['buyers']:,} buyers • {money(r['total'])} contribution • {money(r['refund'])} refunded. Repeat counts buyers with 2+ deliveries in this slice.")
        left,right=st.columns(2)
        with left:
            st.subheader('What one order earns')
            st.caption(f"22% × ({money(r['aov'])} GMV − {money(r['discount'])} discount) + {money(r['fee'])} fee")
            bridge={'Net revenue':r['revenue'],'Rider':-r['rider'],'Packaging':-r['pack'],'Store':-r['fixed']/r['orders'],'Contribution':r['margin']}
            for label,value in bridge.items():
                shade='#cf6447' if value<0 else '#14947e'
                width=100*abs(value)/max(abs(v) for v in bridge.values())
                st.markdown(f'<div style="display:grid;grid-template-columns:110px 1fr 90px;align-items:center;font-size:14px"><span>{label}</span><div style="background:{shade};height:11px;border-radius:3px;width:{width}%"></div><b style="text-align:right">{money(value)}</b></div>',unsafe_allow_html=True)
        with right:
            measure=st.radio('Weekly trend',['Orders','CM / order','AOV'],horizontal=True)
            key={'Orders':'orders','CM / order':'margin','AOV':'aov'}[measure]
            series=[get(city,band,i,arm,store) for i in range(1,9)]
            st.bar_chart({measure:[v[key] if v else None for v in series],'Week':list(range(1,9))},x='Week',y=measure,color='#168579',height=225)
        st.subheader('Select a city above to explore stores' if city=='All' else 'Stores in '+city)
        peers=[v for v in rows if v['band']==band and v['arm']==arm and v['week']==week and
            ((city=='All' and v['city']!='All' and v['store_id']=='All') or
            (city!='All' and v['city']==city and v['store_id']!='All'))]
        st.table([{'Location':v['city'] if city=='All' else v['store_id'],**dict(list(show(v).items())[:7])} for v in sorted(peers,key=lambda v:-v['margin'])])
        st.caption('Night starts at midnight and ends before 04:00 IST. Week 1 starts 28 September. Store allocations stay fixed when filtering. The trend spans all weeks. Peer comparisons include the whole selected city.')
    else:
        st.info('No orders in this selection.')
with pricing:
    st.subheader('Would charging ₹25 save the night shift?')
    st.write('Only Bengaluru clears zero across its entire 95% interval. Mumbai is close enough to test. Gurugram and Hyderabad remain deeply negative even with the fee.')
    st.table([{'City':k,'Observed':money(v['observed']),'Everyone pays':money(v['paid_cm']),'95% low':money(v['paid_cm_low']),'95% high':money(v['paid_cm_high']),'Everyone free':money(v['free_cm'])} for k,v in policy.items()])
    st.caption('Eight-week night contribution. Within each city, scale average variable contribution per assigned user in each arm to all users and subtract the full roster once. Pointwise intervals use user-level variance. Assumes unchanged capacity, mix within arm and no spillovers.')
    st.subheader('When would closing save cash?')
    a,b=st.columns(2)
    market=a.selectbox('Paid service scenario',['All',*cities])
    avoid=b.slider('Share of staffing cost saved on closure (%)',0,100,75,5)
    v=policy[market]
    lost=v['paid_cm']+v['cost']
    saved=avoid*v['cost']/100
    for col,label,value in zip(st.columns(3),['Costs avoided','Variable CM lost','Net gain from closure'],[saved,lost,saved-lost]):
        col.metric(label,money(value))
    st.info(f"Closure requires savings above {v['avoidable_pct']:.1f}% of store expense to improve night contribution. This assumes no orders move to other stores or daytime. Check payroll commitments before acting.")
    st.markdown(f'[Policy estimates and intervals]({base}policy.csv) · [Calculation]({repo}policy.py)')
with growth:
    st.subheader('The fee waiver changed frequency more than reach')
    st.caption('42,000 assigned users • free minus control • pointwise 95% intervals • pp = percentage points')
    def estimates(names):
        output=[]
        for name in names:
            t=tests[name]
            output.append({'Outcome':name,**{k.title():f'{t[k]:.4f}' for k in ['control','free','delta','low','high']},'p':'<0.001' if t['p']<0.001 else f"{t['p']:.3f}"})
        st.table(output)
    estimates(['Conversion pp','Frequency','Per buyer','AOV','CM/order','Variable/user','Both halves pp','Late active pp','Day change'])
    st.caption('Both halves counts users who ordered at night in weeks 1–4 and 5–8. Late active counts anyone ordering at night in weeks 5–8. Day change subtracts eight pre-launch weeks from eight post-launch weeks.')
    st.subheader('Extra night orders per 1,000 assigned users')
    st.line_chart({k:[round(tests['W'+str(i)][k]*1000,2) for i in range(1,9)] for k in ['delta','low','high']} | {'Week':list(range(1,9))},x='Week',y=['delta','low','high'])
    st.write('The weekly gap fell by 11.92 orders per 1,000 from the first half to the second (95% interval 7.92–15.93). More customers bought in both halves, but week eight alone shows no clear advantage. Persistence after withdrawal remains untested.')
    st.caption('The assignment split passed a binomial check (p = 0.341). Adjusting for signup age, city and prior demand changed the frequency difference from 0.0966 to 0.0968. A 2,000-draw customer bootstrap puts relative lift at 10.16% to 19.72%.')
with chat:
    st.subheader('Ask the data')
    st.caption('Independent of Operations filters. This local keyword tool compares published slices. Check the returned scope. Unspecified dimensions default to All. Try “night margin by city” or “Mumbai night free vs control by week”.')
    with st.form('query'):
        question=st.text_input('Question','Night vs day')
        submitted=st.form_submit_button('Compare')
    if 'history' not in st.session_state:
        st.session_state.history=['Night vs day']
    if submitted and question.strip():
        st.session_state.history=([question]+[q for q in st.session_state.history if q!=question])[:4]
    for prompt in st.session_state.history:
        st.text(prompt)
        answer=ask(prompt)
        if isinstance(answer,str):
            st.info(answer)
        else:
            st.dataframe(answer,hide_index=True)
with audit:
    st.subheader('How 340,249 rows became 316,981 deliveries')
    st.write('Normalize 102,224 UTC events and 102,359 noncanonical city labels. Remove 3,702 repeated event IDs and 900 tests. Link 10,005 refunds to their parent deliveries. Exclude 8,661 cancellations. Launch accounts for 173,726 deliveries.')
    st.caption('16 stores × 56 nights × ₹2,300 = ₹2,060,800. The calendar includes all 896 shifts. No empty shifts were observed.')
    st.markdown(f'[Pipeline]({repo}build.py) · [Hourly economics]({base}city_hour.csv) · [Experiment data]({base}experiment.csv)')
    for line in Path('answers.md').read_text().splitlines()[4:]:
        title,answer,query=line.strip('|').split('|')
        with st.expander(title.strip()):
            st.text(answer.replace('<br>','\n').strip())
            st.code(query.strip().removeprefix('<code>').removesuffix('</code>'),language='sql')
