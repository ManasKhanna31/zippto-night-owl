from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
import csv
from pathlib import Path
import os
for f,n in [('R','arial'),('B','arialbd')]:
 font=Path(os.getenv('NIGHT_FONT_DIR','C:/Windows/Fonts'))/(n+'.ttf')
 fm.registerFont(TTFont(f,str(font)))
ink='#102C40';green='#08796D';muted='#466173';red='#B3412D'
def rect(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,842-y-h,w,h,fill=1,stroke=0)
def text(x,y,t,size=11,font='R',col=ink,right=False):
 c.setFillColor(HexColor(col));c.setFont(font,size)
 (c.drawRightString if right else c.drawString)(x,842-y,str(t))
def page(i,label,title,sub):
 global y
 rect(0,0,595,7,green)
 text(40,44,'ZIPPTO    /    NIGHT OWL                                     '+label,10,'B',green)
 text(40,91,title,24,'B')
 text(40,118,sub,10,'R',muted)
 rect(40,139,515,1,'#D5E4E5')
 text(40,812,'FINANCE   /   28 SEP – 22 NOV 2026     •     IST     •     INR',9,'B',muted)
 text(555,812,f'{i:02}',10,'B',green,True)
 y=165
def head(t):
 global y
 text(40,y,t,14,'B',green);y+=22
def p(t):
 global y
 for line in simpleSplit(t,'R',11,510):
  text(40,y,line);y+=16
 y+=15
def table(lines,widths,h=25):
 global y
 for i,row in enumerate(lines):
  rect(40,y-15,515,h,ink if i==0 else ('#EAF3F3' if i%2 else '#F6F9FA'))
  x=40
  for j,(v,w) in enumerate(zip(row,widths)):
   if fm.stringWidth(str(v),'B',9.5)>w-8:print('wide',v,w)
   text(x+(w-7 if j else 7),y,str(v),9.5,'B' if i==0 or j==0 else 'R','#ffffff' if i==0 else (red if str(v).startswith('-') else ink),j>0)
   x+=w
  y+=h
 y+=19
def end():
 print('bottom',y);c.showPage()
def memo():
 page(1,'CFO MEMO','End the blanket fee waiver','Decision requested   /   Restore ₹25 in Bengaluru. Test Mumbai. Freeze expansion.')
 rect(40,153,515,84,ink)
 for i,(v,l) in enumerate([('−₹6.32 lakh','Night contribution'),('−₹21.52','Per night order'),('+₹97.17','Per day order')]):
  text(56+170*i,190,v,20,'B','#ffffff');text(56+170*i,214,l,10,'R','#A9EADB')
 global y
 y=273
 head('1    The ₹25 fee can put Bengaluru in the black')
 p('At the control group’s order rate and basket mix, charging everyone projects an eight-week profit of ₹75,430 in Bengaluru (95% interval ₹42,433 to ₹108,427). Mumbai projects a ₹6,086 loss, with plausible outcomes on either side of zero. Test a ₹28 saving per Mumbai shift to cover that estimated gap.')
 head('2    The other two cities need a different operating model')
 p('Hyderabad and Gurugram account for 84% of the observed night loss. Even under paid delivery, closing a shift helps only if savings exceed about ₹1,359 in Hyderabad or ₹1,289 in Gurugram, assuming no displaced demand. Confirm staffing commitments before cutting hours.')
 head('3    The extra orders recover only 23% of the fees given up')
 p('Free users placed 14.86% more night orders. Per assigned user, the extra contribution before fees was ₹3.78 against ₹16.25 of lost fees. The net loss was ₹12.48 over eight weeks (95% interval ₹10.80–₹14.16). The weekly order gap fell to nearly zero by week eight.')
 head('What could change the decision?')
 p('More free users ordered in both halves of the trial (+1.44 percentage points). Future retention could offset losses, but we have no post-waiver data. The fee test also leaves the impact of opening at night unresolved. Full rollout could change congestion and service quality.')
 head('Next review   /   Four weeks')
 p('Finance should verify avoidable cost by store. Operations should randomize comparable, separated catchments to paid service or closure where feasible. Measure total day and night contribution, refunds and on-time rates. Use four weeks as a checkpoint and size the test before drawing conclusions.')
 end()
