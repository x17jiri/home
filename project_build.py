"""Publish all drawing PDFs and render existing official Markdown reports.

This orchestrates publication; it does not rewrite report text or recalculate
structural/heating report contents. Individual calculation generators remain
explicit commands because they may replace manual Markdown edits.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
from importlib import import_module
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
from zoneinfo import ZoneInfo

from project_documents import DRAWINGS, PROJECT_DIR, report_pdf_path

ROOT = Path(__file__).resolve().parent
# These drawings live outside house2's original target registry. Order matters:
# fire plans use the three freshly generated architectural plans.
EXTRA_DRAWINGS = (
    ('cov_section', 'render', {}, 'IS01-D.2-01. Příčný řez osazením ČOV'),
    ('cov_profile', 'render', {}, 'IS01-D.2-02. Podélný profil kanalizace'),
    ('pbr_distances', 'main', {'write_reports': False}, 'D.3-03. Odstupové vzdálenosti – situace'),
    ('pbr_plans', 'generate', {}, 'D.3-04. Požární dispozice – půdorysy'),
)
# Preserve the formatting used by the report publishers, importing CSS only.
# Importing these modules does not invoke their calculation/publish functions.
REPORT_FORMATS = {
    'D.2.2-01. Základy – zatížení a předběžné posouzení': ('foundation_report', 'WEIGHT_TABLE_CSS', 20),
    'D.2.2-03. Krov – základní posouzení': ('roof_report', 'CSS', 17),
    'D.2.2-04. Věnec pod pozednicí – vodorovný ohyb': ('ring_beam_report', 'CSS', 16),
    'D.2.2-05. Překlady': ('lintel_report', 'CSS', 16),
}
REPORT_STYLES = {
    'D.1.1.1. Technická zpráva': '''
        body { line-height: 1.35; }
        h2 { font-size: 13pt; }
        table { break-inside: avoid; }
        th, td { padding: 1.3mm 2mm; }
    ''',
}

# Include lazy imports used by later drawing stages (notably DGN electricity
# routes), so a missing package cannot fail only after a lengthy IFC build.
DRAWING_DEPENDENCIES = {
    'ifcopenshell': 'ifcopenshell',
    'numpy': 'numpy',
    'shapely': 'shapely',
    'matplotlib': 'matplotlib',
    'scipy': 'scipy',
    'contourpy': 'contourpy',
    'PIL': 'Pillow',
    'lxml': 'lxml',
    'fitz': 'PyMuPDF',
    'pyproj': 'pyproj',
    'shapefile': 'pyshp',
    'ezdgn': 'ezdgn',
}


def check_drawing_dependencies(root=ROOT):
    failures = []
    for module, package in DRAWING_DEPENDENCIES.items():
        try:
            import_module(module)
        except (ImportError, OSError) as error:
            failures.append(f'{package}: {error}')
    if failures:
        command = shlex.join([sys.executable, '-m', 'pip', 'install',
                              '-r', str(Path(root) / 'requirements-all.txt')])
        raise RuntimeError('Drawing dependencies are missing or cannot load:\n  '
                           + '\n  '.join(failures)
                           + f'\nPython: {sys.executable}\nInstall with:\n  {command}')


def report_sources(project):
    """Only official deliverables, never root TODO/design notes or archives."""
    sources = sorted(Path(project).rglob('*.md'))
    outputs = {}
    for source in sources:
        output = report_pdf_path(source).resolve()
        if output in outputs:
            raise ValueError(f'Two Markdown sources target {output}: {outputs[output]} and {source}')
        outputs[output] = source
    return sources


def render_options(source):
    stem = Path(source).stem
    profile = REPORT_FORMATS.get(stem)
    if profile is None:
        css = REPORT_STYLES.get(stem)
        return dict(extra_css=css) if css else {}
    module, attribute, margin = profile
    return dict(margin=margin, extra_css=getattr(import_module(module), attribute))


def publish_reports(project):
    """Render editable text as-is; failures do not replace the previous PDF."""
    from pdf_utils import markdown_to_pdf
    successes, errors = [], []
    for source in report_sources(project):
        before = hashlib.sha256(source.read_bytes()).hexdigest()
        try:
            output = report_pdf_path(source)
            print(f'[reports] {source}', flush=True)
            markdown_to_pdf(source, output, **render_options(source))
            if hashlib.sha256(source.read_bytes()).hexdigest() != before:
                raise RuntimeError('Report export changed the Markdown source')
            successes.append(str(output))
        except Exception as error:
            errors.append(f'{source}: {error}')
            print(f'[reports] FAILED: {errors[-1]}', file=sys.stderr, flush=True)
    return successes, errors


def publish_extra_drawings():
    successes, errors = [], []
    for module, function, options, label in EXTRA_DRAWINGS:
        try:
            print(f'[drawings] {label}', flush=True)
            getattr(import_module(module), function)(**options)
            successes.append(label)
        except Exception as error:
            errors.append(f'{label}: {error}')
            print(f'[drawings] FAILED: {errors[-1]}', file=sys.stderr, flush=True)
    return successes, errors


def describe(project, *, drawings=True):
    sources = report_sources(project)
    if drawings:
        print(f'{len(DRAWINGS) + len(EXTRA_DRAWINGS)} drawings:')
        for drawing in DRAWINGS.values():
            print(f'  {drawing.key}: {drawing.filename}')
        for _, _, _, label in EXTRA_DRAWINGS:
            print(f'  {label}.pdf')
    print(f'{len(sources)} Markdown reports:')
    for source in sources:
        print(f'  {source} -> {report_pdf_path(source)}')
    print('Reports are rendered from existing Markdown; text and calculation results are not regenerated.')
    return sources


def run(*, drawings=True, dry_run=False, root=ROOT):
    root = Path(root).resolve()
    project = root / PROJECT_DIR
    sources = describe(project, drawings=drawings)
    if dry_run:
        return 0
    # Fail before any long CAD rendering if later publication stages lack dependencies.
    if drawings:
        check_drawing_dependencies(root)
    if sources:
        from pdf_utils import _load_pdf_libraries
        _load_pdf_libraries()
    if drawings and shutil.which('inkscape') is None:
        raise FileNotFoundError('Inkscape is required to export drawing PDFs')
    before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    errors = []
    manifest = dict(started_at=datetime.now(ZoneInfo('Europe/Prague')).isoformat(timespec='seconds'),
                    drawing_keys=[], extra_drawings=[], report_pdfs=[], report_sources_unchanged=False)
    if drawings:
        command = [sys.executable, str(root/'house2.py'), *DRAWINGS]
        print('[all] Regenerating IFC and model drawings in one house2 invocation.', flush=True)
        # A failed model build invalidates the dependent drawing stages.
        subprocess.run(command, cwd=root, check=True)
        manifest['drawing_keys'] = list(DRAWINGS)
        manifest['extra_drawings'], drawing_errors = publish_extra_drawings()
        errors.extend(drawing_errors)
    manifest['report_pdfs'], report_errors = publish_reports(project)
    errors.extend(report_errors)
    changed = [p for p, digest in before.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest() != digest]
    if changed:
        errors.append('Markdown sources changed unexpectedly: ' + ', '.join(changed))
    manifest['report_sources_unchanged'] = not changed
    manifest['finished_at'] = datetime.now(ZoneInfo('Europe/Prague')).isoformat(timespec='seconds')
    manifest['errors'] = errors
    destination = root/'build/house2' / ('all-publication.json' if drawings else 'report-publication.json')
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    print(f'Published {len(manifest["drawing_keys"])+len(manifest["extra_drawings"])} drawings and '
          f'{len(manifest["report_pdfs"])} reports; {len(errors)} errors.', flush=True)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
    return 1 if errors else 0


def dispatch(arguments):
    parser = argparse.ArgumentParser(prog=f'house2.py {arguments[0]}', description=__doc__)
    parser.add_argument('--dry-run', action='store_true', help='List outputs without building the model or changing files')
    args = parser.parse_args(arguments[1:])
    try:
        return run(drawings=arguments[0] != 'reports', dry_run=args.dry_run)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f'Publication failed: {error}', file=sys.stderr)
        return 1
