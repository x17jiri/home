"""Refresh title blocks from complete saved SVG sheets, without CAD rendering.

Default: drawings below official/. --pdf PATH restricts to one drawing.
Only PDFs with an adjacent src/<same-stem>.svg title-block sheet are touched.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse,hashlib,json,shutil,subprocess,tempfile
import xml.etree.ElementTree as ET
from drawing_title_block import load_title_block,title_block_svg
from project_documents import WORK_DIR
from reorganize_project import _replace_title_block
ROOT=Path(__file__).resolve().parent
NS='{http://www.w3.org/2000/svg}'

def update(svg,settings,filename,*,generated_at=None):
    root=ET.fromstring(svg)
    blocks=root.findall('.//'+NS+'g[@class="drawing-title-block"]')
    if not blocks:return None
    if len(blocks)!=1:raise ValueError('Expected exactly one title block')
    old=blocks[0];texts=[e.text or '' for e in old.iter(NS+'text')]
    paper=texts[texts.index('FORMÁT:')+1];scale=texts[texts.index('MĚŘÍTKO:')+1]
    block=title_block_svg(settings,filename=filename,scale=scale,paper=paper,x=0,y=0,generated_at=generated_at)
    block=block.replace('<g ',f'<g xmlns="{NS[1:-1]}" ',1)
    block=block.replace('transform="translate(0, 0)"',f'transform="{old.get("transform")}"',1)
    result=_replace_title_block(svg,block)
    assert _replace_title_block(svg,'')==_replace_title_block(result,'')
    assert len(ET.fromstring(result).findall('.//'+NS+'g[@class="drawing-title-block"]'))==1
    return result

def refresh(pdf,settings,backup):
    source=pdf.parent/'src'/pdf.with_suffix('.svg').name
    if not source.is_file():return None
    original=source.read_text();stamp=datetime.now(ZoneInfo('Europe/Prague'))
    result=update(original,settings,pdf.name,generated_at=stamp)
    if result is None:return None
    for path in (source,pdf):
        target=backup/path.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():shutil.copy2(path,target)
    svg_temp=pdf_temp=None
    try:
        # Same directory as the saved sheet: preserve all relative image links.
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',suffix='.svg',prefix='.title-block-',dir=source.parent,delete=False) as f:
            svg_temp=Path(f.name);f.write(result)
        with tempfile.NamedTemporaryFile(suffix='.pdf',prefix='.title-block-',dir=pdf.parent,delete=False) as f:pdf_temp=Path(f.name)
        done=subprocess.run(['inkscape',str(svg_temp),f'--export-filename={pdf_temp}',
                             '--export-type=pdf','--export-area-page','--batch-process'],capture_output=True,text=True)
        if done.returncode or not pdf_temp.is_file() or pdf_temp.stat().st_size==0:
            raise RuntimeError(f'{pdf}: Inkscape failed: {done.stderr[-1500:]}')
        pdf_temp.replace(pdf);source.write_text(result)
    finally:
        for path in (svg_temp,pdf_temp):
            if path is not None:path.unlink(missing_ok=True)
    return dict(pdf=str(pdf.relative_to(ROOT)),generated_at=stamp.isoformat(timespec='seconds'),
                drawing_geometry_unchanged=True,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--pdf',type=Path)
    args=parser.parse_args();settings=load_title_block(ROOT/WORK_DIR/'ground.svg')
    if settings is None:raise ValueError('Missing project title-block configuration')
    backup=ROOT/'build/title_block_refresh'/datetime.now(ZoneInfo('Europe/Prague')).strftime('%Y%m%d-%H%M%S')
    pdfs=[args.pdf.resolve()] if args.pdf else sorted((ROOT/'official').rglob('*.pdf'))
    rows=[]
    for pdf in pdfs:
        row=refresh(pdf,settings,backup)
        if row:
            rows.append(row);print('Updated '+row['pdf'],flush=True)
    backup.mkdir(parents=True,exist_ok=True)
    (backup/'manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    print(f'Updated {len(rows)} drawing PDFs; original sheets/PDFs: {backup}',flush=True)

if __name__=='__main__':main()
