"""P04. Replace reserved P03 farm solids. Maintain thresholds and route graph."""
from pathlib import Path
import csv,math
from collections import Counter

def plan(m,units,links,write):
    old=Path('primary-habitat/assembly/Link-furnishings.csv')
    lockers=[r for r in csv.reader(old.open(encoding='utf-8-sig')) if r[0]=='LR2' and r[4]=='dry']
    travel={r[1]:r[3].startswith('SLIDE') for r in links}
    space=list(units);hold={}
    # Longest displaced units first, put removable dry units on sliders before using fixed space.
    for r in sorted(lockers,key=lambda r:(-float(r[10]),r[2])):
        u=min((a for a in space if a[10]>=float(r[10])),key=lambda a:(not travel[a[1]],a[10],a[2]))
        space.remove(u);hold[u[2]]=r
    assert len(space)==35 and len(hold)==135 and not any(travel[r[1]]for r in space)
    slots=[];grid=[];where={r[0]:r for r in m.scenes['ZR1']}
    def tower(k,n,x,y,z,yaw,site):
        grid.append([k,n,site,round(x,5),round(y,5),z,yaw,k+'-P',k+'-LOW',k+'-WET',k+'-Q',k+'-L',k+'-HI'])
    for k,g,x,y,z,yaw,*_ in m.scenes['ZR1']:
        if g not in ('NFT10','T11'):continue
        for side in [-1,1]:
            for j in range(-2,3):
                sidecode='L' if side<0 else 'R'
                sign=1 if not yaw else -1
                tower(k+'-'+sidecode+str(j+3),k,x+sign*(1.19 if g=='T11' else 1.32)*side,y+sign*1.18*j,1.5308,(yaw-side*90)%360,'Bay')
    for r in units:
        key=r[2];stored=hold.get(key);w=r[10];s=r[9];pose=where[key]
        n=0 if stored else 1+(w>=2.35)
        if stored:
            pl=float(stored[10])
            pose[1]=m.cassette(s,'dry',pl)
            r[4]='dry';r[12]=r[13]=0
            r[14]='Removable dry storage. Unload to a separate space before any sleeve movement.'
        else:
            pose[1]='TRAYwet'+str(s)+'x'+str(n)
            if pose[1] not in m.groups:
                m.begin(pose[1])
                for j in range(n):
                    u=(j-(n-1)/2)*1.18
                    # The full tower sits on a raised, cantilevered plinth. The deck stops at 1.13 m.
                    m.add('rail',u,1.065*s,.1375,1.08,.10,.275)
                    m.add('foot',u,1.2*s,.2875,1.16,.40,.025)
                    proxy(m,u,s*1.20,.30)
            for j in range(n):
                u=(j-(n-1)/2)*1.18
                p,q=(u,s*1.20) if not r[8] else (s*1.20,-u)
                tower(key+'-'+str(j+1),key,r[5]+p,r[6]+q,1.8308,(r[8]+(180 if s<0 else 0))%360,'Conditional')
            r[4]='hold';r[13]=round(n*.96,2);r[14]='Fixed only. Prove support, containment, light and access before adding.'
        slots.append([key,r[1],w,'Sleeve' if travel[r[1]] else 'Fixed',round(w*1.2,3),
            stored[2] if stored else '',float(stored[10])if stored else '',r[4],n,round(n*.96,2),r[14]])
    assert Counter(r[2]for r in grid)=={'Bay':260,'Conditional':44}
    write('Gallery-audit','Position,Link,Available m,Parent type,P03 gross m2,LR2 dry ID,Required m,Use,Towers,Optional projected m2,Constraint',slots)
    write('Tower-locations','Unit,Parent,Scope,Hub X m,Hub Y m,Base Z m,Yaw deg,Pump,Low,Wet,Flow,Light,Return high',grid)
    for r in links:
        if r[-1]:r[4]='Storage and tower study'if any(a[1]==r[1] for a in space)else 'Dry storage'
    return grid

def proxy(m,x,y,z):
    m.add('case',x,y,z+.18,1.10,.33,.36)
    for sign in (-1,1):m.add('rack',x+.566*sign,y,z+.95,.025,.395,1.9)
    for j in range(3):
        h=z+.413+.53*j
        m.add('tray',x,y,h,1.09,.33,.082)
        m.add('leaf',x,y,h+.147,1,.32,.212)
        m.add('trim',x,y,h+.40,1.04,.13,.032)

def bays(m):
    m.begin('NFT10')
    for side in [-1,1]:
        for j in range(-2,3):
            # Map the local rack length onto the module axis. Shell centre is z=0.
            start=len(m.groups['NFT10'])
            proxy(m,j*1.18,side*1.32,-1.2192)
            for idx in range(start,len(m.groups['NFT10'])):
                mat,(x,y,z,l,w,h)=m.groups['NFT10'][idx]
                m.groups['NFT10'][idx]=(mat,[y,x,z,w,l,h])
    m.begin('ECLSS')
    for side in (-1,1):
        for j in range(3):
            u=1.27*side;v=(j-1)*1.80
            m.add('case',u,v,-.20,.60,1.50,2.0384)
            m.add('frame',u-.156*side,v,.875,.20,1.23,.11)
            m.add('trim',.954*side,v,.6,.032,1.30,.09)
            m.add('display',.955*side,v,-.02,.03,.41,.25)
            m.add('rail',.95*side,v,-.72,.04,1.21,.09)

