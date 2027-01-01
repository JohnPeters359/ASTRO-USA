"""Produce the static baseline report from the same model that runs in the explorer."""
from pathlib import Path
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D=Path('primary-habitat/operating')
x=json.loads((D/'Operating-cases.json').read_text())
data=json.loads(Path('website/operating-data.js').read_text().split('=',1)[1].strip()[:-1])
cases=x['cases']
a,b,c=cases
s={r['name']:r for r in x['sets']}
base='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
for k,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(k,'/usr/share/fonts/truetype/artifacts/'+path))
pdf=Canvas(str(D/'ASTRO-USA_Operating25.pdf'),pagesize=(792,612),invariant=1)
pdf.setTitle('ASTRO-USA  /  Earth analog operating budget  /  Stage 25')
pdf.setAuthor('ASTRO-USA  /  Concept review')
ink='#102e43';teal='#00685e';gray='#40576a';gold='#ffd16a';rule='#dbe4e9';light='#f0f5f8';pale='#e2f3ee';white='#ffffff';brown='#89521d'
def txt(x,y,t,s=11,f='r',co=ink,w=728,right=False,url=None):
    t=str(t)
    s=min(s,s*w/max(.1,pdfmetrics.stringWidth(t,f,s)))
    assert s>=8.45,(t,s)
    pdf.setFont(f,s);pdf.setFillColor(HexColor(co))
    (pdf.drawRightString if right else pdf.drawString)(x,y,t)
    if url:
        width=pdfmetrics.stringWidth(t,f,s)
        xx=x-width if right else x
        pdf.linkURL(url,(xx,y-2,xx+width,y+s),relative=0,thickness=0)
        rect(xx,y-2,width,.47,co)
def rect(x,y,w,h,co):
    pdf.setFillColor(HexColor(co));pdf.rect(x,y,w,h,stroke=0,fill=1)
def para(x,y,w,s,size=11,col=gray,stop=40):
    words=''
    for n in s.split()+[None]:
        add=words+' '+n if words and n else n
        if n and pdfmetrics.stringWidth(add,'r',size)<w:words=add;continue
        assert y>=stop,(s,y)
        txt(x,y,words,size,'r',col,w);y-=size*1.39;words=n
    return y
def page(i,tag,title,sub):
    rect(32,574,15,10,gold);txt(55,574,'ASTRO-USA   /   SEARCH     +     ZR7 M23     /     OPERATING BUDGET',10.3,'m',ink)
    txt(760,574,tag.upper(),10.3,'m',teal,250,True)
    txt(32,532,title,27,'h')
    txt(32,507,sub,11.4,'r',gray)
    rect(32,35,728,.85,rule)
    txt(32,17,'01 JAN 2027    /    CONCEPT ESTIMATE    /    USD',9,'m',gray)
    txt(397,17,'Open the cost model',9.4,'b',teal,190,False,base+'#costs/operating')
    txt(760,17,f'STAGE 25     /     {i:02} OF 06',9,'m',gray,200,True)
def tab(y,headers,rows,widths,h=24,x=32,hi=(),left=(0,),size=10.3):
    assert abs(sum(widths)-728)<.01
    for i,row in enumerate([headers]+rows):
        y-=h;xx=x;sel=i-1 in hi
        rect(x,y,sum(widths),h,ink if i==0 else pale if sel else light if i%2 else white)
        assert len(row)==len(headers)==len(widths)
        for j,(cell,w) in enumerate(zip(row,widths)):
            txt(xx+9 if j in left else xx+w-9,y+(h-size)*.5+1.5,cell,size if i else 9.9,'b' if i==0 or sel else 'r',white if not i else teal if sel else ink,w-18,j not in left)
            xx+=w
    return y
def note(x,y,w,title,content,stop=40):
    txt(x,y,title,13,'h',teal,w)
    return para(x,y-19,w,content,10.6,stop=stop)
def usd(n):return ('−'if n<0 else '')+f'${abs(n):,.0f}'
def mm(n,places=2):return ('−'if n<0 else '')+f'${abs(n)/1e6:.{places}f}M'
def label(r):return str(r['depth'])+' in' if r['depth'] else 'No cover'
def stat(x,y,w,label,amount,sub):
    rect(x,y,w,84,light)
    txt(x+13,y+62,label,10,'m',teal,w-26)
    txt(x+13,y+31,amount,23,'h',ink,w-26)
    txt(x+13,y+12,sub,9.8,'r',gray,w-26)
