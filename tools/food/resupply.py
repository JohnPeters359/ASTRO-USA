"""Annual cargo is the dietary allowance, not total habitat logistics."""
from full import *
def gap(j,sex):return max(0,nut[j][5 if not sex else 8]-nut[j][4 if not sex else 7])
def ca(s):
    k=4+3*s
    return max(0,max(1000,nut[24][k]/1.5)-nut[21][k])
stocks=[
 ['Iodized salt','g',3.8,3.8,1,'Reference mass only. Iodine and sodium already counted.'],
 ['Choline equivalent','mg',gap(20,0),gap(20,1),.411,'Bitartrate mass proxy. Assay greens.'],
 ['Calcium equivalent','mg',ca(0),ca(1),.40,'Carbonate mass proxy to screen P to Ca at 1.5.'],
 ['Vitamin D','µg',25,25,1,'No credit for unassayed food.'],
 ['Vitamin B12','µg',2.4,2.4,1,'No dependable plant credit.'],
 ['Biotin','µg',30,30,1,'Unverified coverage'],
 ['Chromium','µg',35,25,1,'Unverified coverage'],
 ['Fluoride','mg',4,3,1,'Check water before purchase'],
 ['Molybdenum','µg',45,45,1,'Unverified coverage'],
 ['Premix carrier','g',1,1,1,'Planning allowance, dry basis']]
price=[['Starship',50938,100000,149062],['New Glenn',58354,128366,198378],['SLS Block 1',220872,290480,360089]]
for r in stocks:
    mass={'µg':1e-9,'mg':1e-6,'g':1e-3}[r[1]]*6*365/.83/r[4]
    m,f=r[2:4]
    r.extend([v*mass for v in [min(m,f),(m+f)/2,max(m,f)]])
    r.extend([r[7]*p[2] for p in price])
st=[sum(x[i] for x in stocks)for i in (6,7,8)]
write('Annual-supplies','Item,Daily unit,M reference,F reference,Active fraction,Basis,Low kg per y,Mixed kg per y,High kg per y,Starship USD per y,New Glenn USD per y,SLS USD per y',stocks)
# Identical 18,210 kcal plan both ways. Exclude water and add 17% packaging by gross mass.
dry=sum(g*(1-w/100)for g,w in zip(grams,raw[7]))*6/1000
year=dry*365/.83
shipped=year+st[1]
backup=year*30/365
initial=year*120/365
cargo=[['Same menu entirely shipped',shipped],['Local harvest, supplements only',st[1]],['Avoided dry food',year],['Initial 120 days',initial],['Separate emergency 30 days',backup],['CO2 deficit at 95% if delivered',test[0][1]['needC']*365],['CO2 deficit at full return if delivered',test[1][1]['needC']*365]]
ex=.234*.4189*.90*44/12
recycle=[]
for ret in [0.95,0.99,1,0.96]:
    for use in [0,ex]:
        for q in [None,prior]:
            a=gas(tot,ret,1,q)
            net=a['netO']-use*32/44
            balance=a['needC']-use
            recycle.append([ret,0 if not use else .9,q or tot['o']*44/32/tot['c'],net,min(100,net/4.92*100),max(0,4.92-net),balance,balance*365,365*balance*12/44,st[1]+365*balance])
    cargo.append(['Residual CO2 with '+str(round(ret*100))+' percent plant residue and 90 percent solids carbon',recycle[-1][7]])
# The full-use plan returns unused biomass once, after meal portions are taken.
# Preserve the original scenario indices and include the conservative joint target.
summary_case=recycle[14]
assert summary_case[0]==.96 and summary_case[1]==.90
cargo.append(['96 percent plus solids, diet and delivered CO2, no vessels',summary_case[9]])
write('Carbon-recovery','Residue fraction,Separate solids carbon fraction,Crop molar quotient,Net O2 kg per d,Percent crew O2,Supplement O2 kg per d,CO2 gap kg per day,Annual CO2 kg,Annual C equivalent kg,Diet and gas only kg per year',recycle)
write('Freight','Scenario,Vehicle comparison,kg,Low USD per kg,Base USD per kg,High USD per kg,Low USD,Base USD,High USD',[[l,b,v,*c,*[k*v for k in c]]for l,v in cargo for b,*c in price])
# Frame estimates use the Stage 10 benchmarks. W allowance covers both 2 and 3 tier peak lamps.
nb=sum(v[1] for v in program.values())*10
hardware=[
 ['Profile allowance', (660*4*2.3+nb*4*(1.1+.72))/.0254,.45,'in','C1'],
 ['Cuts',nb*12,3,'ea','C1'],
 ['Pump with 5% stock',693,51.02,'ea','C4'],
 ['Dimmable LED',660*800/160,266.67,'160 W equivalent','C6'],
 ['Preparation',660*8,31.87,'h','C9'],
 ['Trade review',660*4,46.08,'h','C9']]
vals=[a*b for _,a,b,*_ in hardware]
rack=[sum(vals[:4]),sum(vals[:4])+vals[-1],sum(vals)]
write('Full-partial-cost','Item,Quantity,USD per unit,Unit,Ref,USD',[[*r,v]for r,v in zip(hardware,vals)])
summary=dict(recycle=recycle,stocks=stocks,range=st,price=price,dry=year,ship=shipped,backup=backup,initial=initial,parts=rack)
print(summary['range'],year,shipped,initial,backup,rack,tot['canopy'],tot['usd'])
Path('website/cargo11.js').write_text('const CARGO11='+json.dumps(summary,separators=(',',':'))+';\n')
