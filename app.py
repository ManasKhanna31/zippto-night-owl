import json
from pathlib import Path
import streamlit as st

st.set_page_config(page_title='Zippto | Night Owl',layout='wide')
st.caption('ZIPPTO   /   FINANCE & GROWTH     •     28 SEP – 22 NOV 2026     •     IST')
st.title('Night Owl economics')
st.markdown('[Fast dashboard](https://manaskhanna31.github.io/zippto-night-owl/) · [Report](https://manaskhanna31.github.io/zippto-night-owl/report.pdf) · [SQL and answers](https://github.com/ManasKhanna31/zippto-night-owl/blob/main/answers.md)')
rows=json.loads(Path('cube.json').read_text())
c=st.columns(4)
city=c[0].selectbox('City',['All','Bengaluru','Gurugram','Hyderabad','Mumbai'])
band=c[1].selectbox('Hour band',['Night','Day','All'])
week=c[2].selectbox('Launch week',['All',*range(1,9)])
arm=c[3].selectbox('Experiment',['All','free_delivery','control'])
def get(city,week,store='All'):
    return next((r for r in rows if (r['city'],r['band'],r['week'],r['arm'],r['store_id'])==(city,band,week,arm,store)),None)
store='All'
if city!='All':
    store=st.selectbox('Store',['All']+sorted({r['store_id'] for r in rows if r['city']==city and r['band']==band and r['store_id']!='All'}))
r=get(city,week,store)
if not r:
    st.info('No deliveries here. Choose another store or band.')
    st.stop()
def metrics(r):
    return {'Orders':f"{r['orders']:,}",'GMV':f"₹{r['gmv']:,.0f}",'AOV':f"₹{r['aov']:.2f}",'CM / order':f"₹{r['margin']:.2f}",'Repeat':f"{r['repeat']:.2%}",'On time':f"{r['on_time']:.2%}"}
for col,(key,val) in zip(st.columns(6),metrics(r).items()):
    col.metric(key,val)
st.write(f"**₹{r['total']:,.2f} contribution** across {r['buyers']:,} buyers after ₹{r['fixed']:,.2f} of store costs.")
st.subheader('Weekly orders • all eight launch weeks')
st.bar_chart({'Orders':[(get(city,i,store) or {}).get('orders',0) for i in range(1,9)],'Week':list(range(1,9))},x='Week',y='Orders',color='#168579')
st.subheader('Cities' if city=='All' else 'Stores in '+city)
peers=[v for v in rows if v['band']==band and v['arm']==arm and v['week']==week and
       ((city=='All' and v['city']!='All' and v['store_id']=='All') or
        (city!='All' and v['city']==city and v['store_id']!='All'))]
st.table([{'Location':v['city'] if city=='All' else v['store_id'],**metrics(v)} for v in peers])
st.caption('Select a city above to drill into stores. Night runs from midnight to 04:00 exclusive. Repeat counts buyers with at least two deliveries in the slice. Week 1 starts 28 September.')