def done():pdf.showPage()
page(1,'01   /   Annual plan','Operating the proposed Zucrow habitat','Six crew  /  One 90-day mission  /  275 uncrewed days  /  12 inches of cover  /  Reference sunlight  /  Paid staff')
stat(32,402,236,'RECURRING EXPENSES',usd(b['cashPaid']),'Annual operating cash')
stat(278,402,236,'REPLACEMENT PROVISION',usd(b['annual']),'Annual set-aside for 22 groups')
stat(524,402,236,'TOTAL ANNUAL FUNDING',usd(b['paid']),'Operations plus provision')
txt(32,373,'How one mission changes the annual budget',15,'h')
x0=32
for i,(name,amt,color) in enumerate([('Uncrewed operation',b['idlePaid'],ink),('Mission increment',b['added'],teal),('Annual provision',b['annual'],'#ffc957')]):
    w=728*amt/b['paid']
    rect(x0,338,w-1,20,color)
    rect(32+i*246,313,10,10,color)
    txt(48+i*246,313,name,10,'r',gray)
    txt(258+i*246,313,usd(amt),10,'b',ink,91,True)
    x0+=w
para(32,285,728,'The farm and utilities stay on between missions. Adding six crew for 90 days increases operating expenses by '+usd(b['added'])+', or '+usd(b['added']/540)+' per crew-day. With one mission in the year, its full share of annual funding is '+usd(b['paid'])+'.',11.4,stop=242)
tab(235,['Cover','Build once','Annual cash','Set aside','Paid total / yr','Volunteer case / yr'],[[label(r),mm(r['capital']),usd(r['cashPaid']),usd(r['annual']),usd(r['paid']),usd(r['student'])] for r in cases],[99,114,121,107,133,154],h=24,hi=(1,))
gap=c['capital']-b['capital']
note(32,116,352,'Cover choice',f"The 36-inch case saves {usd(b['paid']-c['paid'])} a year but adds {mm(gap)} at construction. Over 30 identical years it needs {mm(gap+30*(c['paid']-b['paid']))} more funding than 12 inches, before interest or inflation.")
note(411,116,349,'Site status','Zucrow is the preferred hypothetical plot. It has not been confirmed or secured. The same single-level layout, detached Mission Control and 66 farm bays apply throughout. Prices are planning allowances.')
done()
page(2,'02   /   Staffing','What stays paid when students help','The same seats, qualified staff, field response, maintenance and equipment are funded in both cases.')
rows=[[g['q']+'   '+g['name'],usd(g['paid']),usd(g['student']),usd(g['paid']-g['student'])] for g in b['groups']]
rows.append(['Total annual funding',usd(b['paid']),usd(b['student']),usd(b['paid']-b['student'])])
tab(485,['Stage 25 budget line','Paid labor','Student help','Net reduction'],rows,[311,136,143,138],h=22,hi=(9,))
txt(32,216,'Two Mission Control seats',15,'h',teal)
txt(411,216,'Where the donated hours go',15,'h',teal)
para(32,193,349,'Two seats × 24 hours × 90 days require 4,320 hours. Three shift changes per day add 135 handover hours. A 20% relief allowance adds 891 hours, bringing the watch to 5,346 hours at $55 per hour, or $294,030.',10.8,stop=128)
para(411,193,349,'Students can contribute 672 hours of inventory and records, 32 hours of dry research setup and 12 hours for briefing materials. The gross value is $25,060 at $35 per hour. Paid supervision takes 71.6 hours at $85 per hour.',10.8,stop=128)
para(32,113,349,'Daily staffing also includes 12 farm hours, six facility hours and eight extra field hours during missions. Allow 16 hours per week for the lead and a $150 daily response retainer. A real shift and emergency roster is still required.',10.8,stop=45)
para(411,113,349,'The paid plan counts 14,856 staff-hours. With students, paid time falls to 14,211.6 hours. Service contracts and participant hours are separate. The base case assumes no crew stipend. A $100 daily stipend adds $54,000.',10.8,stop=45)
done()
page(3,'03   /   Mission planning','What an additional mission costs','Each scenario uses six crew and a 365-day year. The first mission starts December 1. Later starts are evenly spaced.')
keys=['idle','short','month','base','two','three']
names=['Uncrewed','1 × 14 days','1 × 30 days','1 × 90 days','2 × 90 days','3 × 90 days']
def optional(x):return usd(x)if x is not None else '—'
tab(484,['Schedule','Days idle','Added / run','With students¹','Annual funding','Allocated / run'],[[name,365-r['days'],optional(r['added']),optional(r['addedStudent']),usd(r['paid']),optional(r['allocated'])]for name,r in zip(names,[s[k]for k in keys])],[126,80,118,134,139,131],h=23,hi=(3,))
para(32,302,728,'¹ This column gives the added cost per mission with supervised student help. Other money columns use paid labor. Added cost is the change from an uncrewed year divided by the number of runs. Allocated cost divides total annual funding by runs. Each run allows two days for turnover.',10.35,stop=258)
txt(32,240,'Resource ledger for one 90-day stay',15,'h')
r=data['resources']['12/90']
tab(225,['Item','Mission quantity','Cost treatment'],[
 ['Fresh water',f"{r['water_L']:,.1f} L",'Includes 14,071.1 L for crops, replacing those uncrewed days.'],
 ['Nitrogen and carbon dioxide',f"{r['N2_need_kg']:.2f} / {r['CO2_feed_kg']:.2f} kg",'Allow $4/kg for nitrogen and $3/kg for carbon dioxide.'],
 ['Farm reject and residues',f"{r['reject_L']:,.1f} L / {r['residue_kg']:,.1f} kg",'Full-year service includes crop waste even between crews.'],
 ['Crew supplies','540 crew-days','$22 per day for pantry, hygiene and rotation, plus $150 per person.'],
 ['Research materials','2 studies','$5,000 per study plus 16 eligible preparation hours per study.']
 ],[187,155,386],h=22,left=(0,2),size=10)
