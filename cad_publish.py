"""Publish licensed CAD sheets beside issued SVGs, keeping work files in build/."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


def issued_drawings(project):
    """Exclude logos and illustrations embedded in Markdown reports."""
    return sorted(p for p in Path(project).rglob('*.svg')
                  if p.parent.name=='src' and
                  (p.parent.parent/(p.stem+'.pdf')).is_file())


def atomic_copy(source,destination):
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent,prefix='.cad-',delete=False) as file:
        temporary=Path(file.name)
    try:
        shutil.copyfile(source,temporary)
        shutil.copymode(source,temporary)
        os.replace(temporary,destination)
    finally:
        temporary.unlink(missing_ok=True)


def publish_one(source,project,work,qcad,signature):
    relative=source.relative_to(project)
    # QCAD-generated image references can be truncated when staging paths
    # contain repeated long Czech document titles. Keep work paths short;
    # the published drawing still has the full official document filename.
    directory=work/'drawings'/hashlib.sha256(str(relative).encode()).hexdigest()[:16]
    output=directory/'sheet.dwg'
    directory.mkdir(parents=True,exist_ok=True)
    log=directory/'conversion.log'
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    record={'source':str(relative),'source_sha256':digest,'pipeline_sha256':signature,
            'output':str(source.with_suffix('.dwg')),'log':str(log)}
    try:
        with log.open('w') as stream:
            subprocess.run([sys.executable,str(Path(__file__).with_name('cad_export.py')),
                            str(source),str(output),'--no-model','--qcad',str(qcad)],
                           stdout=stream,stderr=subprocess.STDOUT,check=True)
        import ezdxf
        stats=json.loads(output.with_suffix('.export.json').read_text())
        dxf=ezdxf.readfile(output.with_suffix('.cad.dxf'))
        from cad_dxf import page_background_handles
        svg_root=ET.parse(source).getroot()
        viewbox=[float(v) for v in svg_root.get('viewBox','').replace(',',' ').split()]
        if len(viewbox)==4 and page_background_handles(dxf,viewbox,stats.get('sheet',{}).get('scale') or 1.):
            raise ValueError('CAD export still contains a sheet-sized background fill')
        audit=dxf.audit()
        if audit.errors:raise ValueError(f'DXF audit has {len(audit.errors)} errors')
        if output.read_bytes()[:6] not in (b'AC1024',b'AC1027',b'AC1032'):
            raise ValueError('QCAD output has no supported DWG signature')
        if hashlib.sha256(source.read_bytes()).hexdigest()!=digest:
            raise ValueError('Source SVG changed during export; retry this drawing')
        for name in stats['cad_colours'].get('image_assets',[]):
            asset=Path(name)
            if asset.is_absolute() or '..' in asset.parts:raise ValueError('Nonportable CAD image asset')
            atomic_copy(directory/asset,source.parent/asset)
        atomic_copy(output,source.with_suffix('.dwg'))
        record.update(status='published',scale=stats.get('sheet',{}).get('scale'),
                      native_dimensions=stats.get('sheet',{}).get('native_dimensions',0),
                      units='real millimetres' if stats.get('sheet',{}).get('scale') else 'paper millimetres',
                      audit_errors=0,source_unchanged=True)
    except Exception as error:
        record.update(status='failed',error=str(error))
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',nargs='?',type=Path,default=Path('official'))
    parser.add_argument('--qcad',type=Path,default=Path.home()/'sw/qcad-27.1.0-pro-linux-qt6-x86_64')
    parser.add_argument('--work',type=Path,default=Path('build/cad-publication'))
    parser.add_argument('--jobs',type=int,default=3)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--force',action='store_true')
    parser.add_argument('--retry-failed',action='store_true',help='Keep already published, unchanged drawings when retrying export failures')
    args=parser.parse_args()
    if args.jobs<1:parser.error('--jobs must be positive')
    project=args.project.resolve();work=args.work.resolve();qcad=args.qcad.expanduser().resolve()
    sources=issued_drawings(project)
    if args.dry_run:
        for source in sources:print(source.with_suffix('.dwg').relative_to(project))
        print(f'{len(sources)} issued drawings')
        return
    if not (qcad/'svg2dwg').is_file():parser.error('QCAD installation is missing svg2dwg')
    work.mkdir(parents=True,exist_ok=True)
    manifest_path=work/'manifest.json'
    old=json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    signature=hashlib.sha256(b''.join(Path(__file__).with_name(name).read_bytes()
                                   for name in ('cad_export.py','cad_dxf.py','cad_publish.py'))).hexdigest()
    records={};pending=[]
    for source in sources:
        key=str(source.relative_to(project));previous=old.get(key,{})
        unchanged=(previous.get('source_sha256')==hashlib.sha256(source.read_bytes()).hexdigest())
        if (not args.force and previous.get('status')=='published' and unchanged and
                source.with_suffix('.dwg').exists() and
                (args.retry_failed or previous.get('pipeline_sha256')==signature)):
            records[key]=previous
        else:pending.append(source)
    print(f'{len(sources)} drawings: {len(records)} current, {len(pending)} to export',flush=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        futures={executor.submit(publish_one,s,project,work,qcad,signature):s for s in pending}
        for future in as_completed(futures):
            record=future.result();records[record['source']]=record
            manifest_path.write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n')
            print(f"{record['status']}: {record['source']}"+
                  (f" ({record['error']})" if record['status']=='failed' else ''),flush=True)
    failed=sum(r['status']=='failed' for r in records.values())
    print(f'{len(records)-failed}/{len(sources)} published; {failed} failed. Manifest: {manifest_path}',flush=True)
    if failed:raise SystemExit(1)


if __name__=='__main__':main()
