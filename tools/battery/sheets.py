from engine import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Battery18.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Batteries and independent power')
c.setAuthor('ASTRO-USA   /   Purdue SEARCH team review')
def text(x,y,t,s=11,f='r',col=ink,w=728,align='l'):
    t=str(t);s=min(s,s*w/max(.01,fm.stringWidth(t,f,s)))
    assert s>=8.5,(t,s)
    c.setFillColor(color(col));c.setFont(f,s)
    {'l':c.drawString,'r':c.drawRightString}[align](x,y,t)
def para(x,y,w,t,s=10.7,col=gray):
    k=''
    for a in t.split()+[None]:
        nxt=k+' '+a if k and a else a
        if a and fm.stringWidth(nxt,'r',s)<=w:k=nxt;continue
        text(x,y,k,s,'r',col,w);y-=s*1.37;k=a
    return y
def rect(x,y,w,h,fill):
    c.setFillColor(color(fill));c.rect(x,y,w,h,stroke=0,fill=1)
def table(y,heads,widths,rr,h=23,x=32):
    assert sum(widths)<=728
    for i,row in enumerate([heads]+rr):
        rect(x,y-h,sum(widths),h,ink if not i else ice if i%2 else '#fafcfd')
        a=x
        for j,(t,w)in enumerate(zip(row,widths)):
            text(a+w-7 if j else a+7,y-h*.66,t,10.3 if i else 9.4,('m'if i else 'b')if j else 'b',white if not i else teal if not j else ink,w-14,'r' if j else 'l')
            a+=w
        y-=h
    return y
def note(x,y,w,title,body):
    text(x,y,title,15,'h',teal,w)
    return para(x,y-19,w,body)
def end():c.showPage()
def start(i,title,sub):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    text(32,577,'ASTRO-USA    /    PURDUE SEARCH     +     ZUCROW     /     ZR7 P09   ·   ZC01 P05',10,'m',teal)
    text(760,577,'18   /   %02d'%i,11,'m',teal,88,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,42,728,1,line)
    text(32,23,'CONCEPT REVIEW    /    30 DEC 2026     •     Zucrow unconfirmed   /   No approval for use',9,'m',gray)
    text(760,23,f'{i}  /  6',9,'m',teal,90,'r')
def pill(x,y,t,v,n,fill=ice,w=174):
    rect(x,y,w,76,fill);text(x+11,y+56,t,9,'m',gray,w-21);text(x+11,y+29,v,19,'h',ink,w-21);text(x+11,y+11,n,9.3,'r',gray,w-21)
def call(y,title,message,fill=mint):
    rect(32,y,728,64,fill)
    text(44,y+43,title,12,'b',teal if fill==mint else gold)
    assert para(44,y+26,700,message,10.1,ink)>y-6
def duo(y,title,left,title2,right,cutoff):
    assert min(note(32,y,349,title,left),note(411,y,349,title2,right))>cutoff
def dots(x,y,r,col):
    c.setFillColor(color(col));c.circle(x,y,r,fill=1,stroke=0)
def line2(x,y,X,Y,col,width=.75):
    c.setStrokeColor(color(col));c.setLineWidth(width);c.line(x,y,X,Y)
def data(f):return rows(D/(f+'.csv'))
def lookup(f,k='Base',d=12,w='Earth',**other):
    return next(r for r in data(f) if r['World']==w and r['Cover']==str(d)and r.get('Case',k)==k and all(r[j]==str(v)for j,v in other.items()))
