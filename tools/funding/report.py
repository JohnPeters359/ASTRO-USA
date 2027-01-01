"""Produce the static baseline report from the same model that runs in the explorer."""
from pathlib import Path
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D=Path('primary-habitat/funding')
x=json.loads((D/'Funding-cases.json').read_text())
cases=x['cases']
a,b,c=cases
p={r['id']:r for r in b['packs']}
base='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
for k,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(k,'/usr/share/fonts/truetype/artifacts/'+path))
pdf=Canvas(str(D/'ASTRO-USA_Funding26.pdf'),pagesize=(792,612),invariant=1)
pdf.setTitle('ASTRO-USA  /  Earth analog funding and delivery  /  Stage 26')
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
    rect(32,574,15,10,gold);txt(55,574,'ASTRO-USA   /   SEARCH     +     ZR7 M23     /     FUNDING AND DELIVERY',10.3,'m',ink)
    txt(760,574,tag.upper(),10.3,'m',teal,260,True)
    txt(32,532,title,27,'h')
    txt(32,507,sub,11.4,'r',gray)
    rect(32,35,728,.85,rule)
    txt(32,17,'01 JAN 2027    /    CONCEPT ESTIMATE    /    USD',9,'m',gray)
    txt(397,17,'Open the funding plan',9.4,'b',teal,190,False,base+'#costs/funding')
    txt(760,17,f'STAGE 26     /     {i:02} OF 05',9,'m',gray,200,True)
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
def spend(case,k='paid'):return case['total'][k]
def summary(s):return [usd(s[k]) for k in ['direct','hold','paid','withStudents']]
def series(quarters,k):return sum(q[k] for q in quarters)
f=b['first']
page(1,'01   /   Decision brief','The first funding request for Zucrow','Proposed six-person research habitat   /   12 inches of cover   /   One 90-day mission in the first operating year')
stat(32,402,236,'FIRST 90 DAYS',usd(f['paid']),'Study, fit trial and risk allowance')
stat(278,402,236,'BUILD INCLUDING TRIAL',mm(b['build']['paid']),'60 months from study approval')
stat(524,402,236,'THROUGH OPERATING YEAR 1',mm(spend(b)),'Includes annual replacements fund')
txt(32,372,'Start with two decisions',15,'h')
para(32,350,728,'Seek support for a Zucrow feasibility review and an unpressurized, full-size fit trial. At day 90, decide whether the evidence warrants detailed design. No transferable cash, equipment gifts or student hours have been verified for this scope. The paid case is the funding gap.',11.3,stop=302)
tab(290,['First request','Direct work','Risk held','All paid','Student help'],[[r['name']]+summary(r)for r in (p['S'],p['M'])]+[['Total for decision']+summary(f)],[224,128,120,130,126],h=24,hi=(2,))
para(32,173,728,'Stage 24 already includes the '+usd(p['S']['paid'])+' study. The incremental '+usd(p['M']['paid'])+' covers the trial, including its reserve. Adding the full first request to the capital estimate would count the study twice. The annual operating plan adds '+usd(p['Y']['paid'])+' after handover.',10.8,stop=131)
note(32,109,349,'Current scope','The preferred Zucrow plot is hypothetical, unconfirmed and unsecured. Use the same three 22-bay wings, central habitat, separate Mission Control and Zucrow yard for this review.')
note(411,109,349,'Before making commitments','Obtain a study owner, a spending limit and written permission for the work. Prices and timing are assumptions. No spending, construction or occupancy approval is implied.')
done()
page(2,'02   /   First 90 days','What the first request would deliver','The two packages run together. The site work covers Zucrow only. The shop trial uses the current two-berth layout.')
short=[
 'Name the faculty sponsor, purchasing authority, finance owner and backups.',
 'Set the six-person brief. Request site, plot-boundary and utility records.',
 'Verify the owner, condition and transfer terms of any proposed reuse.',
 'Check both covered versions on the same Zucrow footprint.',
 'Assign interface owners for utilities, alerts, access and isolation.',
 'Obtain the fixture review, shop approval, drawings and material quotes.',
 'Run the inert fit trial if authorized. Log clearances and unresolved issues.',
 'Reconcile installed quotes, lead times, labor, restrictions and annual support.',
 'Record the decision to continue, revise or pause, with owners and deadlines.']
tab(484,['When','Lead role','Deliverable'],[[r[0],r[2],s] for r,s in zip(x['actions'],short)],[109,183,436],h=22.5,hi=(8,),left=(0,1,2))
txt(32,231,'Feasibility · 340 professional hours',14,'h',teal)
para(32,208,348,'Q01 uses 120 site design hours and 40 electrical hours. Q02 uses 60 site design hours and 40 hours each for shell review, exit review and coordination. At $145 per hour, these total $49,300 plus $24,650 in risk held.',10.7,stop=145)
txt(411,231,'Fit trial · 164 staff-hours',14,'h',teal)
para(411,208,349,'Q03 carries $67.34 for sheets and tape and $7,150 for floor access, templates, gauges and supplies. Add 60 preparation hours at $35, 80 trade hours at $85 and 24 review hours at $145. The open-scope reserve is 50%.',10.7,stop=145)
rect(32,53,728,78,light)
txt(46,109,'If the full request is unavailable',12.5,'h',teal)
para(46,90,698,'Keep the desk study and quote requests within any authorized scope. Defer the trial until the shop, fixture and supervision costs are covered. The trial checks fit and removal only. Its allowances exclude an occupied or pressurized article. Reconcile any bundled supplier scope before adding it.',10.3,stop=58)
done()
page(3,'03   /   Dependencies','A conditional five-year delivery plan','Month 1 begins with study authorization. Lead estimates are included in each package. They are not supplier commitments.')
for i,(t,co)in enumerate([('Controls handover',ink),('Parallel work',teal),('First operating year','#bb7909')]):
    rect(32+160*i,476,11,9,co);txt(49+160*i,476,t,9.8,'b',gray)