c=Canvas('memo.pdf',pagesize=(595,842));memo();c.save()
c=Canvas('report.pdf',pagesize=(595,842));memo()
page(2,'DATA QUALITY','From raw events to deliveries','16 weeks   /   3 August through 22 November   /   v1.1 source files')
table([['Step','Before','Removed','After'],['Normalize times and cities','340,249','0','340,249'],['One row per event ID','340,249','3,702','336,547'],['Remove test events','336,547','900','335,647'],['Set aside refunds','335,647','10,005','325,642'],['Exclude cancellations','325,642','8,661','316,981'],['Restrict to launch period','316,981','143,255','173,726']],[235,95,90,95])
head('Time and location')
p('102,224 legacy rows ended in Z. Adding 330 minutes converted them to IST. The 238,025 app rows already used IST. This changed the night flag on 17,710 raw events. Night includes midnight and excludes 04:00. Use placement time for every metric.')
p('Store IDs resolved 13 city strings to four canonical cities, changing 102,359 raw labels. Examples include BLR and Bangalore, Bombay, Gurgaon and Hyd. No delivery lacked a city, assignment or delivery duration.')
head('Event identity and refunds')
p('Only 1,133 copies matched field for field in the parsed table. After time and city normalization, repeated event IDs agreed on all business fields. The 3,702 extras included 3,477 delivered, 102 cancelled and 123 refund records. Of 917 raw test rows, 900 remained after deduplication.')
p('Strip the terminal -R only on refund events, sum the negative GMV by parent and join its magnitude to the delivery. All 10,005 matched, including 5,677 since launch. Use the parent date even when a refund posts after the observation window.')
head('Checks on the denominator')
p('The 173,726 launch deliveries comprise 29,343 night and 144,383 day orders. Missing promo codes require no imputation because discount is numeric. The 18,921 missing raw durations all belong to cancellations or refunds.')
end()
page(3,'UNIT ECONOMICS','Store costs erase the night surplus','Per delivery in rupees   /   Each input is averaged over the orders in that row.')
rows=[['City','Band','GMV','Disc.','Fee','Rev.','Rider','Pack','Store','CM']]
for file in ['band.csv','city_band.csv']:
 for r in csv.DictReader(open(file)):
  rows.append([r.get('city','All'),r['band']]+[f'{float(r[k]):.2f}' for k in ['gmv','discount','delivery_fee','revenue','rider','pack','fixed','cm']])
table(rows,[73,42,54,43,40,52,48,43,58,62],23)
head('How each order earns contribution')
p('The cost sheet gives revenue as 22% × (GMV − discount) + collected delivery fee. Subtract the rider rate for the local placement hour and ₹7 packaging. For night deliveries also subtract ₹2,300 divided by deliveries in that store on that date. Round only the final result.')
p('The full calendar has 16 enabled stores × 56 nights = 896 shifts costing ₹2,060,800. Every shift had orders. The code pools any empty shift within the same store-week and checks total allocation. Group filters preserve each original allocation.')
head('Refund sensitivity')
p('The supplied formula uses GMV. Refunds reduce net GMV separately. Reducing the goods base by refunded GMV as well would lower night contribution to −₹24.36 and day contribution to ₹94.88. The decision holds under either convention.')
head('Volume versus cost')
p('Bengaluru averaged 45.0 night orders per shift versus 22.6 in Hyderabad. Similar revenue per order therefore supports very different store costs. The city_hour.csv file breaks out each observed local hour and city, including the ₹42 shoulder-hour rider rate.')
end()
tests=list(csv.DictReader(open('experiment.csv')))
def stats_table(sub,d):
 lines=[['Metric','Control','Free','Difference','95% interval','p']]
 for r in sub:
  f=lambda k:format(float(r[k]),f'.{d}f')
  lines.append([r['metric'],f('control'),f('free'),f('delta'),f('low')+' to '+f('high'),'<0.001' if float(r['p'])<.001 else f"{float(r['p']):.3f}"])
 table(lines,[112,67,65,74,136,61],23)
