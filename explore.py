"""Small, deterministic query engine for the published aggregate table."""
import re
import json
from pathlib import Path

rows=json.loads(Path('cube.json').read_text())
index={(v['city'],v['band'],v['week'],v['arm'],v['store_id']):v for v in rows}
cities=sorted({v['city'] for v in rows if v['city']!='All'})
def get(city,band,week,arm,store='All'):
    return index.get((city,band,week,arm,store))

def money(x):
    return ('−' if x<0 else '')+f'₹{abs(x):,.2f}'

def show(r):
    return {'Orders':f"{r['orders']:,}",'GMV':f"₹{r['gmv']:,.0f}",'AOV':money(r['aov']),
            'CM / order':money(r['margin']),'Repeat':f"{r['repeat']:.2%}",'On time':f"{r['on_time']:.2%}",
            'Total CM':money(r['total']),'Net GMV':money(r['gmv']-r['refund']),
            'Refund rate':f"{r['refund']/r['gmv']:.2%}",'Buyers':f"{r['buyers']:,}"}

def ask(question):
    q=question.lower().replace('-',' ')
    if re.search(r'\b(why|predict|forecast|lift|caused|conversion|median|costs?|since|excluding|except|before|after)\b',q):
        return 'Use the experiment or report for causal, forecast and cost questions.'
    if not re.search(r'order|gmv|margin|profit|\bcm\b|repeat|on time|aov|refund|buyer|customer|delivery|bengaluru|gurugram|hyderabad|mumbai|night|day|week|free|control',q):
        return 'Try “Compare night margins by city” or “Week 3 Mumbai free vs control”.'
    selected=[city for city in cities if city.lower() in q]
    bands=[b for b in ['Night','Day'] if b.lower() in q]
    groups=[g for g in ['control','free_delivery'] if g.split('_')[0] in q]
    weeks=[int(w) for w in re.findall(r'\b(?:week|w)\s*(\d+)',q)]
    if any(w<1 or w>8 for w in weeks) or re.search(r'\d\s*(?:to|and| )\s*\d',q):
        return 'Use one launch week from 1 to 8 or ask for weekly results.'
    choices=[selected or (cities if re.search('cities|by city|which city|rank',q) else ['All']),
             bands or ['All'],weeks or (list(range(1,9)) if re.search('weekly|by week|each week|trend',q) else ['All']),
             groups or (['free_delivery','control'] if 'group' in q else ['All'])]
    result=[]
    for (city,band,week,arm,store),r in index.items():
        if store!='All' or not all(v in allowed for v,allowed in zip((city,band,week,arm),choices)):
            continue
        result.append({'City':city,'Band':band,'Week':str(week),'Arm':arm,**show(r)})
    return result or 'No matching slice.'