txt(760,476,'M = month after kickoff',9.6,'m',gray,205,True)
xx=248;scale=330/72
for i in range(6):txt(xx+55*i+6,449,'Y'+str(i+1),9.4,'m',gray)
txt(32,449,'Package',9.8,'b',gray);txt(647,449,'Months',9.8,'b',gray,68,True);txt(760,449,'Paid budget',9.8,'b',gray,103,True)
order='SMDPCHEBLRUFIVY'
for i,k in enumerate(order):
    r=p[k];y=426-20.7*i
    if i%2==0:rect(32,y-5,728,19.8,light)
    txt(36,y,k,9.6,'m',teal)
    txt(57,y,r['name'],10.1,'b'if r['critical']else 'r',ink,186)
    for j in range(7):rect(xx+55*j,y-4,.7,20,rule)
    rect(xx+r['start']*scale,y-1,r['len']*scale,9.3,'#bb7909' if k=='Y'else ink if r['critical']else teal)
    txt(647,y,f"{r['start']+1}–{r['end']}",9.8,'m',gray,60,True)
    txt(760,y,usd(r['paid']),10,'b',ink,101,True)
para(32,106,728,'Both kickoff packages must finish before detailed design. The shell, lifting, utilities, fit-out, integration and verification then control handover. A six-month wait for shell fabrication moves the target to month 66. The site package has ten months of scheduling flexibility before it affects completion.',10.5,stop=70)
txt(32,50,'All starts require approval. Delays may raise costs. The model shifts dates only and does not include a delay premium.',10.05,'b',teal)
done()
page(4,'04   /   Cash timing','When construction needs the most funding','Keep the full package approval separate from the cash forecast. Both views describe the same project dollars.')
q=b['quarters'];peak=b['peak']
for i,(n,col) in enumerate([('Planned payments',ink),('Risk and replacement funds','#b8740a')]):
    rect(32+178*i,477,11,9,col);txt(50+178*i,477,n,10,'b',gray)
txt(760,477,'Quarter 5   /   '+mm(peak['total']),11,'b',teal,200,True)
for j in range(3):
    y=338+55*j
    rect(32,y,728,.6,rule)
for i,t in enumerate(q):
    xx=33+i*30.33
    h=119*t['expenses']/peak['total'];reserve=119*(t['hold']+t['renewal'])/peak['total']
    rect(xx,339,23,h,ink);rect(xx,339+h,23,reserve,'#b8740a')
    if i in [0,3,4,7,11,15,19,23]:txt(xx,321,'Q'+str(i+1),9.3,'m',teal if i==4 else gray)
rows=[]
for i in range(6):
    block=q[4*i:4*i+4]
    rows.append(['Year '+str(i+1)]+[usd(series(block,k))for k in ['release','expenses','hold','renewal','total']])
tab(301,['Period','Approve at start¹','Payments','Risk held','Renewal fund','Cash + reserves'],rows,[84,144,131,112,118,139],h=21.5,hi=(1,))
para(32,131,728,'¹ These are the full budgets for packages starting in the period. For months 13–15, secure '+mm(peak['release'])+' for site work and shell fabrication. The same quarter requires '+mm(peak['expenses'])+' of expected payments and '+mm(peak['hold'])+' in risk set-asides, including work already underway.',10.3,stop=87)
para(32,80,728,'Construction payments assume 20% at start, 70% across the work and 10% at completion. Other work is distributed evenly. Ring-fence risk at release. Accrue replacement funding monthly. Figures use planning prices and exclude financing and escalation.',10.3,stop=44)
done()
page(5,'05   /   Funding evidence','What to verify with each funding source','The review archive includes quote worksheets, 15 package records, a sponsor ledger and a 72-month forecast for the reference case.')
tab(484,['Scope','Potential source','Evidence to request'],[
 ['First trial','Shop and material partners','Current drawing revision, floor access, labor and delivery terms.'],
 ['Design and civil','Campus and design partners','Site authorization, survey, permit scope and accepted deliverables.'],
 ['Shell and transport','Fabricators and logistics partners','Installed cost, joint reviews, first article, route, inspection and lifts.'],
 ['Energy and utilities','Power and building partners','Storage service, utility capacity, interconnection and replacement terms.'],
 ['Controls and farms','Equipment and research partners','Delivered cost, exclusions, maintenance, ownership and installation.'],
 ['Operations','Recurring allocation and studies','Named budget holder, annual support, relief coverage and restrictions.']
 ],[151,204,373],h=23,left=(0,1,2),size=10.1)
txt(32,297,'Funding through the first operating year',14.5,'h')
tab(281,['Cover','Build with trial','Operating year','Paid total','With student help'],[[label(v['a']),mm(v['build']['paid']),mm(spend(v)-v['build']['paid']),mm(spend(v)),mm(spend(v,'withStudents'))]for v in cases],[97,153,146,144,188],h=22,hi=(1,))
para(32,172,728,'All 30 applicable quote and budget requests remain open. The largest direct estimates cover shell and connectors, power backup including solar, and support structures. Eligible equipment has a '+mm(b['base']['giftMax'])+' ceiling for the 12-inch case. Only credit documented usable purchases. Funding cannot resolve the two south exit conflicts or authorize occupancy.',10.4,stop=123)
txt(32,101,'Reference methods and contacts',12.7,'h',teal)
for i,(title,url,desc)in enumerate(x['references']):
    y=80-15.8*i
    txt(32,y,title,9.6,'b',teal,142,url=url)
    txt(183,y,desc,9.4,'r',gray,577)
done()
pdf.save()
