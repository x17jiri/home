"""A shared, physical-size title block for exported project drawing PDFs."""

from __future__ import annotations

from collections.abc import Mapping
import base64
from datetime import datetime
from html import escape
import json
from pathlib import Path
import re
from textwrap import wrap
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo


TITLE_BLOCK_WIDTH = 85.0
TITLE_BLOCK_HEIGHT = 64.0
TITLE_BLOCK_GAP = 2.0
TITLE_BLOCK_EDGE = 5.0
TITLE_BLOCK_CONFIG = "title_block.json"


def load_title_block(svg_path: Path) -> dict[str, str] | None:
    """Opt a project's drawings in through a config beside their source SVGs."""
    path = svg_path.parent / TITLE_BLOCK_CONFIG
    if not path.exists():
        from project_documents import WORK_DIR, TITLE_BLOCK_PATH
        root = Path(__file__).resolve().parent
        if svg_path.parent.resolve() == (root / WORK_DIR).resolve():
            path = root / TITLE_BLOCK_PATH
    if not path.exists():
        return None
    settings = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(settings, dict) or any(
        key not in {"author", "chief_engineer", "responsible_designer", "investor", "project", "stage", "date", "logo"}
        or not isinstance(value, str) for key, value in settings.items()
    ):
        raise ValueError(f"{path}: use text fields author, chief_engineer, responsible_designer, investor, project, stage, optional date and logo")
    if settings.get("logo"):
        logo = Path(settings["logo"])
        settings["logo"] = str((path.parent / logo).resolve())
    return settings


def drawing_scale(svg: str) -> str:
    """Read scales from final drawing headers, including composed sheets."""
    scales = []
    for element in ET.fromstring(svg).iter():
        if "drawing-title" not in element.get("class", "").split():
            continue
        match = re.search(r"(\d+\s*:\s*\d+)\s*$", "".join(element.itertext()))
        if match:
            scale = re.sub(r"\s+", "", match[1])
            if scale not in scales:
                scales.append(scale)
    return ", ".join(scales) or "—"


def title_block_svg(settings: Mapping[str, str], *, filename: str, scale: str,
                    paper: str, x: float, y: float,
                    generated_at: datetime | None = None) -> str:
    """Render a Czech title block in mm; all text remains selectable."""
    match = re.fullmatch(r"([A-Za-z][A-Za-z0-9.-]*\d)\.\s+(.+)", Path(filename).stem)
    number, title = match.groups() if match else ("—", Path(filename).stem)
    parts = [
        f'<g class="drawing-title-block" transform="translate({x:g}, {y:g})" '
        f'data-width="{TITLE_BLOCK_WIDTH:g}" data-height="{TITLE_BLOCK_HEIGHT:g}">',
        '<rect x="0" y="0" width="85" height="64" style="fill:white;stroke:none"/>',
        '<rect x="0" y="6" width="85" height="58" '
        'style="fill:white;stroke:black;stroke-width:.35"/>',
        '<path d="M0 11H55 M0 16H55 M0 21H55 M0 26H55 M55 6V36 '
        'M0 36H85 M55 36V64 M55 43H85 M55 50H85 M55 57H85" '
        'style="fill:none;stroke:black;stroke-width:.18"/>',
        '<g class="title-block-logo" data-x="55" data-y="6" data-width="30" data-height="30"/>',
    ]
    if settings.get("logo"):
        logo = Path(settings["logo"])
        mime = {".svg": "image/svg+xml", ".png": "image/png",
                ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}.get(logo.suffix.lower())
        if mime is None:
            raise ValueError(f"Unsupported title-block logo type: {logo.suffix}")
        encoded = base64.b64encode(logo.read_bytes()).decode("ascii")
        parts[-1] = (
            '<g class="title-block-logo" data-x="55" data-y="6" data-width="30" data-height="30">'
            '<image xmlns:xlink="http://www.w3.org/1999/xlink" x="57" y="8" '
            'width="26" height="26" preserveAspectRatio="xMidYMid meet" '
            f'xlink:href="data:{mime};base64,{encoded}"/></g>'
        )
    generated_at = generated_at or datetime.now(ZoneInfo("Europe/Prague"))
    if generated_at.tzinfo is None:
        raise ValueError("The drawing generation time must include a timezone")
    generated_at = generated_at.astimezone(ZoneInfo("Europe/Prague"))

    def text(x, y, value, size=2.5, *, bold=False, anchor="start"):
        parts.append(
            f'<text x="{x:g}" y="{y:g}" style="font-family:DejaVu Sans,sans-serif;'
            f'font-size:{size:g}px;font-weight:{"bold" if bold else "normal"};'
            f'text-anchor:{anchor};fill:black;stroke:none">{escape(value)}</text>'
        )

    text(42.5, 4.6, settings.get("stage", ""), 4.5, bold=True, anchor="middle")
    for y, label, field in (
        (9.4, "AUTOR NÁVRHU:", "author"),
        (14.4, "HL. ING. PROJEKTU:", "chief_engineer"),
        (19.4, "ZOD. PROJEKTANT:", "responsible_designer"),
        (24.4, "INVESTOR:", "investor"),
    ):
        text(2, y, label, 1.7, bold=True)
        text(25, y, settings.get(field, ""), 2.7)
    text(2, 29, "AKCE:", 1.7)
    text(2, 34, settings.get("project", ""), 3.8, bold=True)
    text(2, 39, "VÝKRES:", 1.7)
    for index, line in enumerate(wrap(title, width=27, max_lines=5, placeholder="…")):
        text(2, 44+4*index, line, 3, bold=True)
    for row, label, value in (
        (0, "DATUM:", settings.get("date") or generated_at.strftime("%m/%Y")),
        (1, "FORMÁT:", paper),
        (2, "MĚŘÍTKO:", scale),
        (3, "Č. VÝKRESU:", number),
    ):
        text(57, 38.5+7*row, label, 1.6)
        text(57, 41.9+7*row, value, 3 if row == 3 else 2.5, bold=row == 3)
    parts.append(
        '<text class="drawing-generation-time" x="0" y="0" '
        'transform="translate(86.5, 35) rotate(-90)" '
        f'data-generated-at="{generated_at.isoformat(timespec="seconds")}" '
        'style="font-family:DejaVu Sans,sans-serif;font-size:1.3px;'
        'font-weight:normal;text-anchor:middle;fill:black;stroke:none">'
        f'{generated_at.strftime("%d.%m.%Y %H:%M:%S")}</text>'
    )
    parts.append("</g>")
    return "".join(parts)
