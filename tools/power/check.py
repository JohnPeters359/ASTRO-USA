"""Independent audit of exported Stage 16 chronology, feeder sums and files."""
from pathlib import Path
from zipfile import ZipFile
import csv,fitz,ezdxf,json,numpy as np
D=Path('primary-habitat/power')
def read(name):
    with open(D/(name+'.csv'),encoding='utf-8-sig')as f:return list(csv.reader(f))[1:]
def check(v,u,t=.00001):np.testing.assert_allclose(v,u,atol=t,rtol=0)
def mask(q,a):return [x for x in q if x[:len(a)]==a]
total=0;clock=np.array(read('../water/Full-power'),float)
farm=read('Farm-branches');assert len(farm)==198
y=np.zeros(24)
for r in farm:
    f=float(r[5]);h=int(float(r[6]));s=int(float(r[7]));y+=f*((np.arange(24)-s)%24<h)
    check(f*h,float(r[8]))
check(y,clock[:,5],.000034);check(y.sum(),5183.541,.0008);check(y.max(),227.54,.01)
feed=read('Panel-schedule');ck=read('Circuit-schedule');r=read('Load-cases')
assert len(r)==27 and len(feed)==324 and len(ck)==71*27
assert len({tuple(v[:3])for v in r})==27
for a in r:
    k=a[:3];w,d,m=k;name=f'{w}-{d}in-{m}'
    with ZipFile(D/(name+'.zip'))as z:
        with z.open(name+'.csv')as f:arr=np.loadtxt(f,delimiter=',',skiprows=1).T
    h,farm,wfan,ls,other,ground,yard,heat,cool,pump,loss,load,N,A,B,S,gal,fan,Q,og,co,thermal,reject=arr
    count={'Earth':8760,'Moon':8505,'Mars':16488}[w];total+=count
    check(h,np.arange(count));assert np.min(arr)>=-.001
    check(S,N+A+B,.0021);check(load,N*.97+(A+B)*.94,.0021);check(load+loss,S,.0011);check(arr[1:10].sum(0),load,.0051)
    check(Q,ls-.6*og,.0015)
    check(farm,np.resize(y,count) if m!='Critical'else 0,.0006)
    if m=='Critical':check(B+N+wfan+gal+yard,0)
    else:check(A,B)
    if w!='Earth':check(ground,0)
    check(S.max(),float(a[5]),.00051);check(S[int(a[4])],float(a[5]),.00051)
    check(S.mean()*24,float(a[7]),.0121);check(load.mean()*24,float(a[10]),.0121)
    check(S.sum()/1000,float(a[8]),.009)
    check(float(a[7])*365/1000,float(a[9]))
    for idx,n in enumerate([6,24,72,354]):
        i=int(a[12+2*idx]);v=float(a[13+2*idx])
        check(S[i:i+n].sum(),v,n*.00051);check(np.convolve(S,np.ones(n),'valid').max(),v,n*.00051)
    panel=mask(feed,k);branches=mask(ck,k)
    check(sum(float(x[10])for x in panel),float(a[5]))
    check(sum(float(x[7])for x in panel),float(a[10]))
    for f in panel:
        subset=mask(branches,k+[f[3]])
        assert subset
        check(sum(float(x[7])for x in subset),float(f[6]));check(sum(float(x[8])for x in subset),float(f[7]))
    pp=mask(read('Coincident-peak'),k)[0]
    check(arr[1:,int(a[4])],np.array(pp[4:],float),.00051)
    ff=mask(read('Failure-tests'),k[:2])
    if m=='Critical':
        for z in ff:
            if z[2]in ('A lost','B lost'):
                check(float(z[3]),float(a[5]));check(float(z[5 if z[2]=='A lost'else 6]),0)
        mix=mask(read('Transition-hours'),k[:2]);line=mask(read('Transition'),k[:2])[0]
        assert len(mix)==72 and [t[4]for t in mix].count('Wet transition')==6
        check(sum(float(x[-1])for x in mix),float(line[3]),.00005)
        check([float(x[-1])for x in mix[6:]],S[int(line[2])+6:int(line[2])+72],.0006)
        for x in mix:check(sum(map(float,x[5:8])),float(x[-1]))
assert len(read('Failure-tests'))==81 and total==303777
for r in read('Reconciliation'):
    check(float(r[2]),float(r[3]));check(float(r[4]),float(r[5]))
for r in read('Reserve-test'):check(float(r[4])+float(r[5]),9.2)
for x in D.glob('*.dxf'):
    doc=ezdxf.readfile(x)
    assert not doc.audit().has_errors and len(doc.modelspace().query('LINE'))>45
pdf=fitz.open(D/'ASTRO-USA_Power16.pdf');assert len(pdf)==len(pdf.get_toc())==8
for i,page in enumerate(pdf):
    assert len(page.get_text())>650 and 'E–16'+str(i+1).zfill(2) in page.get_text()
    for x,y,u,v,*_ in page.get_text('blocks'):assert x>=0 and y>=0 and u<=page.rect.width and v<=page.rect.height
with ZipFile(D/'Stage16-Review.zip')as z:
    assert not z.testzip() and z.read('Methods.md')==Path('tools/power/README.md').read_bytes()
    for f in D.iterdir():
        if f.suffix!='.zip':assert z.read(f.name)==f.read_bytes()
print('Verified 303,777 hourly rows, 81 fault and sensitivity rows, 324 panel records, 1,917 circuit rows, 198 farm groups, three DXFs, eight electrical sheets and bundle.')
