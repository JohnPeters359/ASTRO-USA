"""Run from the project root. Optionally supply the static dist directory."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import argparse, csv, re

def records(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
def digest(p):
    return sha256(p.read_bytes()).hexdigest()
def inventory(path):
    return {p.relative_to(path) for p in path.rglob('*') if p.is_file()}

def audit(dist=None):
    root=Path('.')
    source={p for p in inventory(root) if p.parts[0] in {
        'downloads','moon-base-challenge','primary-habitat','publications','systems','website','index.html','SHA256SUMS'}}
    listed={Path(line[66:]):line[:64] for line in Path('SHA256SUMS').read_text().splitlines()}
    assert set(listed)=={p for p in source if p.parts[0] not in {'website','index.html','SHA256SUMS'}}
    for p,h in listed.items():
        assert h==digest(p), p
    if dist:
        actual=inventory(dist)
        assert source==actual, (source-actual,actual-source)
        for p in source:
            assert not (dist/p).is_symlink() and digest(p)==digest(dist/p),p
    for p in source:
        if p.suffix=='.css':
            for ref in re.findall(r'url\(([^)]+)\)',p.read_text()):
                s=ref.strip("\"' ")
                if not s.startswith(('data:','https:','#')):
                    assert (p.parent/s).is_file(),(p,s)
        if p.suffix=='.js':
            for s in re.findall(r'(?<![A-Za-z0-9_/-])(?:primary-habitat|views|moon-base-challenge|publications|systems)/(?:[\w.-]+/)+[\w.-]+\.(?:csv|zip|pdf|dxf|webp|html|png)',p.read_text()):
                assert Path(s) in source,(p,s)
    packages=[p for p in source if p.suffix.lower() in ('.zip','.pptx','.docx','.xlsx')]
    for p in packages:
        with ZipFile(p) as z:
            assert z.testzip() is None, p
            assert not any({'Old','..'}&set(Path(k).parts) or k.startswith('/') for k in z.namelist()), p
            for k in z.namelist():
                if k.startswith(('primary-habitat/','website/')) and not k.endswith('/'):
                    assert Path(k) in source and z.read(k)==Path(k).read_bytes(), (p,k)
            if 'SHA256SUMS' in z.namelist():
                for entry in z.read('SHA256SUMS').decode('utf-8-sig').splitlines():
                    assert sha256(z.read(entry[66:])).hexdigest()==entry[:64], (p,entry)
    base=Path('primary-habitat')
    entries=records(base/'handover/STEP-register.csv')
    assert len(entries)==10
    for r in entries:
        with ZipFile(base/r['Archive']) as z:
            assert sha256(z.read(r['Member'])).hexdigest()==r['SHA256'],r['Member']
    for guide,prefix in [('reinforce/P11-CFD.csv',base),('flow/Inputs.csv',root)]:
        for item in records(base/guide):
            name,n,h=item.values()
            p=prefix/name
            assert int(n)==p.stat().st_size and h==digest(p), p
    for r in records(base/'handover/Winter-check.csv'):
        assert int(r['panels'])==4256*2+(1530 if int(r['depth']) else 0)
        assert abs(float(r['pct'])-100*float(r['decPV'])/float(r['decLoad']))<0.0001
    print(f'{len(source)} public files, {len(listed)} indexed downloads, {len(packages)} archives and Office documents, {len(entries)} STEP files. Solver inputs and winter totals match.')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('dist',nargs='?',type=Path)
    audit(ap.parse_args().dist)

