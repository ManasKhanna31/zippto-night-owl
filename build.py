"""Run with the extracted dataset directory as argument. No IDs exported."""
import sys,json,sqlite3,re
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats
root=Path(sys.argv[1])
def read(name):
    return pd.read_csv(root/(name+'.csv'))
raw=read('orders')
stores=read('stores').set_index('store_id')
rider=read('cost_rider_by_hour').set_index('hour').rider_cost_per_order
cost=json.loads((root/'cost_sheet.json').read_text())
fee=cost['night_store_cost_per_store_per_night_inr']
a=read('experiment_assignment').set_index('customer_id')
customers=read('customers').set_index('customer_id')
assert a.index.is_unique and a.index.symmetric_difference(customers.index).empty
assert a.assigned_at.eq('2026-09-28').all()
start=pd.Timestamp('2026-09-28')
z=raw.created_at.str.endswith('Z')
assert z.equals(raw.source_system.eq('legacy_pos'))
d=raw.copy()
d['ts']=pd.to_datetime(raw.created_at,format='mixed',utc=True).dt.tz_localize(None)+pd.to_timedelta(z.astype(int)*330,unit='min')
d.city=d.store_id.map(stores.city)
print('changed cities',d.city.ne(raw.city).sum(),'time window switches',((d.ts.dt.hour<4)!=(raw.created_at.str[11:13].astype(int)<4)).sum())
print('duplicates',d[d.duplicated('order_id',False)].groupby('order_id').ts.nunique().value_counts())
assert len(d.drop(columns=['source_system','created_at']).drop_duplicates())==d.order_id.nunique()
d=d.drop_duplicates('order_id')
print(len(d),d.is_test.sum())
d=d[~d.is_test]
print(d.status.value_counts())
r=d[d.status=='REFUNDED']
assert (r.gmv<0).all() and r.order_id.str.endswith('-R').all()
refund=(-r.gmv).groupby(r.order_id.str.removesuffix('-R')).sum()
d=d[d.status=='DELIVERED'].copy()
d['refund']=d.order_id.map(refund).fillna(0)
print('matched',d.refund.gt(0).sum(),'orphan',len(refund)-d.refund.gt(0).sum(),d.ts.min(),d.ts.max())
assert d.delivered_minutes.notna().all() and d.city.notna().all()
d['ontime']=d.delivered_minutes<=d.promised_minutes
d['hour']=d.ts.dt.hour
d['band']=np.where(d.hour<4,'Night','Day')
d['week']=(d.ts-start).dt.days//7+1
d['arm']=d.customer_id.map(a.experiment_group)
assert d.arm.notna().all()
db=sqlite3.connect(':memory:')
raw[['order_id','created_at']].to_sql('raw',db,index=False)
d[['order_id']].to_sql('orders',db,index=False)
a.to_sql('assignment',db)
pre=d[d.week<=0]
x=d[d.week>0].copy()
x['date']=x.ts.dt.normalize()
x['revenue']=(x.gmv-x.discount)*cost['gross_margin_on_goods']+x.delivery_fee
x['rider']=x.hour.map(rider)
x['pack']=cost['packaging_cost_per_order']
x['variable']=x.revenue-x.rider-x.pack
n=x[x.band=='Night']
grid=pd.MultiIndex.from_product([stores.index[stores.night_enabled],pd.date_range(start,periods=56)],names=['store_id','date'])
counts=n.groupby(['store_id','date']).size().reindex(grid,fill_value=0)
assert counts.sum()==len(n)
empty=counts[counts==0].reset_index()
print('empty',len(empty),empty.groupby('store_id').size())
# Pool the cost of idle nights within the same store and week.
empty['week']=(empty.date-start).dt.days//7+1
idle=empty.groupby(['store_id','week']).size()*fee
nw=n.groupby(['store_id','week']).size()
assert idle.index.isin(nw.index).all()
direct=fee/n.groupby(['store_id','date']).order_id.transform('size')
extra=(idle.reindex(nw.index,fill_value=0)/nw).reindex(pd.MultiIndex.from_frame(n[['store_id','week']]))
x['fixed']=0.
x.loc[n.index,'fixed']=direct+extra.values
assert np.isclose(x.fixed.sum(),fee*len(grid))
x['cm']=x.variable-x.fixed
x['adjusted']=x.cm-cost['gross_margin_on_goods']*x.refund
n=x[x.band=='Night']
print(n.groupby('arm').delivery_fee.describe())
x.to_sql('launch',db,index=False)
answers=[]
for block in Path('answers.sql').read_text().split('-- ')[1:]:
    title,q=block.strip().split('\n',1)
    result=pd.read_sql_query(q,db)
    print(title,result.to_string(index=False))
    answers.append((title,result.to_dict('records'),q))
Path('answers.md').write_text('# Answers | SQLite on the tables built in build.py\n\n| Question | Answer | Query |\n|---|---|---|\n'+'\n'.join('| '+t+' | '+'<br>'.join(', '.join(f'{k} = {v}' for k,v in row.items()) for row in rows)+' | <code>'+q.replace('\n',' ')+'</code> |' for t,rows,q in answers))
cols=['gmv','discount','delivery_fee','revenue','rider','pack','fixed','cm','adjusted']
for keys in [['band'],['city','band'],['city','hour']]:
    g=x.groupby(keys)
    out=g[cols].mean().assign(orders=g.size(),total_cm=g.cm.sum())
    out.round(4).to_csv('_'.join(keys)+'.csv')
    if 'hour' not in keys: print(out.round(2).to_string())