para(32,72,728,f"All 1,360 trays stay in production. Crop intervals give {data['turns']:,.1f} turns per year at $4 each for seeds, nutrients and media. No harvest sales or nutrient recovery credits are assumed. Opening stores are included once in the capital estimate.",10.25,stop=47)
done()
page(4,'04   /   Utilities','When the site would need backup power','12-inch cover  /  10,042 panels at 440 W  /  28 MWh working battery nameplate  /  16.128 MWh accessible  /  1.5 MW converter')
e=b['energy']
dark=dict(zip(data['columns'],data['power']['12/90/1/0/1']))
desc=[('load','Electricity required'),('pv','Available solar generation'),('loss','Storage losses'),('spill','Unused solar'),('imported','Annual shortfall'),('december','December share of shortfall')]
rows=[[label,f"{e[k]/1000:,.2f}",f"{dark[k]/1000:,.2f}"]for k,label in desc]
tab(485,['Annual energy in MWh','Reference year','Dim December'],rows,[332,190,206],h=24,hi=(4,))
stat(32,212,236,'DIM CASE   /   SHORTFALL',f"{dark['gapHours']:.0f} hours",'Across the full year')
stat(278,212,236,'MAXIMUM IMPORT',f"{dark['peak']:.1f} kW",'Peak hourly average')
stat(524,212,236,'ENERGY CHARGE',usd(s['dim']['paid']-b['paid']),'Plus $30,000 yearly standby')
note(32,185,349,'How the model balances power','The solar and load traces run for 8,760 hours. The battery ends the year at its initial charge with 85% round-trip efficiency. The dim case reduces December output by 29%. Grid imports close deficits. Surplus solar earns no credit. Protected banks stay outside daily dispatch.',stop=91)
note(411,185,349,'Loads between crews','With no crew, the model removes the galley, laundry, rover charging and lock loads. It retains the original thermal profile, farm, core equipment, powered cameras and weekly brush cycles. The two staffed seats add 1.45 kW at night during missions.',stop=91)
para(32,78,728,'This is a planning simulation. It assumes a functioning grid connection and simplified standby fees. Request a campus tariff, winter access plan, metered load study and interconnection review before relying on backup supply. Fixed service remains in both cases.',10.15,stop=45)
done()
page(5,'05   /   Equipment','Plan for uneven replacement years','Annual provision equals the estimated replacement price divided by expected life. Each group starts at year zero.')
txt(32,475,'Replacement spending, years 1–30',13,'h',teal)
txt(760,475,'Peak   /   '+mm(b['peak']['cost'])+' in year '+str(b['peak']['year']),11,'b',ink,310,True)
rect(32,381,728,1,rule)
for i,r in enumerate(b['years']):
    xx=33+i*24.27
    rect(xx,382,20,r['cost']/b['peak']['cost']*78,gold if r['year']in (15,30)else teal)
    if r['year'] in (1,5,10,15,20,25,30):txt(xx+2,367,r['year'],9.2,'m',gray)