page(4,'EXPERIMENT','More orders, lower contribution','Free minus control   /   21,098 free and 20,902 control   /   All 42,000 customers assigned on 28 September')
stats_table(tests[:11],3)
head('Randomization and exposure')
p('The 50:50 split is plausible (exact binomial p = 0.341), as is city balance (chi-square p = 0.492). Prior orders are similar. Free users had accounts 2.95 days newer on average. Adjusting for tenure, city and pre-orders by OLS with HC1 errors gives +0.0968 orders per user [0.0672, 0.1265]. Every control night order paid ₹25 and every free order paid zero.')
head('What the test measures')
p('Conversion is the percent with a night delivery. Frequency counts night orders per assigned user, zeros included. Its lift is 14.86%. Conversion and AOV intervals include zero. Orders per buyer condition on conversion, so the apparent increase can reflect a different buyer mix.')
p('Two-sided normal tests use independent customer totals. For ratios, use the customer score (numerator − ratio × denominator) / mean denominator. Intervals are pointwise, with no multiplicity correction. Frequency is the primary outcome.')
head('Which margin matters?')
p('Allocated CM depends on other customers sharing each shift. Its intervals treat allocations as fixed. Variable contribution per assigned user better isolates fee economics under unchanged staffing. Even including day orders the estimated variable impact is −₹7.47 per user, a secondary result.')
end()
page(5,'RETENTION & OUTLOOK','The initial lift faded','Night deliveries per assigned customer   /   Same users tracked each week')
stats_table(tests[11:20],4)
head('Novelty or persistence?')
p('For each customer, subtract mean weekly orders in weeks 1–4 from weeks 5–8. The between-arm difference in that change is −0.0119 orders per user per week. This paired contrast preserves within-person dependence. The result fits novelty, though changing conditions could also affect the groups differently.')
head('Do night buyers also order more during the day?')
p('The 8,968 night buyers averaged 3.439 daytime orders versus 3.437 for the other 33,032 assigned users. This descriptive gap is tiny. Random assignment to free delivery changed day orders by +0.033 per user [−0.026, 0.091]. Neither comparison establishes durable habit formation.')
head('Four-week demand forecast   /   Current service and fees')
table([['Week starting','23 Nov','30 Nov','7 Dec','14 Dec','Total'],['Night orders','3,538','3,538','3,538','3,538','14,152']],[130,75,75,75,75,85])
p('Rolling one-week predictions for weeks 5–8 gave mean absolute errors of 55, 77.5 and 89.1 orders using trailing windows of one, two and four weeks. Carry the final week forward. Four validation errors give little evidence about longer horizons. A ±10% planning scenario gives 12,737–15,567 orders, without a probability claim. Refit after fee or store changes.')
end()
page(6,'PRICING DECISION','What if everyone paid ₹25?','Launch population   /   Eight-week scenarios   /   Same stores and shifts   /   INR')
pol=list(csv.DictReader(open('policy.csv')))
lines=[['City','Observed','All paid','Paid 95% interval','All free']]
for r in pol:
 fmt=lambda k:format(float(r[k]),',.0f')
 lines.append([r['city'],fmt('observed'),fmt('paid_cm'),fmt('paid_cm_low')+' to '+fmt('paid_cm_high'),fmt('free_cm')])
table(lines,[87,85,86,163,94])
head('Night contribution if everyone pays   /   95% intervals')
def xpos(value):
 return 398+value/1000
for r in pol[:4]:
 text(40,y,r['city'],10,'B')
 lo,hi,mid=[xpos(float(r[k])) for k in ['paid_cm_low','paid_cm_high','paid_cm']]
 rect(140,y-4,382,1,'#dce4ea')
 rect(398,y-15,1,29,ink)
 shade=green if lo>398 else (red if hi<398 else '#b07717')
 rect(lo,y-5,hi-lo,3,shade)
 rect(mid-4,y-8,8,9,shade)
 y+=29