def m(z):return f'{float(z)/1000:,.2f}'if z!=''else '—'
def fmt(z):return f'{int(z):,}'
def num(z):return f'{float(z):.1f}'
start(1,'Batteries and independent power','Purdue reference   /   Six crew   /   66 farm bays   /   12 inches of cover above the hub   /   10,042 panels at 440 W')
for i,x in enumerate([('WORKING BANK','28 MWh','1.5 MW bidirectional',ice),('ACCESSIBLE','16.128 MWh','14.87 MWh at AC loads',mint),('RESERVED BANKS','15.25 MWh','Two core banks and one N',ice),('TOTAL INSTALLED','43.25 MWh','Four separate banks',sand)]):pill(32+i*184.6,413,*x)
duo(381,'Will the base December work?','Yes, in the synthetic year with 13.55 MWh already stored on December 1. The working bank ends December at 5.26 MWh. It reaches a minimum of 2.63 MWh early in January and recovers without using emergency power.','What happens in a dim December?','A 29% drop in December generation requires 55.17 MWh from another source that month. The recurring year needs 57.59 MWh. Keep an independent supply in the design and verify the duration it can support.',278)
text(32,264,'Power paths to evaluate at Purdue',15,'h',teal)
table(250,['Function','Banks','Each · MWh','Each · kW','Duty'],[176,70,92,86,304],[
 ['Daily operation','1','28.00','1,500','Shift surplus PV across low-light hours'],
 ['Protected core A / B','2','5.75','75','Either train supports isolated service'],
 ['Normal circuit N','1','3.75','350','Humidity removal during wet shutdown'],
 ['Alternate source','1','External','500','Supply unmet AC demand directly']],23)
para(32,115,728,'The 500 kW trial assumes continuous availability. No utility service, fuel inventory, installation or island transfer is established. The battery calculation cannot establish whether the crew can safely remain in the habitat.',10)
call(49,'Proposed location','Zucrow is a hypothetical preferred plot. SEARCH would like to secure it and build here. The site has not been confirmed or secured. Equipment placement and approvals remain open.',sand)
end()
start(2,'What carries December through winter','Purdue   /   12-inch cover   /   85% round-trip efficiency   /   Hourly simulation with no monthly reset')
text(32,478,'Accessible energy at the end of each day',14,'h',teal)
for i,(n,cl)in enumerate([('Reference',teal),('Dim',red),('Snow',gold)]):
    x=504+i*90;line2(x,481,x+15,481,cl,2);text(x+20,478,n,10,'b',cl)
with zipfile.ZipFile(D/'Earth-12in-B18.zip') as z:
    a=np.loadtxt(z.open(z.namelist()[0]),delimiter=',',skiprows=1)
from engine import supply,recurring
snow=recurring(*supply('Earth',12,'Snow'),16128,1500)[1][0]
for h in range(0,17,4):
    y=312+8.5*h;line2(70,y,752,y,line);text(64,y-3,h,9,'m',gray,25,'r')
for j in [0,5,10,15,20,25,30]:
    text(70+682*j/30,293,str(j+1),9,'m',gray,20,'r')
text(32,459,'MWh',9,'m',gray);text(60,293,'Dec',9,'m',gray,26,'r')
for b,cl in [(snow,gold),(a[:,10],red),(a[:,5],teal)]:
    last=None
    for j,v in enumerate(b[-744+23::24]):
        x=70+682*j/30;y=312+8.5*v/1000
        if last:line2(*last,x,y,cl,1.8)
        dots(x,y,1.9,cl);last=(x,y)
rr=[]
for k,n in [('Base','Reference'),('Adverse','Dim December'),('Snow','72 h snow'),('One field','One field offline'),('No upper PV','Upper array offline'),('Stress + adverse','Severe + dim')]:
    p=lookup('Periods',k,Period=12);q=lookup('Dispatch',k)
    rr.append([n]+[m(p[i+' kWh'])for i in ['PV','Load','Start','End','Backup need']]+[m(q['Backup need kWh'])])
table(275,['Case · MWh','Solar AC','Demand','Start','End','Dec backup','Year backup'],[160,95,95,78,78,106,116],rr,21)
call(51,'The monthly energy balance and the hourly result answer different questions','Stage 17 found a 5.53 MWh December margin at 90% and unrestricted power. At 85% with a 1.5 MW limit, December is 3.42 MWh short before storage capacity limits. Prior charge bridges the deficit and covers hourly curtailment.')
end()
start(3,'How converter power changes storage needs','Purdue   /   12-inch cover   /   Bidirectional AC rating   /   Repeating record with 8,760 hourly steps')
text(32,477,'Minimum usable energy at 85% efficiency',15,'h',teal)
for i,r in enumerate([r for r in data('Converter')if r['World']=='Earth'and r['Cover']=='12'and r['RTE']=='0.85'and r['PCS kW'] in ['500','750','1000','1250','1500']]):
    y=448-i*22;v=r['Floor kWh'];text(32,y,fmt(r['PCS kW'])+' kW',10.4,'m',ink)
    rect(133,y-2,464,12,ice)
    if v:rect(133,y-2,464*float(v)/66000,12,teal if i==4 else blue)
    text(754,y,(m(v)+' MWh'if v else 'Energy deficit'),10.6,'m',ink if v else red,148,'r')