sets=[['Storage banks and converters',[0,1]],['PV modules and inverters',[2,3]],['Brush drives and guide rails',[4,5]],['Lights, trays and pumps',[6,7,8]],['Air, cooling and water',[9,10,11]],['Cameras and instrumentation',[12,13,14]],['Ground IT, cable and UPS',[15,16,17]],['Rover, yard and suits',[18,19,20,21]]]
rows=[]
for title,indices in sets:
    assets=[b['assets'][i]for i in indices]
    rows.append([title,' / '.join(str(it['life']) for it in assets),usd(sum(it['cost']for it in assets)),usd(sum(it['annual']for it in assets))])
assert sorted(i for _,ls in sets for i in ls)==list(range(22))
tab(348,['Replacement groups','Lives in years','One cycle each','Provision / yr'],rows,[262,153,160,153],h=21.5,hi=(0,))
note(32,133,347,'Battery service and replacement','Service costs 4% of the $11.17M storage and conversion basis per year, including interim augmentation. The provision separately funds retirement at 15 years. Test those assumptions against a service contract.')
note(411,133,349,'How to use the reserve','Pay renewals from the accumulated provision. Adding them again would overstate funding. Fractions of direct or purchase costs cover selected equipment. The ZIP lists all 22 groups, source IDs and years due. Shell rebuilding is excluded.')
done()
page(6,'06   /   Evidence','Which assumptions to verify first','Each row changes one assumption for the 12-inch plan. These differences help prioritize quotes and staffing decisions.')
rows=[]
for title,k in [('Reference plan','base'),('Staff both seats all year','continuous'),('Buy all energy, keep equipment','fullBill'),('Battery life of 10 years','shortLife'),('Storage service at 2%','lowService'),('Pay each crew member $100/day','payCrew'),('Dim December','dim')]:
    r=s[k];delta=r['paid']-b['paid']
    rows.append([title,usd(r['cashPaid']),usd(r['annual']),usd(r['paid']),('+'if delta>0 else '')+usd(delta)])
tab(485,['Change','Annual cash','Provision','Total funding','Change / yr'],rows,[240,123,113,130,122],h=22,hi=(0,))
para(32,288,728,'Confirm the two-seat schedule, permissions for uncrewed operation and the emergency roster. Then obtain storage service, augmentation, replacement and electrical service quotes. The 4% service estimate is especially uncertain for the 18.7-hour working bank at nameplate power.',10.7,stop=247)
txt(32,219,'Source notes and limits',14,'h',teal)
for i,((title,url,noteText),desc) in enumerate(zip(x['sources'],[
 'Four-hour benchmark for 4% service, 15-year life and 85% efficiency. See PDF pp. 18–19.',
 'Indiana commercial average, 2025, at $0.137/kWh. Campus demand charges remain open.',
 'DOE gives a typical PV life of 25–30 years. Replacement shares are project assumptions.',
 'Lafayette area wage context only. All loaded staff rates are allowances.',
 'Indiana residential comparison only. Obtain actual utility and waste service agreements.'
])):
    y=193-22*i
    txt(32,y,title,10.3,'b',teal,162,url=url)
    txt(212,y,desc,10.15,'r',gray,548)
para(32,77,728,'Project inputs include Stages 12, 16–18 and 21–24. The review ZIP includes the cost ledger, hourly model summaries and formulas. Q49–Q57 remain open. No funding, access, construction approval, site rights or crew safety qualification is assumed.',10.1,stop=44)
done()
pdf.save()