for value in [-250000,-125000,0,125000]:
 text(xpos(value)-8,y,('0' if not value else str(value//1000)+'k'),9,'B',muted)
y+=31
head('A ₹2.63 lakh improvement still leaves a ₹3.68 lakh loss')
p('Use control customers to estimate paid demand, including people with zero orders. Multiply each city’s mean variable contribution per assigned control by its full assigned population. Subtract ₹515,200 per city once. Repeat with free users. Paid demand projects to 27,309 deliveries, below the observed 29,343.')
p('The all-paid advantage over all-free is ₹5.24 lakh [₹4.54 to ₹5.95 lakh]. The smaller improvement versus the observed mixed policy reflects the roughly half already paying. These are scenarios under unchanged capacity and no spillovers. They exclude daytime effects.')
head('What drives uncertainty?')
p('Within each city, the standard error is population × sample standard deviation of user contribution / square root of assigned arm size. Add independent variances across cities and arms for differences. These pointwise intervals cover sampling noise, excluding operational changes and future demand shocks.')
end()
page(7,'GROWTH CHALLENGE','There is a real repeat signal','Secondary outcomes   /   All assigned customers   /   Free minus control')
stats_table(tests[20:],3)
head('The strongest case for Growth')
p('14.68% of free users ordered at night in both four-week periods, versus 13.24% of controls. The gap is 1.44 percentage points. Yet the share ordering in the second half alone rose by just 0.26 points and its interval includes zero. Counting activity in both halves also rewards an early burst.')
p('Among 7,496 customers who ordered at night in the first half, 78.24% did so again in the second. Their subsequent daytime orders averaged 1.735 versus 1.709 for everyone else. They also ordered more before launch. The randomized difference in daytime growth is only 0.039 orders [−0.011, 0.089].')
head('How much future value would justify the offer?')
p('At ₹97.17 contribution per daytime delivery, offsetting ₹12.48 of lost night contribution takes 0.128 additional daytime orders per assigned user, or 128 per 1,000. This benchmark assumes comparable future margins and credits no current daytime change. Use it as a planning threshold.')
head('Independent uncertainty check')
p('Resample users with replacement within each arm 2,000 times, retaining all their orders. The 95% percentile interval for relative lift is +10.16% to +19.72%, close to the log-ratio approximation of +10.09% to +19.83%. The bootstrap interval for variable contribution per user is −₹14.07 to −₹10.78.')
head('Follow-up design')
p('After removing the waiver, retain original assignment labels. Compare subsequent eight-week all-hours contribution for every assigned user. Keep zero buyers. Predefine success as incremental recovery of the initial deficit and publish the interval even if the test is inconclusive.')
end()
page(8,'REVIEW NOTES','Twelve answers at a glance','Full executable SQL appears beside each result in answers.md. See build.py for input tables.')
table([['Question','Result'],['01   Clean deliveries','316,981'],['02   Net GMV, ranked','1   Bengaluru   32,123,771.74'],['','2   Mumbai   29,164,027.49'],['','3   Gurugram   17,017,372.66'],['','4   Hyderabad   16,815,852.52'],['03   Night share','16.8904%'],['04   AOV','Night 475.08   /   Day 575.30'],['05   On time','Night 80.312%   /   Day 66.584%'],['06   CM per order','Night −21.522   /   Day 97.174'],['07   Lowest night CM','Hyderabad   −52.143'],['08   Night repeat','85.716%'],['09   Refunded GMV share','Night 2.719%   /   Day 1.810%'],['10   Duplicate events','3,702'],['11   UTC rows','102,224'],['12   Orders per assigned user','Free 0.746706   /   Control 0.650129   /   +14.855%']],[205,310],23)
head('AI judgment   /   What needed checking')
p('AI drafted the SQL, cleaning pipeline, dashboard and statistical tests. The first exact-row duplicate check caught only 1,133 repeats. Using that count would have left 2,569 extra events. Comparing normalized fields within each ID exposed the missing copies and justified retaining one record per event.')
p('AI initially suggested pausing loss-making shifts without specifying how much payroll could be saved. That advice was incomplete. A paid Hyderabad shift still generates ₹1,359 before staffing. Closing it while saving only ₹1,000 would make the loss about ₹359 worse.')
head('Verification')
p('Reconcile SQL frequency against customer counts, rebuild a store-night and demonstrate how the closure slider changes the decision. The automated checks verify 2,349 aggregate rows.')
end();c.save()