para(32,328,728,'At 500 kW the charger misses too much daytime generation. At 1,500 kW the usable floor matches the unrestricted result. A 1,250 kW converter could also serve the base year with the 28 MWh bank. Compare cost, redundancy and margin before selection.',10.4)
rr=[]
for r,n in zip([r for r in data('Sensitivity')if r['World']=='Earth' and r['Cover']=='12'],['New and conditioned','Aged and conditioned','Aged with 90% thermal factor','Harsher cold and reduced power','Lower efficiency','Stage 17 efficiency with power limit','Additional 5 kW continuous load','Half of converter available']):
    rr.append([n,str(round(float(r['RTE'])*100))+'%',fmt(float(r['PCS kW'])),m(r['Usable kWh']),m(r['Min kWh']),m(r['Gap kWh'])])
table(284,['Sensitivity','Efficiency','kW','Usable MWh','Min MWh','Gap MWh'],[258,94,72,104,100,100],rr,20)
para(32,84,728,'Working size = 1.15 × required stored energy / (0.80 charge window × 0.80 retention × 0.90 temperature factor). Round up to whole MWh and use the larger covered option. The harsher case assumes 75% thermal capacity and converter availability. Neither case is tied to a measured cell temperature.',10.1)
end()
start(4,'Keeping emergency reserves independent','Purdue   /   12-inch cover   /   All possible 72-hour starts including the year boundary   /   No solar credit')
text(32,479,'Two possible outage paths',15,'h',teal)
for j,(name,k,col)in enumerate([('Immediate isolation','2.56 MWh',teal),('Wet shutdown first','4.31 MWh',blue)]):
    y=436-j*41;text(32,y+10,name,11,'b',ink,152);rect(196,y,468,28,col)
    if j:rect(196,y,39,28,gold);text(205,y+10,'6 h',10,'b',white)
    text(254,y+9,'66 h isolated core'if j else '72 h isolated core',11,'b',white);text(760,y+10,k,11,'m',col,88,'r')
para(32,371,728,'The six-hour interval includes one protected path and the N humidity-control branch. The worst combined start is hour 531. Individual peaks occur at different times. Calculate each bank independently before comparing the combined schedule.',10.5)
rr=[]
for d,n in [(0,'Exposed'),(12,'12 inches'),(36,'36 inches')]:
    r=lookup('Protection',d=d)
    rr.append([n]+[m(r[k+' kWh'])for k in ['Core','Mixed','Each protected installed']]+[r['Each protected PCS kW'],m(r['Transition installed kWh']),r['Transition PCS kW']])
