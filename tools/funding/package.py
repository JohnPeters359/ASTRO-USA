"""Rebuild the Zucrow review pack and the public download index."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json, csv, io, subprocess
root=Path('primary-habitat')
p=root/'funding'
data=json.loads((p/'Funding-cases.json').read_text())
cap=json.loads((root/'capital/Capital-basis.json').read_text())
ops=json.loads((root/'operating/Operating-cases.json').read_text())
details=json.loads(subprocess.check_output(['node','-e',"""
const {M}=require('./tools/funding/model.cjs');
console.log(JSON.stringify([0,12,36].map(depth=>{
 const {lines,months}=M.run({depth});
 return {lines,months};
})));
"""]))
def table(records):
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=list(records[0]))
    w.writeheader()
    for row in records:
        w.writerow({k:round(v,8) if isinstance(v,float) else ' '.join(v) if isinstance(v,list) else v for k,v in row.items()})
    return out.getvalue().encode('utf-8-sig')
def add(key,content):
    i=ZipInfo(key,(2027,1,1,12,0,0))
    i.compress_type=ZIP_DEFLATED
    z.writestr(i,content)
def blanks(cols):
    return dict.fromkeys(cols.split(),'')
evidence=blanks('supplier quote_date quote_reference quoted_installed_usd valid_through vendor_lead_weeks exclusions evidence_link verified_by')
with ZipFile(p/'Stage26-Review.zip','w')as z:
    add('README.md',Path('tools/funding/README.md').read_bytes())
    for n in ['ASTRO-USA_Funding26.pdf','Funding-cases.json']:
        add(n,(p/n).read_bytes())
    add('First-90-days.csv',table([dict(when=t,tasks=task,lead=owner,action=work,**blanks('assigned_to due_date evidence decision closed_by'))for t,task,owner,work in data['actions']]))
    add('Methods.csv',table([dict(topic=t,url=u,application=d)for t,u,d in data['references']]))
    add('Capital-sources.csv',table([dict(source=k,title=t,url=u,basis=d)for k,(t,u,d)in cap['sources'].items()]))
    add('Operating-sources.csv',table([dict(topic=t,url=u,application=d)for t,u,d in ops['sources']]))
    for c,m in zip(data['cases'],details):
        folder=str(c['a']['depth'])+'in/'
        packs={r['id']:r for r in c['packs']}
        packages=[]
        partners=[]
        items=[]
        for r in c['packs']:
            row=dict(r)
            row['start']+=1
            row['latest']+=1
            row['planning_lead_months']=row.pop('lead')
            row['evidence_required']=row.pop('gate')
            row['fallback']=row.pop('stop')
            row.update(blanks('decision_owner review_date decision evidence_link'))
            packages.append(row)
            partners.append(dict(pkg=r['id'],name=r['name'],lead=r['owner'],possible_source=r['partner'],
                due_month=r['start']+1,paid_case=r['paid'],student_case=r['withStudents'],equipment_ceiling=r['giftMax'],
                verified_cash_usd=0,verified_equipment_usd=0,paid_gap=r['gap'],student_gap=r['withStudents'],status='No verified support credited',
                **blanks('sponsor contact cash_proposed_usd equipment_proposed_usd restrictions matching_required release_date expires asset_custody approval evidence_link reviewed_by'),
                fallback=r['stop']))
        for j,r in enumerate(m['lines'],1):
            a=packs[r['pkg']]
            items.append(dict(position=j,**r,owner=a['owner'],first_month=a['start']+1,planning_lead_months=a['lead'],
                possible_source=a['partner'],**evidence,**blanks('sponsor restrictions verified_cash_usd verified_goods_usd decision_owner')))
        quotes=[]
        for q in c['quotes']:
            row=dict(q)
            row['earliest_month']=row.pop('by')
            row['max_package_lead_months']=row.pop('lead')
            row.update(evidence)
            quotes.append(row)
        for name,records in [('Packages',packages),('Items',items),('Sponsors',partners),('Quotes',quotes),
                             ('Monthly',m['months']),('Quarterly',c['quarters'])]:
            add(folder+name+'.csv',table(records))
    for name in ['operations/Discharge-conflicts.csv','mockup/Mockup-BOM.csv']:
        rel=root/name
        add(str(rel),rel.read_bytes())
    for name in ['data','capital-data','capital-model','operating-data','operating-model','funding-data','funding-model']:
        rel=Path('website')/(name+'.js')
        add(str(rel),rel.read_bytes())
    add('tools/funding/model.cjs',Path('tools/funding/model.cjs').read_bytes())
with ZipFile(p/'Stage26-Review.zip')as z:
    assert not z.testzip() and len(z.namelist())==len(set(z.namelist()))
    def read(name):
        return list(csv.DictReader(io.StringIO(z.read(name+'.csv').decode('utf-8-sig'))))
    assert len(read('First-90-days'))==9
    for c in data['cases']:
        d=c['a']['depth']
        f=str(d)+'in/'
        assert len(read(f+'Items'))==(407 if d else 393)
        assert len(read(f+'Quotes'))==30
        assert len(read(f+'Monthly'))==72 and len(read(f+'Quarterly'))==24
        assert len(read(f+'Sponsors'))==len(read(f+'Packages'))==len(c['packs'])
        for key in ['paid','withStudents']:
            assert abs(sum(float(r[key])for r in read(f+'Items'))-c['total'][key])<.001
        for name,key in [('Quotes','amount'),('Monthly','total'),('Quarterly','release'),('Sponsors','paid_gap')]:
            assert abs(sum(float(r[key])for r in read(f+name) if r.get('counted')!='False')-c['total']['paid'])<.001
files=[[str(v),v.stat().st_size]for v in sorted(p.iterdir())if v.suffix in ('.pdf','.zip','.json')]
Path('website/funding-files.js').write_text('const FUNDING_FILES='+json.dumps(files)+';\n')
print(files)
