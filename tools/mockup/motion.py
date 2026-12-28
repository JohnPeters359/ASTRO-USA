"""Discrete unoccupied mock-up interference checks, never a motion or safety release."""
from geometry import models, common, out, csv
def check(left,right):
    n=0
    for a,tag,obj in left:
        b=obj.BoundingBox()
        for t,u,o in right:
            c=o.BoundingBox()
            if any(min(getattr(b,k+'max'),getattr(c,k+'max'))-max(getattr(b,k+'min'),getattr(c,k+'min'))<.0001 for k in 'xyz'):continue
            v=common(obj,o);n+=1
            assert v<=.1,(a,t,v)
    return n
def test():
    findings=[]
    for key,h in [('BAY',4250),('LOCK',2745)]:
        group=models[key]
        static=[(a,c,o)for a,c,o,op,d in group if not op.startswith('door')]
        for angle in range(0,91,5):
            moving=[]
            for a,c,o,op,d in group:
                if not op.startswith('door'):continue
                s=-1 if op=='doorA'else 1
                x=s*(h-160)
                moving.append((a,c,o.rotate((x,-580,0),(x,-580,1),s*angle)))
            checks=check(moving,static)
            findings.append((key,'Both leaves',angle,'deg',checks,0))
        print(key,'both end sweeps passed',flush=True)
    for stroke in range(0,101,10):
        by=[[]for j in range(3)]
        for a,c,o,op,d in models['LINK']:
            if op=='bridge':continue
            i=int(op[5])
            by[i].append((a,c,o.translate((-11*i*(100-stroke),0,0))))
        checks=sum(check(by[j],by[k])for j in range(3)for k in range(j))
        findings.append(('LINK','Sleeves, bridge removed',stroke,'percent',checks,0))
    print('LINK stroke passed',flush=True)
    # Registration in single-level ZR1. No duplicate placeholder solids.
    def position(k,x):return [(a,c,o.translate((x,0,0)))for a,c,o,_,_ in models[k]]
    a,b,c=position('LOCK',33645),position('LINK',36390),position('CAB',39990)
    n=check(a,b)+check(b,c)+check(a,c)
    findings.append(('ZR1','Adjacent assemblies',3600,'mm',n,0))
    with (out/'Motion-checks.csv').open('w',newline='')as f:
        w=csv.writer(f);w.writerow(['Model','Study','Station','Unit','OCC pairs after bounds filter','Intersections above 0.1 mm3']);w.writerows(findings)
    print(len(findings),'states',sum(row[4]for row in findings),'candidate pairs')
if __name__=='__main__':test()
