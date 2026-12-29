"""Proposed room references. No physical installation, recording or automatic control."""
from radial import *
old=load('food-instruments')
site=load('site12')
water=load('water12')
xyz={b['tag']:list(b['mid'])for b in bays}
xyz.update(HUB=[0,0],AL=[0,41.495],DOCK=[0,46.04])
xyz.update(exits)
for k,(a,b,w,h) in site['zones'].items():xyz[k]=[a+w/2-91,b+h/2-231]
for t in tunnels:xyz[t['tag']]=[(u+v)/2 for u,v in zip(t['a'],t['b'])]
tags=[]
def clone(ref,k):
    for name,kind,loc,x,y,z,desc,*_ in old['tags']:
        if loc==ref and ref in name and not name.startswith(('CAM-','PRV-')):
            tags.append([name.replace(ref,k),kind,k,*xyz[k],z,'Station reference','Placement review'])
for b in bays:
    k=b['tag']
    clone('F-A1'if b['z']!='C'else 'C-A4'if k in ('WT-01','PW-01')else k,k)
for k in ['HUB','AL','Y','RV','PV1','PV2']:clone(k,k)
for k in exits:clone('X1',k)
for t in tunnels:
    k=t['tag']
    for side,p in zip('AB',[t['a'],t['b']]):tags.append(['POS-'+k+'-'+side,'POS',k,*p,2.58,'Portal position','Reference only'])
for tag,k,line,name,review in water['devices']:
    station=('TN-'+k) if k in 'WES'else k
    tags.append([tag,'WATER',station,*xyz[station],2.0308,name+' / '+line,review])
channel=[[a,b,c,d,e.replace('F-A1','F-W01'),f]for a,b,c,d,e,f in old['channel']]
cams=[]
for r in old['cameras']:
    tag,k,label,typ=r[:4]
    k={'F-A1':'F-W01','X1':'C-X2A','X2':'C-X2B','X3':'C-X5A','X4':'C-X5B'}.get(k,k)
    if tag=='CAM-11':k='DOCK'
    if k in exits:label='Exit '+k
    cams.append([tag,k,label,typ,*r[4:]])
    tags.append([tag,'CAM',k,*xyz[k],3.18,typ,'Virtual station'])
ids=[r[0] for r in tags]
assert len(set(ids))==len(ids),Counter(ids).most_common(3)
assert all(r[4]in ids for r in channel),[r[4] for r in channel if r[4]not in ids]
write('P07-instruments','Tag,Type,Station,Reference X m,Reference Y m,Reference Z m,Role,Review',tags)
write('P07-cameras','Tag,Station,View,Type,Scope,Record,Stream,Audio,Notes',cams)
js('stations12','STATIONS12',dict(tags=tags,cameras=cams,channel=channel,centers=xyz))
print(len(tags),'reference points')