print(n.groupby('week').size(),n.cm.sum(),n.variable.mean(),n.groupby('city').variable.mean())
# One record per randomized customer, including never-buyers.
u=a.join(customers)
def per(df,col='order_id'):
    g=df.groupby('customer_id')
    return (g.size() if col=='order_id' else g[col].sum()).reindex(u.index,fill_value=0)
u['pre']=per(pre)
u['day']=per(x[x.band=='Day'])
u['n']=per(n)
free=u.experiment_group.eq('free_delivery')
print('SRM',stats.binomtest(int(free.sum()),len(u)).pvalue,'city',stats.chi2_contingency(pd.crosstab(u.city,free)).pvalue)
print('day orders',u.groupby(u.n>0)[['day','pre','n']].agg(['mean','size']))
# Ratios use the user-level influence function, including zero-order users.
tests=[]
def test(label,y,b=None):
    if b is None: b=pd.Series(1.,index=u.index)
    def arm(m):
        ratio=y[m].sum()/b[m].sum()
        score=(y[m]-ratio*b[m])/b[m].mean()
        return ratio,score.var()/m.sum()
    c,v=arm(~free)
    f,w=arm(free)
    se=np.sqrt(v+w)
    delta=f-c
    tests.append([label,c,f,delta,delta-1.96*se,delta+1.96*se,2*stats.norm.sf(abs(delta/se))])
test('Pre orders',u.pre)
test('Signup age',(start-pd.to_datetime(u.signup_date)).dt.days)
test('Conversion pp',100*(u.n>0))
test('Frequency',u.n)
test('Per buyer',u.n,(u.n>0).astype(int))
test('AOV',per(n,'gmv'),u.n)
test('CM/order',per(n,'cm'),u.n)
test('CM/user',per(n,'cm'))
test('Variable/user',per(n,'variable'))
test('Day/user',u.day)
test('All variable/user',per(x,'variable'))
for i in range(1,9): test('W'+str(i),per(n[n.week==i]))
test('Late minus early', (per(n[n.week>4])-per(n[n.week<=4]))/4)
from policy import analyze
policy=analyze(u,n,x,stores,fee,test,per)
t=pd.DataFrame(tests,columns=['metric','control','free','delta','low','high','p'])
print(t.round(6).to_string(index=False))
t.to_csv('experiment.csv',index=False)
weekly=n.groupby('week').size().to_numpy()
for k in (1,2,4):
    errors=[weekly[i]-weekly[i-k:i].mean() for i in range(4,8)]
    print(k,np.abs(errors).mean(),weekly[-k:].mean(),errors)
# Precompute every filter combination to keep distinct counts exact without publishing IDs.
from itertools import combinations
keys=['city','band','week','arm','store_id']
cube=[]
for length in range(6):
    for subset in combinations(keys,length):
        if 'store_id' in subset and 'city' not in subset: continue
        g=x.groupby(list(subset) or [np.zeros(len(x))])
        frame=g.agg(orders=('gmv','size'),gmv=('gmv','sum'),aov=('gmv','mean'),margin=('cm','mean'),on_time=('ontime','mean'),revenue=('revenue','mean'),discount=('discount','mean'),fee=('delivery_fee','mean'),rider=('rider','mean'),pack=('pack','mean'),buyers=('customer_id','nunique'),total=('cm','sum'),refund=('refund','sum'),fixed=('fixed','sum'))
        repeats=x.groupby(list(subset)+['customer_id']).size().ge(2)
        frame['repeat']=repeats.groupby(level=list(range(length))).mean() if subset else repeats.mean()
        if subset: frame=frame.reset_index()
        for key in keys:
            if key not in subset: frame[key]='All'
        cube.append(frame)
pd.concat(cube,ignore_index=True).to_json('cube.json',orient='records',double_precision=7)
# Robustness check for the observed signup-age imbalance.
Z=pd.get_dummies(u.city,drop_first=True,dtype=float)
X=np.column_stack([np.ones(len(u)),free,u.pre,(start-pd.to_datetime(u.signup_date)).dt.days,Z])
inv=np.linalg.inv(X.T@X)
beta=inv@X.T@u.n.values
res=u.n.values-X@beta
se=np.sqrt(((X@inv[:,1]*res)**2).sum()*len(u)/(len(u)-X.shape[1]))
print('Adjusted frequency',beta[1],beta[1]-1.96*se,beta[1]+1.96*se)
assert np.isclose(answers[11][1][0]['free'],u.n[free].mean(),atol=1e-6)
assert np.isclose(answers[11][1][0]['control'],u.n[~free].mean(),atol=1e-6)
assert not raw.loc[raw.status=='DELIVERED','delivered_minutes'].isna().any()
print('Raw exact repeats',raw.duplicated().sum(),'raw canonical aliases',raw.groupby('city').size())
print('post refunds',x.refund.gt(0).sum(),'test clean by status',raw.drop_duplicates('order_id').query('is_test==True').status.value_counts())
assert len(x)==173726 and len(d)==316981 and len(refund)==10005
assert np.isclose(n.cm.sum(),n.revenue.sum()-65*len(n)-896*2300)