table(322,['Cover','Core MWh','Wet¹ MWh','Each A/B MWh','A/B kW','N MWh','N kW'],[123,100,102,135,90,94,84],rr,23)
text(32,214,'¹ Energy at AC loads for six wet hours and 66 isolated hours. The last four columns give proposed equipment ratings.',9.7,'r',gray)
duo(183,'If one core train fails','Each protected bank must deliver up to 2.631 MWh and 47.7 kW. The worst N branch needs 1.684 MWh and 285.4 kW. Keep both protected banks and N charged. A failed N circuit removes the wet option.','What the extra capacity buys','At the assumed aged and cold condition, the surviving bank needs at least 86.1% of its usable window charged and N needs 84.6%. Those thresholds leave no contingency at the binding hour.',86)
text(32,65,'The worst 72 hours of full operation use 24.37 MWh. The working bank alone delivers 14.87 MWh from full.',10.5,'b',red)
end()
start(5,'A separate energy balance for each destination','Ground arrays off Earth   /   440 W modules   /   85% round-trip efficiency is a comparison assumption for all three environments')
rr=[]
for r in data('Bank-options'):
    w=r['World'];d=r['Cover'];x=lookup('Dispatch','Extra + adverse' if w=='Moon'else 'Adverse',d,w)
    rr.append([w+' · '+(d+' in' if d!='0' else 'bare'),fmt(r['Issued modules']),fmt(r['Trial modules']),m(r['Trial floor kWh']),fmt(int(r['Working nameplate kWh'])//1000),fmt(r['Working PCS kW']),m(r['All banks kWh']),m(x['Backup need kWh'])])
table(485,['Site','Issued','Trial','Floor','Working','kW','All banks','Adverse gap'],[113,76,76,82,85,74,105,117],rr,23)
para(32,237,728,'Issued and trial count panels. The floor is usable MWh. Working and all banks are installed MWh. The last column shows AC MWh needed after the trial working battery in adverse weather. Each record has a different duration. Exposed layouts have no upper panels.',10)
duo(185,'Moon   /   8,505 hours','With 12 inches of cover, 354 hours without solar require 112.71 MWh. At 85% the issued array lacks 28.17 MWh per record. Adding one 104-panel row closes the reference cycle. A dusty horizon still leaves 695.97 MWh unmet.','Mars   /   16,488 hours','With 12 inches of cover, the 58 MWh working bank bridges seasonal deficits in the base record. A storm leaves 227.79 MWh unmet, including 626 consecutive hours with a shortfall. Review firm generation and sustained load reduction.',68)
text(32,56,'A panel-count trial assumes additional electrical capacity. It does not change the issued CAD or establish a viable landing site.',9.6,'b',gold)
end()
start(6,'Backup availability and the next design review','Purdue   /   12-inch cover   /   Annual shortfall after a hypothetical alternate source supplies residual demand directly')
rr=[]
for k,t in [('Base','Reference year'),('Adverse','Dim December'),('Snow','Three days of snow'),('One field','One field offline'),('Stress + adverse','Severe demand + dim'),('No PV','All solar offline')]:
    u=lookup('Dispatch',k)
    rr.append([t,num(u['Peak need kW']),u['Hours short']]+[m(lookup('Alternate',k,**{'AC kW':p})['Unserved kWh'])for p in (0,150,500)])
table(484,['Case','Peak kW','Hours short¹','Off · MWh','150 kW · MWh','500 kW · MWh'],[185,90,108,102,121,122],rr,21)
text(32,321,'¹ Before alternate supply. A zero gap at 500 kW assumes uninterrupted availability and sufficient energy for the entire event.',9.7,'r',gray)
duo(293,'Restart and recharge','An empty January start needs 2.42 MWh of outside energy. A full refill takes 17.49 MWh AC, at least 11.7 h at 1.5 MW. Under the 438 kW severe load, 500 kW leaves 62 kW. Working refill then takes 282 h, or allow 82 h for one protected train and N alone.','Power limits and common failures','The 664 kW lamp-control failure and 993 kW cold heating case each exceed 500 kW. Keep them separate. Check inrush, grid-forming operation, switching, thermal rejection, independent control power, fire exposure and loss of both feeds.',181)
call(127,'Stage 19 structural FEA precedes Stage 20 airflow CFD','Review the pressure boundary, airlock, ramp, supports, arrays and cover. Record the revised openings and equipment clearances before meshing the air volume. Return any geometry changes from CFD to structural review.')
text(32,103,'Methods and sources',13,'h',teal)
for i,(name,link)in enumerate([('NLR · 85% efficiency','https://atb.nlr.gov/electricity/2024/commercial_battery_storage'),('SAM · battery life','https://samrepo.nlr.gov/help/battery_life.html'),('DOE · microgrids','https://www.energy.gov/sites/default/files/2022-08/3_Stan-Atcitty_Microgrids-and-Energy-Storage.pdf#page=11'),('UL · fire testing','https://www.ul.com/thecodeauthority/knowledge/understanding-UL-9540A-NFPA-855')]):
    x=32+i*183;text(x,81,name+'  ↗',10.5,'b',blue,157);c.linkURL(link,(x,77,x+161,94),relative=0)
text(32,59,'Stage 18 review ZIP includes the equations, input references and scenario tables. Hourly traces are separate downloads.',9.7,'r',gray)
end();c.save()
