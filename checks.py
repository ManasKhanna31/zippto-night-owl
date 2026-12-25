from explore import get,ask,index,rows,cities
from math import isclose
assert len(index)==len(rows)
for key,r in index.items():
    assert isclose(r['margin'],r['revenue']-r['pack']-r['rider']-r['fixed']/r['orders'],abs_tol=1e-6)
    assert isclose(r['margin']*r['orders'],r['total'],abs_tol=.02)
    assert 0<=r['repeat']<=1 and 0<=r['on_time']<=1
    for axis,values in enumerate([cities,['Night','Day'],range(1,9),['control','free_delivery']]):
        if key[axis]!='All': continue
        children=[get(*key[:axis],v,*key[axis+1:]) for v in values]
        for metric in ['orders','gmv','refund','total','fixed']:
            assert isclose(sum(c[metric] for c in children if c),r[metric],abs_tol=.01),(key,metric)
assert len(ask('Compare night margin by city'))==4
assert len(ask('Night vs day'))==2
assert len(ask('Mumbai night free vs control by week'))==16
assert isinstance(ask('Week 12 GMV'),str)
print(len(rows),'aggregate rows verified')
