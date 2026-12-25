"""Policy scenarios for the launch population, holding the shift roster constant."""
import numpy as np
import pandas as pd

def analyze(u,n,x,stores,fee,test,per):
    assert n.city.eq(n.customer_id.map(u.city)).all()
    assert n.delivery_fee.eq(n.arm.map({'control':25,'free_delivery':0})).all()
    users=u.copy()
    users['variable']=per(n,'variable')
    users['refund']=per(n,'refund')
    users['early']=per(n[n.week<=4])
    users['late']=per(n[n.week>4])
    test('Both halves pp',100*((users.early>0)&(users.late>0)))
    test('Late active pp',100*(users.late>0))
    test('Day change',users.day-users.pre)
    # Estimate within each city. Weight by the full assigned population of that city.
    results=[]
    for city,group in users.groupby('city'):
        size=len(group)
        shifts=int(stores.loc[stores.city==city,'night_enabled'].sum())*56
        row=dict(city=city,users=size,shifts=shifts,cost=shifts*fee,
                 observed=group.variable.sum()-shifts*fee)
        for arm,label in [('control','paid'),('free_delivery','free')]:
            a=group[group.experiment_group==arm]
            row[label+'_orders']=size*a.n.mean()
            row[label+'_cm']=size*a.variable.mean()-shifts*fee
            row[label+'_var']=size**2*a.variable.var()/len(a)
            row[label+'_users']=len(a)
        results.append(row)
    cities=pd.DataFrame(results).set_index('city')
    cities.loc['All']=cities.sum()
    cities['gain']=cities.paid_cm-cities.free_cm
    for key,var in [('paid_cm',cities.paid_var),('free_cm',cities.free_var),
                    ('gain',cities.paid_var+cities.free_var)]:
        cities[key+'_low']=cities[key]-1.96*np.sqrt(var)
        cities[key+'_high']=cities[key]+1.96*np.sqrt(var)
    cities['break_even_shift_cost']=(cities.paid_cm+cities.cost)/cities.shifts
    cities['avoidable_pct']=100*cities.break_even_shift_cost/fee
    cities['paid_volume_change_pct']=100*(cities.cost/(cities.paid_cm+cities.cost)-1)
    assert np.isclose(cities.loc['All','observed'],n.cm.sum())
    cities.round(5).to_csv('policy.csv')
    print(cities[['observed','paid_cm','paid_cm_low','paid_cm_high','free_cm','gain','avoidable_pct']].round(1).to_string())
    # Delta method on log ratio of independent means.
    means=users.groupby('experiment_group').n.agg(['mean','var','size'])
    ratio=means.loc['free_delivery','mean']/means.loc['control','mean']
    se=np.sqrt((means['var']/means['size']/means['mean']**2).sum())
    interval=100*(ratio*np.exp(np.array([-1,1])*1.96*se)-1)
    print('lift interval',interval)
    # Decompose fee opportunity cost and the extra contribution generated before fees.
    test('Ex fee/user',per(n,'variable')-per(n,'delivery_fee'))
    test('Fees/user',per(n,'delivery_fee'))
    # Resample assigned people, never individual orders.
    rng=np.random.default_rng(2026)
    draws=[]
    for arm in ['control','free_delivery']:
        values=users.loc[users.experiment_group==arm,['n','variable']].to_numpy()
        draws.append(np.array([values[rng.integers(len(values),size=len(values))].mean(axis=0) for _ in range(2000)]))
    ctrl,free=draws
    q=np.quantile(np.column_stack([100*(free[:,0]/ctrl[:,0]-1),free-ctrl]),[.025,.975],axis=0)
    print('bootstrap',q)
    pd.DataFrame(q,columns=['lift_pct','frequency','variable_per_user'],index=['low','high']).to_csv('bootstrap.csv')
    # Check repeat behavior against a pre-defined cohort from the first four weeks.
    cohort=users.early>0
    for active in [True,False]:
        part=users[cohort==active]
        print('first half night',active,len(part),'second half day',per(x[(x.band=='Day')&(x.week>4)])[part.index].mean(),'pre',part.pre.mean(),'late night',part.late.gt(0).mean())
    return cities
