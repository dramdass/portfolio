#!/usr/bin/env python3
"""Deterministic editorial SVG renderer for dramdass/portfolio diagrams and charts.

Reads JSON specs from diagrams/specs/*.json and writes self-contained,
explicit-dimension editorial SVGs to diagrams/<slug>.svg.

Supported spec kinds:
  - diagram         : orthogonal swimlane & node architecture schematic
  - timeline        : scaled Gantt / chronology swimlane timeline
  - stack           : layered architectural strata with optional side columns
  - waterfall       : serial latency budget against a vertical cutoff wall
  - capacity-chart  : horizontal capacity bars with target threshold & unit cost
  - cold-start-chart: stacked cold breakdown vs checkpoint restores & delta box
  - xy-curve        : XY scaling / Pareto frontier curve with annotated points
  - log-bar         : log-scale cost comparison ladder with ratio callout
  - scatter-panels  : 2-panel accuracy vs log-cost scatter with delta vectors
  - eval-panels     : 2-panel stage pass matrix and timeout replay comparison
  - heatmap-bars    : 2-panel 2x2 interaction heatmap and upgrade comparison

Usage:
    python3 scripts/render_diagrams.py           # render all specs
    python3 scripts/render_diagrams.py --check   # fail if any SVG differs
"""
from __future__ import annotations

import argparse
import errno
import html
import json
import math
import os
from pathlib import Path
import stat
import sys
import tempfile

MAX_FILE_BYTES = 2 * 1024 * 1024

ROOT = Path(__file__).resolve().parents[1]
SPECS_DIR = ROOT / 'diagrams' / 'specs'
OUT_DIR = ROOT / 'diagrams'

SANS = '-apple-system, BlinkMacSystemFont, &quot;Segoe UI&quot;, &quot;Helvetica Neue&quot;, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'

# Restrained technical-monograph palette aligned with dramdass.com.
PALETTE = {
    'page': '#faf9f6',
    'card': '#ffffff',
    'stone': '#f3f0e8',
    'surface': '#f4f2ec',
    'ink': '#171614',
    'quiet': '#524e47',
    'subtle': '#6d675e',
    'line': '#e2ddd2',
    'line_strong': '#c8c1b4',
    'accent': '#b0461e',
    'accent_tint': '#fdf6f3',
    'teal': '#1f5951',
    'teal_tint': '#f2f7f6',
    'ochre': '#8f6b29',
    'ochre_tint': '#fbf8f1',
    'edge': '#524e47',
    'bar_muted': '#a39d92',
    'bar_mid': '#635e56',
}

NODE_STYLES = {
    'input': {
        'fill': PALETTE['stone'],
        'stroke': '#b5aea0',
        'stroke_w': '1.1',
        'title': PALETTE['ink'],
        'detail': '#4c4841',
    },
    'process': {
        'fill': PALETTE['card'],
        'stroke': PALETTE['line_strong'],
        'stroke_w': '1.1',
        'title': PALETTE['ink'],
        'detail': PALETTE['quiet'],
    },
    'check': {
        'fill': PALETTE['ochre_tint'],
        'stroke': PALETTE['ochre'],
        'stroke_w': '1.25',
        'title': PALETTE['ink'],
        'detail': '#5c461f',
    },
    'boundary': {
        'fill': PALETTE['accent_tint'],
        'stroke': PALETTE['accent'],
        'stroke_w': '1.45',
        'title': PALETTE['ink'],
        'detail': '#753117',
    },
    'output': {
        'fill': PALETTE['teal_tint'],
        'stroke': PALETTE['teal'],
        'stroke_w': '1.35',
        'title': PALETTE['ink'],
        'detail': '#1c4741',
    },
}

ZONE_STYLES = {
    'surface': {'fill': '#f5f2eb', 'stroke': '#d5cec0', 'label': PALETTE['subtle']},
    'slate': {'fill': '#f5f2eb', 'stroke': '#d5cec0', 'label': PALETTE['subtle']},
    'ochre': {'fill': '#f7f4ec', 'stroke': '#d8ceba', 'label': '#6e572b'},
    'teal': {'fill': '#f3f7f6', 'stroke': '#c4d8d3', 'label': PALETTE['teal']},
    'accent': {'fill': '#faf4f1', 'stroke': '#e1c5b9', 'label': PALETTE['accent']},
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def approx_text_width(text: str, font_size: float, mono: bool = False) -> float:
    factor = 0.62 if mono else 0.56
    return max(20.0, len(text) * font_size * factor)


def anchor_point(node: dict, side: str, offset: float = 0.0) -> tuple[float, float]:
    x, y, w, h = node['x'], node['y'], node['w'], node['h']
    if side == 't':
        return (x + w / 2 + offset, y)
    if side == 'b':
        return (x + w / 2 + offset, y + h)
    if side == 'l':
        return (x, y + h / 2 + offset)
    if side == 'r':
        return (x + w, y + h / 2 + offset)
    raise ValueError(f'Unknown anchor side: {side!r}')


def default_sides(src: dict, dst: dict) -> tuple[str, str]:
    sx, sy = src['x'] + src['w'] / 2, src['y'] + src['h'] / 2
    dx, dy = dst['x'] + dst['w'] / 2, dst['y'] + dst['h'] / 2
    adx, ady = abs(dx - sx), abs(dy - sy)
    if ady >= adx * 0.65:
        return ('b', 't') if dy >= sy else ('t', 'b')
    return ('r', 'l') if dx >= sx else ('l', 'r')


def rounded_polyline_path(points: list[tuple[float, float]], radius: float = 5.0) -> str:
    if len(points) < 2:
        return ''
    if len(points) == 2:
        (x0, y0), (x1, y1) = points
        return f'M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}'
    parts = [f'M{points[0][0]:.1f} {points[0][1]:.1f}']
    for idx in range(1, len(points) - 1):
        p0, p1, p2 = points[idx - 1], points[idx], points[idx + 1]
        v1x, v1y = p0[0] - p1[0], p0[1] - p1[1]
        v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
        l1 = (v1x * v1x + v1y * v1y) ** 0.5
        l2 = (v2x * v2x + v2y * v2y) ** 0.5
        if l1 < 1e-3 or l2 < 1e-3:
            parts.append(f'L{p1[0]:.1f} {p1[1]:.1f}')
            continue
        r = min(radius, l1 / 2.2, l2 / 2.2)
        ax, ay = p1[0] + v1x / l1 * r, p1[1] + v1y / l1 * r
        bx, by = p1[0] + v2x / l2 * r, p1[1] + v2y / l2 * r
        parts.append(f'L{ax:.1f} {ay:.1f}Q{p1[0]:.1f} {p1[1]:.1f} {bx:.1f} {by:.1f}')
    parts.append(f'L{points[-1][0]:.1f} {points[-1][1]:.1f}')
    return ''.join(parts)


def auto_orthogonal_points(
    p0: tuple[float, float], s0: str, p1: tuple[float, float], s1: str
) -> list[tuple[float, float]]:
    x0, y0 = p0
    x1, y1 = p1
    if abs(x0 - x1) < 1.5 or abs(y0 - y1) < 1.5:
        return [p0, p1]
    if s0 in ('t', 'b') and s1 in ('t', 'b'):
        ym = (y0 + y1) / 2
        return [p0, (x0, ym), (x1, ym), p1]
    if s0 in ('l', 'r') and s1 in ('l', 'r'):
        xm = (x0 + x1) / 2
        return [p0, (xm, y0), (xm, y1), p1]
    if s0 in ('t', 'b') and s1 in ('l', 'r'):
        return [p0, (x0, y1), p1]
    return [p0, (x1, y0), p1]


def svg_header(width: int, height: int, title: str, desc: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'  <title id="title">{esc(title)}</title>',
        f'  <desc id="desc">{esc(desc)}</desc>',
        '  <defs>',
        '    <marker id="arrow" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">',
        f'      <path d="M1 1.5L9 5L1 8.5Z" fill="{PALETTE["edge"]}"/>',
        '    </marker>',
        '    <marker id="arrow-accent" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">',
        f'      <path d="M1 1.5L9 5L1 8.5Z" fill="{PALETTE["accent"]}"/>',
        '    </marker>',
        '    <marker id="arrow-teal" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">',
        f'      <path d="M1 1.5L9 5L1 8.5Z" fill="{PALETTE["teal"]}"/>',
        '    </marker>',
        '    <marker id="arrow-ochre" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">',
        f'      <path d="M1 1.5L9 5L1 8.5Z" fill="{PALETTE["ochre"]}"/>',
        '    </marker>',
        '  </defs>',
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="3" '
        f'fill="{PALETTE["page"]}" stroke="{PALETTE["line"]}" stroke-width="1"/>',
    ]


def render_diagram_header(out: list[str], width: int, spec: dict) -> None:
    kicker = spec['kicker']
    title = spec['title']
    out.append(
        f'  <text x="32" y="30" font-family="{MONO}" font-size="10" font-weight="600" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">{esc(kicker.upper())}</text>'
    )
    out.append(
        f'  <text x="32" y="56" font-family="{SANS}" font-size="19.5" font-weight="650" '
        f'letter-spacing="-0.3" fill="{PALETTE["ink"]}">{esc(title)}</text>'
    )
    subtitle = spec.get('subtitle')
    if subtitle:
        out.append(
            f'  <text x="32" y="76" font-family="{SANS}" font-size="12.2" '
            f'fill="{PALETTE["quiet"]}">{esc(subtitle)}</text>'
        )
        rule_y = 91
    else:
        rule_y = 72
    out.append(
        f'  <line x1="32" y1="{rule_y}" x2="{width - 32}" y2="{rule_y}" '
        f'stroke="{PALETTE["line"]}" stroke-width="1"/>'
    )


def render_footer_bar(out: list[str], width: int, height: int, spec: dict) -> None:
    footer = spec.get('footer')
    legend = spec.get('legend')
    if not footer and not legend:
        return
    fy = height - 21
    out.append(
        f'  <line x1="32" y1="{fy - 16}" x2="{width - 32}" y2="{fy - 16}" '
        f'stroke="{PALETTE["line"]}" stroke-width="1"/>'
    )
    if legend:
        cx = 32.0
        for item in legend:
            tone = item.get('tone', 'process')
            if tone == 'dashed':
                out.append(
                    f'  <line x1="{cx:.1f}" y1="{fy - 3.5}" x2="{cx + 18:.1f}" y2="{fy - 3.5}" '
                    f'stroke="{PALETTE["edge"]}" stroke-width="1.35" stroke-dasharray="4 3"/>'
                )
                cx += 23
            else:
                st = NODE_STYLES.get(tone, NODE_STYLES['process'])
                out.append(
                    f'  <rect x="{cx:.1f}" y="{fy - 9.5}" width="10" height="10" rx="2" '
                    f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.2"/>'
                )
                cx += 15
            label = item['label']
            out.append(
                f'  <text x="{cx:.1f}" y="{fy}" font-family="{MONO}" font-size="9.8" '
                f'fill="{PALETTE["quiet"]}">{esc(label)}</text>'
            )
            cx += approx_text_width(label, 9.8, mono=True) + 18
        if footer:
            out.append(
                f'  <text x="{width - 32}" y="{fy}" text-anchor="end" font-family="{SANS}" '
                f'font-size="10.8" fill="{PALETTE["subtle"]}">{esc(footer)}</text>'
            )
    elif footer:
        out.append(
            f'  <text x="32" y="{fy}" font-family="{SANS}" font-size="11" '
            f'fill="{PALETTE["subtle"]}">{esc(footer)}</text>'
        )


def _label_bg(lx: float, ly: float, zones: list[dict]) -> str:
    for z in zones:
        if z['x'] <= lx <= z['x'] + z['w'] and z['y'] <= ly <= z['y'] + z['h']:
            zs = ZONE_STYLES.get(z.get('tone', 'surface'), ZONE_STYLES['surface'])
            return zs['fill']
    return PALETTE['page']


def _tone_color(tone: str) -> tuple[str, str]:
    if tone == 'accent':
        return PALETTE['accent'], 'arrow-accent'
    if tone == 'teal':
        return PALETTE['teal'], 'arrow-teal'
    if tone == 'ochre':
        return PALETTE['ochre'], 'arrow-ochre'
    return PALETTE['edge'], 'arrow'


def render_diagram(spec: dict) -> str:
    width = int(spec['width'])
    height = int(spec['height'])
    out = svg_header(width, height, spec['title'], spec['desc'])
    render_diagram_header(out, width, spec)

    zones = spec.get('zones', [])
    for z in zones:
        zs = ZONE_STYLES.get(z.get('tone', 'surface'), ZONE_STYLES['surface'])
        dash = ' stroke-dasharray="4 3"' if z.get('dashed', True) else ''
        out.append(
            f'  <rect x="{z["x"]}" y="{z["y"]}" width="{z["w"]}" height="{z["h"]}" rx="3.5" '
            f'fill="{zs["fill"]}" stroke="{zs["stroke"]}" stroke-width="1"{dash}/>'
        )
        out.append(
            f'  <text x="{z["x"] + 12}" y="{z["y"] + 19}" font-family="{MONO}" font-size="9.2" '
            f'font-weight="650" letter-spacing="0.75" fill="{zs["label"]}">{esc(z["label"].upper())}</text>'
        )

    nodes_by_id: dict[str, dict] = {}
    for n in spec['nodes']:
        nid = n['id']
        if nid in nodes_by_id:
            raise ValueError(f'Duplicate node id: {nid!r}')
        nodes_by_id[nid] = n

    edge_labels: list[str] = []
    for edge in spec.get('edges', []):
        src = nodes_by_id[edge['from']]
        dst = nodes_by_id[edge['to']]
        def_s0, def_s1 = default_sides(src, dst)
        s0 = edge.get('fromSide', def_s0)
        s1 = edge.get('toSide', def_s1)
        p0 = anchor_point(src, s0, float(edge.get('fromOffset', 0)))
        p1 = anchor_point(dst, s1, float(edge.get('toOffset', 0)))
        curve = edge.get('curve')
        if curve:
            # Smooth quadratic/cubic bezier curve through control point(s).
            if len(curve) == 1:
                cx0, cy0 = float(curve[0][0]), float(curve[0][1])
                d = f'M{p0[0]:.1f} {p0[1]:.1f}Q{cx0:.1f} {cy0:.1f} {p1[0]:.1f} {p1[1]:.1f}'
                pts = [p0, (cx0, cy0), p1]
            else:
                c1, c2 = curve[0], curve[1]
                d = (
                    f'M{p0[0]:.1f} {p0[1]:.1f}C{float(c1[0]):.1f} {float(c1[1]):.1f} '
                    f'{float(c2[0]):.1f} {float(c2[1]):.1f} {p1[0]:.1f} {p1[1]:.1f}'
                )
                pts = [p0, (float(c1[0]), float(c1[1])), (float(c2[0]), float(c2[1])), p1]
        else:
            via = edge.get('via')
            if via:
                pts = [p0, *[(float(vx), float(vy)) for vx, vy in via], p1]
            else:
                pts = auto_orthogonal_points(p0, s0, p1, s1)
            d = rounded_polyline_path(pts)
        tone = edge.get('tone', 'default')
        stroke, marker = _tone_color(tone)
        dash = ' stroke-dasharray="4 3.5"' if edge.get('dashed') else ''
        out.append(
            f'  <path d="{d}" fill="none" stroke="{stroke}" stroke-width="1.35" '
            f'stroke-linecap="round" stroke-linejoin="round"{dash} marker-end="url(#{marker})"/>'
        )
        label = edge.get('label')
        if label:
            if 'labelPos' in edge:
                lx, ly = float(edge['labelPos'][0]), float(edge['labelPos'][1])
            else:
                best_seg = max(
                    range(len(pts) - 1),
                    key=lambda i: (pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2,
                )
                lx = (pts[best_seg][0] + pts[best_seg + 1][0]) / 2
                ly = (pts[best_seg][1] + pts[best_seg + 1][1]) / 2
            pw = approx_text_width(label, 9.5, mono=True) + 10
            ph = 15
            bg = _label_bg(lx, ly, zones)
            lbl_fill = stroke if tone != 'default' else PALETTE['quiet']
            edge_labels.append(
                f'  <rect x="{lx - pw / 2:.1f}" y="{ly - ph / 2:.1f}" width="{pw:.1f}" height="{ph}" rx="2" '
                f'fill="{bg}"/>'
            )
            edge_labels.append(
                f'  <text x="{lx:.1f}" y="{ly + 3.2:.1f}" text-anchor="middle" font-family="{MONO}" '
                f'font-size="9.5" font-weight="600" fill="{lbl_fill}">{esc(label)}</text>'
            )

    for n in spec['nodes']:
        st = NODE_STYLES.get(n.get('tone', 'process'), NODE_STYLES['process'])
        x, y, w, h = n['x'], n['y'], n['w'], n['h']
        rx = n.get('rx', 3.5)
        out.append(
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{st["stroke_w"]}"/>'
        )
        title = n['title']
        lines = n.get('lines', [])
        title_size = float(n.get('titleSize', 13.2))
        line_size = float(n.get('lineSize', 11.2))
        line_gap = 15.2
        block_h = title_size + (len(lines) * line_gap)
        first_y = y + (h - block_h) / 2 + title_size * 0.82
        tx = x + w / 2
        out.append(
            f'  <text x="{tx:.1f}" y="{first_y:.1f}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="{title_size:g}" font-weight="600" fill="{st["title"]}">{esc(title)}</text>'
        )
        for idx, line in enumerate(lines):
            ly = first_y + (idx + 1) * line_gap + 1.4
            out.append(
                f'  <text x="{tx:.1f}" y="{ly:.1f}" text-anchor="middle" font-family="{SANS}" '
                f'font-size="{line_size:g}" fill="{st["detail"]}">{esc(line)}</text>'
            )

    out.extend(edge_labels)
    render_footer_bar(out, width, height, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_timeline(spec: dict) -> str:
    """Render a scaled horizontal Gantt/chronology swimlane timeline."""
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    x0 = float(spec.get('axisLeft', 188))
    x1 = float(spec.get('axisRight', w - 36))
    t_min = float(spec['minYear'])
    t_max = float(spec['maxYear'])
    scale = (x1 - x0) / (t_max - t_min)

    def tx(yr: float) -> float:
        return x0 + (yr - t_min) * scale

    axis_y = 114.0
    tracks = spec['tracks']
    total_track_h = sum(float(tr.get('height', 64)) for tr in tracks)
    grid_bottom = axis_y + 12 + total_track_h

    for yr in spec['ticks']:
        gx = tx(float(yr))
        out.append(
            f'  <line x1="{gx:.1f}" y1="{axis_y + 6:.1f}" x2="{gx:.1f}" y2="{grid_bottom:.1f}" '
            f'stroke="{PALETTE["line"]}" stroke-width="1"/>'
        )
        out.append(
            f'  <text x="{gx:.1f}" y="{axis_y:.1f}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="10.2" font-weight="600" fill="{PALETTE["subtle"]}">{esc(str(yr))}</text>'
        )

    cur_y = axis_y + 14
    for idx, tr in enumerate(tracks):
        th = float(tr.get('height', 64))
        if idx % 2 == 0:
            out.append(
                f'  <rect x="32" y="{cur_y:.1f}" width="{w - 64}" height="{th:.1f}" rx="2" '
                f'fill="{PALETTE["surface"]}" opacity="0.7"/>'
            )
        out.append(
            f'  <text x="42" y="{cur_y + th / 2 - 4:.1f}" font-family="{SANS}" font-size="12.2" '
            f'font-weight="650" fill="{PALETTE["ink"]}">{esc(tr["label"])}</text>'
        )
        if tr.get('sublabel'):
            out.append(
                f'  <text x="42" y="{cur_y + th / 2 + 12:.1f}" font-family="{MONO}" font-size="9.5" '
                f'fill="{PALETTE["subtle"]}">{esc(tr["sublabel"])}</text>'
            )
        for item in tr['items']:
            bx0 = tx(float(item['start']))
            bx1 = tx(float(item['end']))
            bw = max(24.0, bx1 - bx0)
            row_offset = float(item.get('yOffset', 10))
            bh = float(item.get('h', th - 20))
            by = cur_y + row_offset
            st = NODE_STYLES.get(item.get('tone', 'process'), NODE_STYLES['process'])
            dash = ' stroke-dasharray="4 3"' if item.get('dashed') else ''
            out.append(
                f'  <rect x="{bx0:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" '
                f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{st["stroke_w"]}"{dash}/>'
            )
            detail = item.get('detail', '')
            if item.get('labelLeft'):
                out.append(
                    f'  <text x="{bx0 - 8:.1f}" y="{by + bh / 2 + 4:.1f}" text-anchor="end" font-family="{SANS}" '
                    f'font-size="10.8" font-weight="600" fill="{st["detail"]}">{esc(item["title"])}</text>'
                )
            elif item.get('labelRight'):
                out.append(
                    f'  <text x="{bx1 + 8:.1f}" y="{by + bh / 2 + 4:.1f}" font-family="{SANS}" '
                    f'font-size="10.8" font-weight="600" fill="{st["detail"]}">{esc(item["title"])}</text>'
                )
            elif detail:
                t_size = float(item.get('titleSize', 11.4))
                out.append(
                    f'  <text x="{bx0 + 7:.1f}" y="{by + bh / 2 - 2.5:.1f}" font-family="{SANS}" '
                    f'font-size="{t_size:g}" font-weight="650" fill="{st["title"]}">{esc(item["title"])}</text>'
                )
                out.append(
                    f'  <text x="{bx0 + 7:.1f}" y="{by + bh / 2 + 12:.1f}" font-family="{SANS}" '
                    f'font-size="10" fill="{st["detail"]}">{esc(detail)}</text>'
                )
            else:
                out.append(
                    f'  <text x="{bx0 + bw / 2:.1f}" y="{by + bh / 2 + 4:.1f}" text-anchor="middle" '
                    f'font-family="{SANS}" font-size="11.2" font-weight="650" fill="{st["title"]}">'
                    f'{esc(item["title"])}</text>'
                )
        cur_y += th

    for m in spec.get('milestones', []):
        mx = tx(float(m['year']))
        out.append(
            f'  <line x1="{mx:.1f}" y1="{axis_y + 8:.1f}" x2="{mx:.1f}" y2="{grid_bottom + 4:.1f}" '
            f'stroke="{PALETTE["accent"]}" stroke-width="1.2" stroke-dasharray="3 3"/>'
        )
        out.append(
            f'  <text x="{mx:.1f}" y="{grid_bottom + 18:.1f}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="9.5" font-weight="600" fill="{PALETTE["accent"]}">{esc(m["label"])}</text>'
        )

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_stack(spec: dict) -> str:
    """Render vertical architectural strata with optional side-rail annotations."""
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    sx = float(spec.get('stackX', 32))
    sw = float(spec.get('stackW', 560))
    cur_y = float(spec.get('startY', 112))
    gap = float(spec.get('layerGap', 10))
    layer_boxes: dict[str, tuple[float, float, float, float]] = {}

    for layer in spec['layers']:
        lh = float(layer.get('h', 52))
        st = NODE_STYLES.get(layer.get('tone', 'process'), NODE_STYLES['process'])
        dash = ' stroke-dasharray="4 3"' if layer.get('dashed') else ''
        out.append(
            f'  <rect x="{sx:.1f}" y="{cur_y:.1f}" width="{sw:.1f}" height="{lh:.1f}" rx="3.5" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{st["stroke_w"]}"{dash}/>'
        )
        tag = layer.get('tag')
        if tag:
            out.append(
                f'  <text x="{sx + 14:.1f}" y="{cur_y + 18:.1f}" font-family="{MONO}" font-size="9.2" '
                f'font-weight="650" letter-spacing="0.6" fill="{st["stroke"]}">{esc(tag.upper())}</text>'
            )
            title_y = cur_y + 36
        else:
            title_y = cur_y + lh / 2 + (4 if not layer.get('detail') else -3)
        out.append(
            f'  <text x="{sx + 14:.1f}" y="{title_y:.1f}" font-family="{SANS}" font-size="13.5" '
            f'font-weight="650" fill="{st["title"]}">{esc(layer["title"])}</text>'
        )
        if layer.get('detail'):
            if tag:
                out.append(
                    f'  <text x="{sx + sw - 14:.1f}" y="{title_y:.1f}" text-anchor="end" font-family="{SANS}" '
                    f'font-size="11.4" fill="{st["detail"]}">{esc(layer["detail"])}</text>'
                )
            else:
                out.append(
                    f'  <text x="{sx + 14:.1f}" y="{title_y + 16:.1f}" font-family="{SANS}" '
                    f'font-size="11.2" fill="{st["detail"]}">{esc(layer["detail"])}</text>'
                )
        if layer.get('rightNote'):
            out.append(
                f'  <text x="{sx + sw - 14:.1f}" y="{cur_y + lh / 2 + 4:.1f}" text-anchor="end" '
                f'font-family="{MONO}" font-size="10.2" font-weight="600" fill="{st["detail"]}">'
                f'{esc(layer["rightNote"])}</text>'
            )
        layer_boxes[layer['id']] = (sx, cur_y, sw, lh)
        cur_y += lh + gap

    for card in spec.get('sideCards', []):
        cx, cy, cw, ch = float(card['x']), float(card['y']), float(card['w']), float(card['h'])
        st = NODE_STYLES.get(card.get('tone', 'process'), NODE_STYLES['process'])
        out.append(
            f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="3.5" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="{st["stroke_w"]}"/>'
        )
        lines = card.get('lines', [])
        block_h = 13.0 + len(lines) * 15.0
        fy = cy + (ch - block_h) / 2 + 11.0
        out.append(
            f'  <text x="{cx + cw / 2:.1f}" y="{fy:.1f}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="12.8" font-weight="650" fill="{st["title"]}">{esc(card["title"])}</text>'
        )
        for i, ln in enumerate(lines):
            out.append(
                f'  <text x="{cx + cw / 2:.1f}" y="{fy + (i + 1) * 15.0 + 1:.1f}" text-anchor="middle" '
                f'font-family="{SANS}" font-size="11" fill="{st["detail"]}">{esc(ln)}</text>'
            )
        target_id = card.get('connectTo')
        if target_id and target_id in layer_boxes:
            lx, ly, lw, lh = layer_boxes[target_id]
            direction = card.get('direction', 'toLayer')
            tone = card.get('edgeTone', 'default')
            stroke, marker = _tone_color(tone)
            dash = ' stroke-dasharray="4 3"' if card.get('dashed') else ''
            mid_y = cy + ch / 2
            target_y = max(ly + 10, min(ly + lh - 10, mid_y))
            if direction == 'toLayer':
                p0 = (cx, mid_y)
                p1 = (lx + lw, target_y)
            else:
                p0 = (lx + lw, target_y)
                p1 = (cx, mid_y)
            mid_x = (p0[0] + p1[0]) / 2
            pts = [p0, (mid_x, p0[1]), (mid_x, p1[1]), p1] if abs(p0[1] - p1[1]) > 2 else [p0, p1]
            d = rounded_polyline_path(pts)
            out.append(
                f'  <path d="{d}" fill="none" stroke="{stroke}" stroke-width="1.35"{dash} marker-end="url(#{marker})"/>'
            )
            if card.get('edgeLabel'):
                lbl = card['edgeLabel']
                ex = mid_x
                ey = (p0[1] + p1[1]) / 2
                pw = approx_text_width(lbl, 9.2, mono=True) + 8
                out.append(
                    f'  <rect x="{ex - pw / 2:.1f}" y="{ey - 7.5:.1f}" width="{pw:.1f}" height="15" rx="2" '
                    f'fill="{PALETTE["page"]}"/>'
                )
                out.append(
                    f'  <text x="{ex:.1f}" y="{ey + 3.2:.1f}" text-anchor="middle" font-family="{MONO}" '
                    f'font-size="9.2" font-weight="600" fill="{stroke}">{esc(lbl)}</text>'
                )

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_waterfall(spec: dict) -> str:
    """Render a serial request-path latency budget waterfall against a hard cutoff wall."""
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    x0 = 248.0
    x1 = float(w - 64)
    max_ms = float(spec['maxMs'])
    cutoff_ms = float(spec['cutoffMs'])
    scale = (x1 - x0) / max_ms
    cutoff_x = x0 + cutoff_ms * scale

    stages = spec['stages']
    row_y0 = 132.0
    row_h = 40.0
    chart_bottom = row_y0 + len(stages) * row_h + 4

    out.append(
        f'  <text x="32" y="114" font-family="{MONO}" font-size="9.6" font-weight="650" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">SYNCHRONOUS STAGE</text>'
    )
    out.append(
        f'  <text x="{x0:.0f}" y="114" font-family="{MONO}" font-size="9.6" font-weight="650" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">CONCEPTUAL BUDGET SHARE (ILLUSTRATIVE)</text>'
    )

    for tick in spec.get('ticks', [0, 250, 500, 750, 1000]):
        tx = x0 + float(tick) * scale
        out.append(
            f'  <line x1="{tx:.1f}" y1="122" x2="{tx:.1f}" y2="{chart_bottom:.1f}" '
            f'stroke="{PALETTE["line"]}" stroke-width="1"/>'
        )
        out.append(
            f'  <text x="{tx:.1f}" y="{chart_bottom + 16:.1f}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="9.8" fill="{PALETTE["subtle"]}">{int(tick)} ms</text>'
        )

    for idx, stg in enumerate(stages):
        ry = row_y0 + idx * row_h
        bx = x0 + float(stg['start']) * scale
        bw = max(12.0, (float(stg['end']) - float(stg['start'])) * scale)
        style = NODE_STYLES.get(stg.get('tone', 'process'), NODE_STYLES['process'])
        out.append(
            f'  <text x="32" y="{ry + 13:.1f}" font-family="{SANS}" font-size="12.2" font-weight="600" '
            f'fill="{PALETTE["ink"]}">{esc(stg["label"])}</text>'
        )
        if stg.get('note'):
            out.append(
                f'  <text x="32" y="{ry + 26.5:.1f}" font-family="{SANS}" font-size="10.2" '
                f'fill="{PALETTE["subtle"]}">{esc(stg["note"])}</text>'
            )
        out.append(
            f'  <rect x="{x0:.1f}" y="{ry + 2:.1f}" width="{cutoff_x - x0:.1f}" height="22" rx="2" '
            f'fill="{PALETTE["surface"]}" opacity="0.65"/>'
        )
        out.append(
            f'  <rect x="{bx:.1f}" y="{ry + 2:.1f}" width="{bw:.1f}" height="22" rx="2" '
            f'fill="{style["fill"]}" stroke="{style["stroke"]}" stroke-width="{style["stroke_w"]}"/>'
        )

    # Hard cutoff wall
    out.append(
        f'  <line x1="{cutoff_x:.1f}" y1="118" x2="{cutoff_x:.1f}" y2="{chart_bottom + 2:.1f}" '
        f'stroke="{PALETTE["accent"]}" stroke-width="2" stroke-dasharray="5 3.5"/>'
    )
    out.append(
        f'  <text x="{cutoff_x:.1f}" y="112" text-anchor="middle" font-family="{MONO}" '
        f'font-size="9.8" font-weight="700" fill="{PALETTE["accent"]}">{esc(spec["cutoffLabel"])}</text>'
    )

    if spec.get('summaryBand'):
        sb = spec['summaryBand']
        sy = chart_bottom + 26
        out.append(
            f'  <rect x="{x0:.1f}" y="{sy:.1f}" width="{cutoff_x - x0:.1f}" height="28" rx="3" '
            f'fill="{PALETTE["teal_tint"]}" stroke="{PALETTE["teal"]}" stroke-width="1.2"/>'
        )
        out.append(
            f'  <text x="{(x0 + cutoff_x) / 2:.1f}" y="{sy + 18:.1f}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="10.4" font-weight="650" fill="{PALETTE["teal"]}">'
            f'{esc(sb)}</text>'
        )

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_capacity_chart(spec: dict) -> str:
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    bar_x = 304.0
    max_bar_w = 352.0
    max_val = float(spec['maxValue'])
    scale = max_bar_w / max_val
    target = float(spec['targetValue'])
    target_x = bar_x + target * scale

    out.append(
        f'  <text x="32" y="118" font-family="{MONO}" font-size="9.8" font-weight="650" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">SERVING RECIPE</text>'
    )
    out.append(
        f'  <text x="{bar_x:.0f}" y="118" font-family="{MONO}" font-size="9.8" font-weight="650" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">PASSING CONCURRENT SESSIONS</text>'
    )
    out.append(
        f'  <text x="{w - 32}" y="118" text-anchor="end" font-family="{MONO}" font-size="9.8" font-weight="650" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">GPU $/SESSION-H</text>'
    )

    row_y0 = 140
    row_step = 46
    rows = spec['rows']
    line_bottom = row_y0 + len(rows) * row_step - 8

    for tick in (5, 10, 20):
        tx = bar_x + tick * scale
        out.append(
            f'  <line x1="{tx:.1f}" y1="128" x2="{tx:.1f}" y2="{line_bottom}" '
            f'stroke="{PALETTE["line"]}" stroke-width="1"/>'
        )

    for idx, row in enumerate(rows):
        y = row_y0 + idx * row_step
        winner = bool(row.get('winner'))
        bw = float(row['value']) * scale
        fill = PALETTE['teal'] if winner else PALETTE['bar_muted'] if idx < 2 else PALETTE['bar_mid']
        label_weight = '650' if winner else '500'
        label_color = PALETTE['ink'] if winner else PALETTE['quiet']
        out.append(
            f'  <rect x="{bar_x:.0f}" y="{y}" width="{max_bar_w:.0f}" height="24" rx="2" fill="{PALETTE["surface"]}"/>'
        )
        out.append(
            f'  <rect x="{bar_x:.0f}" y="{y}" width="{bw:.1f}" height="24" rx="2" fill="{fill}"/>'
        )
        out.append(
            f'  <text x="32" y="{y + 15.5}" font-family="{SANS}" font-size="13.2" '
            f'font-weight="{label_weight}" fill="{label_color}">{esc(row["label"])}</text>'
        )
        if row.get('note'):
            out.append(
                f'  <text x="32" y="{y + 29.5}" font-family="{MONO}" font-size="9.2" '
                f'fill="{PALETTE["subtle"]}">{esc(row["note"])}</text>'
            )
        val_color = PALETTE['teal'] if winner else PALETTE['ink']
        out.append(
            f'  <text x="{bar_x + bw - 10:.1f}" y="{y + 16.5}" text-anchor="end" font-family="{MONO}" font-size="12.2" '
            f'font-weight="700" fill="#ffffff">{esc(row["valueLabel"])}</text>'
        )
        out.append(
            f'  <text x="{w - 32}" y="{y + 16.5}" text-anchor="end" font-family="{MONO}" font-size="12.8" '
            f'font-weight="{"700" if winner else "500"}" fill="{val_color}">{esc(row["cost"])}</text>'
        )

    out.append(
        f'  <line x1="{target_x:.1f}" y1="126" x2="{target_x:.1f}" y2="{line_bottom + 6}" '
        f'stroke="{PALETTE["accent"]}" stroke-width="1.5" stroke-dasharray="4 3.5"/>'
    )
    out.append(
        f'  <text x="{target_x:.1f}" y="{line_bottom + 20}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="10" font-weight="650" fill="{PALETTE["accent"]}">{esc(spec["targetLabel"])}</text>'
    )

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_cold_start_chart(spec: dict) -> str:
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    bar_x = 186.0
    max_bar_w = 570.0
    max_s = float(spec['maxSeconds'])
    scale = max_bar_w / max_s

    cold_y = 120
    out.append(
        f'  <text x="32" y="{cold_y + 20}" font-family="{SANS}" font-size="13.5" font-weight="650" '
        f'fill="{PALETTE["ink"]}">Cold readiness</text>'
    )
    seg_colors = ['#a39d92', '#706a61', '#3f3c37']
    cold_total = float(spec['coldTotal'])
    cx = bar_x
    for idx, seg in enumerate(spec['coldSegments']):
        sec = float(seg['seconds'])
        sw = sec * scale
        rx = 2 if idx == 0 or idx == len(spec['coldSegments']) - 1 else 0
        color = seg_colors[idx % len(seg_colors)]
        out.append(
            f'  <rect x="{cx:.1f}" y="{cold_y}" width="{sw:.1f}" height="30" rx="{rx}" fill="{color}"/>'
        )
        out.append(
            f'  <text x="{cx + sw / 2:.1f}" y="{cold_y + 19.5}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="12" font-weight="700" fill="#ffffff">{sec:g} s</text>'
        )
        cx += sw
    out.append(
        f'  <text x="{cx + 12:.1f}" y="{cold_y + 20}" font-family="{MONO}" font-size="13.5" font-weight="700" '
        f'fill="{PALETTE["ink"]}">{cold_total:g} s</text>'
    )

    track_w = 356.0
    restore_vals: list[float] = []
    for idx, r in enumerate(spec['restores']):
        ry = 176 + idx * 38
        rsec = float(r['seconds'])
        restore_vals.append(rsec)
        rw = min(track_w, rsec * scale)
        out.append(
            f'  <text x="32" y="{ry + 16.5}" font-family="{SANS}" font-size="13.2" '
            f'fill="{PALETTE["quiet"]}">{esc(r["label"])}</text>'
        )
        out.append(
            f'  <rect x="{bar_x:.1f}" y="{ry}" width="{track_w:.0f}" height="24" rx="2" fill="{PALETTE["surface"]}"/>'
        )
        out.append(
            f'  <rect x="{bar_x:.1f}" y="{ry}" width="{rw:.1f}" height="24" rx="2" fill="{PALETTE["teal"]}"/>'
        )
        out.append(
            f'  <text x="{bar_x + rw + 10:.1f}" y="{ry + 16.5}" font-family="{MONO}" font-size="12.8" '
            f'font-weight="700" fill="{PALETTE["teal"]}">{rsec:g} s</text>'
        )

    mean_restore = sum(restore_vals) / len(restore_vals)
    saved = cold_total - mean_restore
    speedup = cold_total / mean_restore if mean_restore > 0 else 0.0
    out.append(
        f'  <rect x="572" y="180" width="276" height="92" rx="3.5" fill="{PALETTE["teal_tint"]}" '
        f'stroke="{PALETTE["teal"]}" stroke-width="1.2"/>'
    )
    out.append(
        f'  <text x="590" y="203" font-family="{MONO}" font-size="9.6" font-weight="650" '
        f'letter-spacing="0.75" fill="{PALETTE["teal"]}">MEASURED DELTA</text>'
    )
    out.append(
        f'  <text x="590" y="232" font-family="{SANS}" font-size="21" font-weight="650" '
        f'fill="{PALETTE["ink"]}">~{saved:.0f} s saved · {speedup:.1f}×</text>'
    )
    out.append(
        f'  <text x="590" y="255" font-family="{SANS}" font-size="11.5" '
        f'fill="{PALETTE["quiet"]}">Mean restore {mean_restore:.1f} s vs {cold_total:g} s cold</text>'
    )

    ly = 304
    legend = [
        (seg_colors[idx % len(seg_colors)], f'{seg["label"]} ({float(seg["seconds"]):g} s)')
        for idx, seg in enumerate(spec['coldSegments'])
    ]
    legend.append((PALETTE['teal'], 'Checkpoint restore'))
    lx = 32.0
    for color, label in legend:
        out.append(f'  <rect x="{lx:.0f}" y="{ly - 9.5}" width="11" height="11" rx="2" fill="{color}"/>')
        out.append(
            f'  <text x="{lx + 17:.0f}" y="{ly}" font-family="{MONO}" font-size="10.2" '
            f'fill="{PALETTE["quiet"]}">{esc(label)}</text>'
        )
        lx += approx_text_width(label, 10.2, mono=True) + 34

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_xy_curve(spec: dict) -> str:
    """Render an XY scaling curve or Pareto frontier with annotated points and series."""
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    px0 = float(spec.get('plotLeft', 92))
    px1 = float(spec.get('plotRight', w - 44))
    py0 = float(spec.get('plotTop', 124))
    py1 = float(spec.get('plotBottom', h - 90))
    xmin, xmax = float(spec['xMin']), float(spec['xMax'])
    ymin, ymax = float(spec['yMin']), float(spec['yMax'])

    def sx(v: float) -> float:
        return px0 + (v - xmin) / (xmax - xmin) * (px1 - px0)

    def sy(v: float) -> float:
        return py1 - (v - ymin) / (ymax - ymin) * (py1 - py0)

    for yt in spec['yTicks']:
        yv = float(yt['value'])
        y = sy(yv)
        out.append(f'  <line x1="{px0:.1f}" y1="{y:.1f}" x2="{px1:.1f}" y2="{y:.1f}" stroke="{PALETTE["line"]}" stroke-width="1"/>')
        out.append(
            f'  <text x="{px0 - 10:.1f}" y="{y + 3.5:.1f}" text-anchor="end" font-family="{MONO}" '
            f'font-size="10.2" fill="{PALETTE["subtle"]}">{esc(yt["label"])}</text>'
        )

    for xt in spec['xTicks']:
        xv = float(xt['value'])
        x = sx(xv)
        out.append(f'  <line x1="{x:.1f}" y1="{py0:.1f}" x2="{x:.1f}" y2="{py1:.1f}" stroke="{PALETTE["line"]}" stroke-width="0.7" opacity="0.7"/>')
        out.append(
            f'  <text x="{x:.1f}" y="{py1 + 18:.1f}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="10.2" fill="{PALETTE["subtle"]}">{esc(xt["label"])}</text>'
        )

    out.append(f'  <line x1="{px0:.1f}" y1="{py1:.1f}" x2="{px1:.1f}" y2="{py1:.1f}" stroke="{PALETTE["line_strong"]}" stroke-width="1.2"/>')
    out.append(
        f'  <text x="{(px0 + px1) / 2:.1f}" y="{py1 + 38:.1f}" text-anchor="middle" font-family="{SANS}" '
        f'font-size="11.5" font-weight="600" fill="{PALETTE["quiet"]}">{esc(spec["xLabel"])}</text>'
    )
    out.append(
        f'  <text x="{px0:.1f}" y="{py0 - 12:.1f}" font-family="{MONO}" font-size="9.6" font-weight="650" '
        f'letter-spacing="0.6" fill="{PALETTE["subtle"]}">{esc(spec["yLabel"].upper())}</text>'
    )

    for ref in spec.get('referenceLines', []):
        if 'y' in ref:
            ry = sy(float(ref['y']))
            col, _ = _tone_color(ref.get('tone', 'accent'))
            out.append(
                f'  <line x1="{px0:.1f}" y1="{ry:.1f}" x2="{px1:.1f}" y2="{ry:.1f}" '
                f'stroke="{col}" stroke-width="1.2" stroke-dasharray="4 3.5"/>'
            )
            if ref.get('label'):
                out.append(
                    f'  <text x="{px1 - 4:.1f}" y="{ry - 6:.1f}" text-anchor="end" font-family="{MONO}" '
                    f'font-size="9.5" font-weight="600" fill="{col}">{esc(ref["label"])}</text>'
                )

    for ser in spec.get('series', []):
        tone = ser.get('tone', 'default')
        col, _ = _tone_color(tone)
        pts = [(sx(float(p['x'])), sy(float(p['y']))) for p in ser['points']]
        if ser.get('connect', True) and len(pts) >= 2:
            if ser.get('areaFill'):
                area_pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
                out.append(
                    f'  <polygon points="{pts[0][0]:.1f},{py1:.1f} {area_pts} {pts[-1][0]:.1f},{py1:.1f}" '
                    f'fill="{col}" opacity="0.07"/>'
                )
            dash = ' stroke-dasharray="5 3.5"' if ser.get('dashed') else ''
            poly = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
            out.append(
                f'  <polyline points="{poly}" fill="none" stroke="{col}" stroke-width="{ser.get("strokeWidth", 2)}"{dash}/>'
            )
        for p, (cx, cy) in zip(ser['points'], pts):
            pt_tone = p.get('tone', tone)
            pcol, _ = _tone_color(pt_tone)
            hollow = bool(p.get('hollow', ser.get('hollow', False)))
            r = float(p.get('r', ser.get('r', 4.5)))
            fill = PALETTE['page'] if hollow else pcol
            out.append(
                f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" '
                f'stroke="{pcol}" stroke-width="2"/>'
            )
            if p.get('label'):
                dx = float(p.get('dx', 0))
                dy = float(p.get('dy', -11))
                anchor = p.get('anchor', 'middle')
                out.append(
                    f'  <text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anchor}" '
                    f'font-family="{MONO}" font-size="9.8" font-weight="650" fill="{pcol}">'
                    f'{esc(p["label"])}</text>'
                )
            if p.get('sublabel'):
                dx = float(p.get('dx', 0))
                dy = float(p.get('dy', -11)) + 13
                anchor = p.get('anchor', 'middle')
                out.append(
                    f'  <text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anchor}" '
                    f'font-family="{SANS}" font-size="10.2" fill="{PALETTE["quiet"]}">'
                    f'{esc(p["sublabel"])}</text>'
                )

    for arr in spec.get('callouts', []):
        x_a, y_a = sx(float(arr['from'][0])), sy(float(arr['from'][1]))
        x_b, y_b = sx(float(arr['to'][0])), sy(float(arr['to'][1]))
        col, marker = _tone_color(arr.get('tone', 'accent'))
        out.append(
            f'  <line x1="{x_a:.1f}" y1="{y_a:.1f}" x2="{x_b:.1f}" y2="{y_b:.1f}" '
            f'stroke="{col}" stroke-width="1.35" stroke-dasharray="3 2.5" marker-end="url(#{marker})"/>'
        )
        if arr.get('label'):
            lx = (x_a + x_b) / 2 + float(arr.get('dx', 0))
            ly = (y_a + y_b) / 2 + float(arr.get('dy', -8))
            out.append(
                f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{arr.get("anchor", "middle")}" '
                f'font-family="{MONO}" font-size="9.6" font-weight="650" fill="{col}">'
                f'{esc(arr["label"])}</text>'
            )

    if spec.get('seriesLegend'):
        lx = float(spec.get('legendX', px0 + 14))
        ly = float(spec.get('legendY', py1 - 54))
        items = spec['seriesLegend']
        box_h = 14 + len(items) * 18
        box_w = float(spec.get('legendW', 260))
        out.append(
            f'  <rect x="{lx:.1f}" y="{ly:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" rx="3" '
            f'fill="{PALETTE["card"]}" stroke="{PALETTE["line"]}" stroke-width="1"/>'
        )
        for idx, item in enumerate(items):
            iy = ly + 18 + idx * 18
            col, _ = _tone_color(item.get('tone', 'default'))
            if item.get('dashed'):
                out.append(
                    f'  <line x1="{lx + 10:.1f}" y1="{iy - 3.5:.1f}" x2="{lx + 26:.1f}" y2="{iy - 3.5:.1f}" '
                    f'stroke="{col}" stroke-width="1.6" stroke-dasharray="4 3"/>'
                )
            else:
                fill = PALETTE['page'] if item.get('hollow') else col
                out.append(
                    f'  <circle cx="{lx + 18:.1f}" cy="{iy - 3.5:.1f}" r="4" fill="{fill}" stroke="{col}" stroke-width="1.8"/>'
                )
            out.append(
                f'  <text x="{lx + 34:.1f}" y="{iy:.1f}" font-family="{SANS}" font-size="10.6" '
                f'fill="{PALETTE["quiet"]}">{esc(item["label"])}</text>'
            )

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_log_bar(spec: dict) -> str:
    """Render a log-scale horizontal cost ladder with group dividers and highlight badge."""
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    bar_x = float(spec.get('barLeft', 274))
    bar_w = float(spec.get('barWidth', 474))
    log_min = math.log10(float(spec['minValue']))
    log_max = math.log10(float(spec['maxValue']))

    def sx(val: float) -> float:
        return bar_x + (math.log10(val) - log_min) / (log_max - log_min) * bar_w

    rows = spec['rows']
    cur_y = 128.0
    row_positions: list[tuple[dict, float]] = []
    for row in rows:
        if row.get('group'):
            cur_y += 22
        row_positions.append((row, cur_y))
        cur_y += 30
    grid_bottom = cur_y + 4

    for tick in spec['ticks']:
        tx = sx(float(tick['value']))
        out.append(f'  <line x1="{tx:.1f}" y1="118" x2="{tx:.1f}" y2="{grid_bottom:.1f}" stroke="{PALETTE["line"]}" stroke-width="1"/>')
        out.append(
            f'  <text x="{tx:.1f}" y="112" text-anchor="middle" font-family="{MONO}" '
            f'font-size="9.8" fill="{PALETTE["subtle"]}">{esc(tick["label"])}</text>'
        )

    for row, ry in row_positions:
        if row.get('group'):
            out.append(
                f'  <text x="32" y="{ry - 8:.1f}" font-family="{MONO}" font-size="9.2" font-weight="650" '
                f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">{esc(row["group"].upper())}</text>'
            )
        val = float(row['value'])
        end_x = sx(val)
        highlight = bool(row.get('highlight'))
        self_hosted = bool(row.get('selfHosted'))
        fill = PALETTE['teal'] if highlight else '#6b8f88' if self_hosted else PALETTE['bar_muted']
        out.append(
            f'  <text x="32" y="{ry + 14.5:.1f}" font-family="{SANS}" font-size="12.6" '
            f'font-weight="{"650" if highlight else "500"}" fill="{PALETTE["ink"] if highlight else PALETTE["quiet"]}">'
            f'{esc(row["label"])}</text>'
        )
        out.append(
            f'  <rect x="{bar_x:.1f}" y="{ry + 2:.1f}" width="{bar_w:.1f}" height="18" rx="2" fill="{PALETTE["surface"]}"/>'
        )
        out.append(
            f'  <rect x="{bar_x:.1f}" y="{ry + 2:.1f}" width="{max(6.0, end_x - bar_x):.1f}" height="18" rx="2" fill="{fill}"/>'
        )
        out.append(
            f'  <text x="{w - 32}" y="{ry + 15:.1f}" text-anchor="end" font-family="{MONO}" font-size="12" '
            f'font-weight="{"700" if highlight else "500"}" fill="{PALETTE["teal"] if highlight else PALETTE["ink"]}">'
            f'{esc(row["valueLabel"])}</text>'
        )

    if spec.get('callout'):
        co = spec['callout']
        cx, cy = float(co['x']), float(co['y'])
        cw, ch = float(co['w']), float(co['h'])
        out.append(
            f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="3.5" '
            f'fill="{PALETTE["teal_tint"]}" stroke="{PALETTE["teal"]}" stroke-width="1.2"/>'
        )
        out.append(
            f'  <text x="{cx + 12:.1f}" y="{cy + 20:.1f}" font-family="{MONO}" font-size="9.2" font-weight="650" '
            f'letter-spacing="0.6" fill="{PALETTE["teal"]}">{esc(co["kicker"].upper())}</text>'
        )
        out.append(
            f'  <text x="{cx + 12:.1f}" y="{cy + 44:.1f}" font-family="{SANS}" font-size="19" font-weight="650" '
            f'fill="{PALETTE["ink"]}">{esc(co["headline"])}</text>'
        )
        out.append(
            f'  <text x="{cx + 12:.1f}" y="{cy + 62:.1f}" font-family="{SANS}" font-size="10.8" '
            f'fill="{PALETTE["quiet"]}">{esc(co["detail"])}</text>'
        )

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_scatter_panels(spec: dict) -> str:
    """Render two side-by-side accuracy vs log-cost scatter panels with before/after vectors."""
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    panels = spec['panels']
    panel_w = 376.0
    gap = 64.0
    left_margin = 68.0
    py0 = 140.0
    py1 = float(h - 102)
    log_min = math.log10(float(spec['minCost']))
    log_max = math.log10(float(spec['maxCost']))
    ymin, ymax = float(spec['minAcc']), float(spec['maxAcc'])

    for p_idx, panel in enumerate(panels):
        px0 = left_margin + p_idx * (panel_w + gap)
        px1 = px0 + panel_w

        def sx(val: float, x0: float = px0) -> float:
            return x0 + (math.log10(val) - log_min) / (log_max - log_min) * panel_w

        def sy(val: float) -> float:
            return py1 - (val - ymin) / (ymax - ymin) * (py1 - py0)

        out.append(
            f'  <text x="{px0:.1f}" y="114" font-family="{SANS}" font-size="13.5" font-weight="650" '
            f'fill="{PALETTE["ink"]}">{esc(panel["title"])}</text>'
        )
        out.append(
            f'  <text x="{px0:.1f}" y="129" font-family="{SANS}" font-size="10.8" '
            f'fill="{PALETTE["subtle"]}">{esc(panel["subtitle"])}</text>'
        )

        for yt in spec['yTicks']:
            y = sy(float(yt))
            out.append(f'  <line x1="{px0:.1f}" y1="{y:.1f}" x2="{px1:.1f}" y2="{y:.1f}" stroke="{PALETTE["line"]}" stroke-width="1"/>')
            out.append(
                f'  <text x="{px0 - 8:.1f}" y="{y + 3.5:.1f}" text-anchor="end" font-family="{MONO}" '
                f'font-size="9.6" fill="{PALETTE["subtle"]}">{int(yt)}%</text>'
            )
        for xt in spec['xTicks']:
            x = sx(float(xt['value']))
            out.append(f'  <line x1="{x:.1f}" y1="{py0:.1f}" x2="{x:.1f}" y2="{py1:.1f}" stroke="{PALETTE["line"]}" stroke-width="0.7" opacity="0.7"/>')
            out.append(
                f'  <text x="{x:.1f}" y="{py1 + 16:.1f}" text-anchor="middle" font-family="{MONO}" '
                f'font-size="9.5" fill="{PALETTE["subtle"]}">{esc(xt["label"])}</text>'
            )
        out.append(f'  <line x1="{px0:.1f}" y1="{py1:.1f}" x2="{px1:.1f}" y2="{py1:.1f}" stroke="{PALETTE["line_strong"]}" stroke-width="1.2"/>')
        out.append(
            f'  <text x="{(px0 + px1) / 2:.1f}" y="{py1 + 33:.1f}" text-anchor="middle" font-family="{SANS}" '
            f'font-size="10.8" fill="{PALETTE["quiet"]}">{esc(spec["xLabel"])}</text>'
        )

        for pair in panel['pairs']:
            col, marker = _tone_color(pair.get('tone', 'default'))
            x1, y1 = sx(float(pair['one']['cost'])), sy(float(pair['one']['acc']))
            x2, y2 = sx(float(pair['five']['cost'])), sy(float(pair['five']['acc']))
            # Shorten arrow slightly so arrowhead lands cleanly on destination circle edge
            vx, vy = x2 - x1, y2 - y1
            dist = max(1e-3, (vx * vx + vy * vy) ** 0.5)
            shrink = min(8.0, dist * 0.25)
            ax2, ay2 = x2 - vx / dist * shrink, y2 - vy / dist * shrink
            out.append(
                f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{ax2:.1f}" y2="{ay2:.1f}" '
                f'stroke="{col}" stroke-width="1.4" marker-end="url(#{marker})"/>'
            )
            out.append(f'  <circle cx="{x1:.1f}" cy="{y1:.1f}" r="4.2" fill="{PALETTE["page"]}" stroke="{col}" stroke-width="1.8"/>')
            out.append(f'  <circle cx="{x2:.1f}" cy="{y2:.1f}" r="5.0" fill="{col}" stroke="{PALETTE["page"]}" stroke-width="1.2"/>')
            if pair.get('label'):
                lx = x2 + float(pair.get('dx', 0))
                ly = y2 + float(pair.get('dy', -10))
                anchor = pair.get('anchor', 'middle')
                out.append(
                    f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" font-family="{MONO}" '
                    f'font-size="9.5" font-weight="650" fill="{col}">{esc(pair["label"])}</text>'
                )

    # Legend strip above footer
    ly = h - 49
    lx = 32.0
    legend_items = [
        ('hollow', 'default', 'Open circle: 1 broad prompt'),
        ('solid', 'default', 'Filled circle: 5 parallel checks'),
        ('solid', 'teal', 'OTel Decision 26B'),
        ('solid', 'ochre', 'MiMo-V2.6-Flash'),
        ('solid', 'accent', 'Claude Opus 5.5'),
    ]
    for shape, tone, lbl in legend_items:
        col, _ = _tone_color(tone)
        fill = PALETTE['page'] if shape == 'hollow' else col
        out.append(f'  <circle cx="{lx + 5:.1f}" cy="{ly - 3.5:.1f}" r="4" fill="{fill}" stroke="{col}" stroke-width="1.6"/>')
        out.append(
            f'  <text x="{lx + 14:.1f}" y="{ly:.1f}" font-family="{MONO}" font-size="9.5" '
            f'fill="{PALETTE["quiet"]}">{esc(lbl)}</text>'
        )
        lx += approx_text_width(lbl, 9.5, mono=True) + 26

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_eval_panels(spec: dict) -> str:
    """Render 2-panel evaluation chart: stage pass rates on left, gateway timeout replay on right."""
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    # Left panel: stage pass-rate grouped bars
    left = spec['leftPanel']
    out.append(
        f'  <text x="32" y="116" font-family="{SANS}" font-size="13.5" font-weight="650" '
        f'fill="{PALETTE["ink"]}">{esc(left["title"])}</text>'
    )
    out.append(
        f'  <text x="32" y="131" font-family="{SANS}" font-size="10.8" '
        f'fill="{PALETTE["subtle"]}">{esc(left["subtitle"])}</text>'
    )

    models = left['models']
    m_colors = {'teal': PALETTE['teal'], 'ochre': PALETTE['ochre'], 'default': PALETTE['bar_mid']}
    bx0 = 148.0
    bw_max = 316.0
    row_y = 152.0
    for stg in left['stages']:
        out.append(
            f'  <text x="32" y="{row_y + 22:.1f}" font-family="{SANS}" font-size="12.2" font-weight="600" '
            f'fill="{PALETTE["ink"]}">{esc(stg["label"])}</text>'
        )
        if stg.get('denomLabel'):
            out.append(
                f'  <text x="32" y="{row_y + 35:.1f}" font-family="{MONO}" font-size="9.2" '
                f'fill="{PALETTE["subtle"]}">{esc(stg["denomLabel"])}</text>'
            )
        for m_idx, m in enumerate(models):
            val = stg['values'][m_idx]
            num, den = float(val['passed']), float(val['total'])
            pct = num / den if den > 0 else 0.0
            my = row_y + m_idx * 15
            col = m_colors.get(m.get('tone', 'default'), PALETTE['bar_mid'])
            out.append(f'  <rect x="{bx0:.1f}" y="{my:.1f}" width="{bw_max:.1f}" height="11" rx="2" fill="{PALETTE["surface"]}"/>')
            out.append(f'  <rect x="{bx0:.1f}" y="{my:.1f}" width="{pct * bw_max:.1f}" height="11" rx="2" fill="{col}"/>')
            out.append(
                f'  <text x="{bx0 + bw_max + 8:.1f}" y="{my + 9:.1f}" font-family="{MONO}" font-size="9.5" '
                f'font-weight="600" fill="{col}">{int(num)}/{int(den)}</text>'
            )
        row_y += 58

    # Divider
    div_x = 528.0
    out.append(f'  <line x1="{div_x:.1f}" y1="106" x2="{div_x:.1f}" y2="{h - 52}" stroke="{PALETTE["line"]}" stroke-width="1"/>')

    # Right panel: timeout replay
    right = spec['rightPanel']
    rx0 = div_x + 24
    out.append(
        f'  <text x="{rx0:.1f}" y="116" font-family="{SANS}" font-size="13.5" font-weight="650" '
        f'fill="{PALETTE["ink"]}">{esc(right["title"])}</text>'
    )
    out.append(
        f'  <text x="{rx0:.1f}" y="131" font-family="{SANS}" font-size="10.8" '
        f'fill="{PALETTE["subtle"]}">{esc(right["subtitle"])}</text>'
    )

    rbar_w = float(w - 32 - rx0 - 54)
    ry = 160.0
    for item in right['bars']:
        num, den = float(item['passed']), float(item['total'])
        pct = num / den if den > 0 else 0.0
        tone = item.get('tone', 'default')
        col, _ = _tone_color(tone)
        out.append(
            f'  <text x="{rx0:.1f}" y="{ry:.1f}" font-family="{SANS}" font-size="12" font-weight="600" '
            f'fill="{PALETTE["ink"]}">{esc(item["label"])}</text>'
        )
        out.append(f'  <rect x="{rx0:.1f}" y="{ry + 7:.1f}" width="{rbar_w:.1f}" height="20" rx="2" fill="{PALETTE["surface"]}"/>')
        out.append(f'  <rect x="{rx0:.1f}" y="{ry + 7:.1f}" width="{pct * rbar_w:.1f}" height="20" rx="2" fill="{col}"/>')
        out.append(
            f'  <text x="{rx0 + rbar_w + 10:.1f}" y="{ry + 21:.1f}" font-family="{MONO}" font-size="11.5" '
            f'font-weight="700" fill="{col}">{int(num)}/{int(den)}</text>'
        )
        if item.get('note'):
            out.append(
                f'  <text x="{rx0:.1f}" y="{ry + 40:.1f}" font-family="{SANS}" font-size="10.2" '
                f'fill="{PALETTE["subtle"]}">{esc(item["note"])}</text>'
            )
        ry += 62

    # Model legend for left panel
    ly = h - 49
    lx = 32.0
    for m in models:
        col = m_colors.get(m.get('tone', 'default'), PALETTE['bar_mid'])
        out.append(f'  <rect x="{lx:.1f}" y="{ly - 9:.1f}" width="10" height="10" rx="2" fill="{col}"/>')
        out.append(
            f'  <text x="{lx + 15:.1f}" y="{ly:.1f}" font-family="{MONO}" font-size="9.8" '
            f'fill="{PALETTE["quiet"]}">{esc(m["label"])}</text>'
        )
        lx += approx_text_width(m['label'], 9.8, mono=True) + 28

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_heatmap_bars(spec: dict) -> str:
    """Render 2-panel benchmark chart: 2x2 interaction heatmaps on left, paired bars on right."""
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    left = spec['leftPanel']
    out.append(
        f'  <text x="32" y="116" font-family="{SANS}" font-size="13.5" font-weight="650" '
        f'fill="{PALETTE["ink"]}">{esc(left["title"])}</text>'
    )
    out.append(
        f'  <text x="32" y="131" font-family="{SANS}" font-size="10.8" '
        f'fill="{PALETTE["subtle"]}">{esc(left["subtitle"])}</text>'
    )

    cell_w = 88.0
    cell_h = 46.0
    for g_idx, grid in enumerate(left['grids']):
        gx0 = 138.0 + g_idx * (cell_w * 2 + 28)
        gy0 = 178.0
        out.append(
            f'  <text x="{gx0 + cell_w:.1f}" y="154" text-anchor="middle" font-family="{MONO}" '
            f'font-size="10.6" font-weight="700" fill="{PALETTE["ink"]}">{esc(grid["model"])}</text>'
        )
        for c_idx, col_lbl in enumerate(left['colLabels']):
            out.append(
                f'  <text x="{gx0 + c_idx * cell_w + cell_w / 2:.1f}" y="170" text-anchor="middle" '
                f'font-family="{MONO}" font-size="9.2" fill="{PALETTE["subtle"]}">{esc(col_lbl)}</text>'
            )
        for r_idx, row_lbl in enumerate(left['rowLabels']):
            if g_idx == 0:
                out.append(
                    f'  <text x="128" y="{gy0 + r_idx * cell_h + cell_h / 2 + 4:.1f}" text-anchor="end" '
                    f'font-family="{SANS}" font-size="11.2" font-weight="600" fill="{PALETTE["quiet"]}">'
                    f'{esc(row_lbl)}</text>'
                )
            for c_idx in range(2):
                cell = grid['cells'][r_idx][c_idx]
                rate = float(cell['passed']) / float(cell['total'])
                cx = gx0 + c_idx * cell_w
                cy = gy0 + r_idx * cell_h
                if rate >= 0.99:
                    fill, stroke, txt_c = PALETTE['teal'], PALETTE['teal'], '#ffffff'
                elif rate >= 0.45:
                    fill, stroke, txt_c = PALETTE['ochre_tint'], PALETTE['ochre'], '#5c461f'
                else:
                    fill, stroke, txt_c = PALETTE['accent_tint'], '#d9a48f', PALETTE['accent']
                out.append(
                    f'  <rect x="{cx + 2:.1f}" y="{cy + 2:.1f}" width="{cell_w - 4:.1f}" height="{cell_h - 4:.1f}" '
                    f'rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
                )
                out.append(
                    f'  <text x="{cx + cell_w / 2:.1f}" y="{cy + cell_h / 2 + 4.5:.1f}" text-anchor="middle" '
                    f'font-family="{MONO}" font-size="13" font-weight="700" fill="{txt_c}">'
                    f'{int(cell["passed"])}/{int(cell["total"])}</text>'
                )

    out.append(
        f'  <text x="138" y="294" font-family="{SANS}" font-size="11" fill="{PALETTE["quiet"]}">'
        f'{esc(left["takeaway"])}</text>'
    )

    div_x = 532.0
    out.append(f'  <line x1="{div_x:.1f}" y1="106" x2="{div_x:.1f}" y2="{h - 46}" stroke="{PALETTE["line"]}" stroke-width="1"/>')

    right = spec['rightPanel']
    rx0 = div_x + 24
    out.append(
        f'  <text x="{rx0:.1f}" y="116" font-family="{SANS}" font-size="13.5" font-weight="650" '
        f'fill="{PALETTE["ink"]}">{esc(right["title"])}</text>'
    )
    out.append(
        f'  <text x="{rx0:.1f}" y="131" font-family="{SANS}" font-size="10.8" '
        f'fill="{PALETTE["subtle"]}">{esc(right["subtitle"])}</text>'
    )

    rbar_w = float(w - 32 - rx0 - 52)
    ry = 156.0
    for item in right['bars']:
        num, den = float(item['passed']), float(item['total'])
        pct = num / den if den > 0 else 0.0
        col, _ = _tone_color(item.get('tone', 'default'))
        out.append(
            f'  <text x="{rx0:.1f}" y="{ry:.1f}" font-family="{SANS}" font-size="11.8" font-weight="600" '
            f'fill="{PALETTE["ink"]}">{esc(item["label"])}</text>'
        )
        out.append(f'  <rect x="{rx0:.1f}" y="{ry + 6:.1f}" width="{rbar_w:.1f}" height="18" rx="2" fill="{PALETTE["surface"]}"/>')
        out.append(f'  <rect x="{rx0:.1f}" y="{ry + 6:.1f}" width="{pct * rbar_w:.1f}" height="18" rx="2" fill="{col}"/>')
        out.append(
            f'  <text x="{rx0 + rbar_w + 8:.1f}" y="{ry + 19.5:.1f}" font-family="{MONO}" font-size="11.2" '
            f'font-weight="700" fill="{col}">{int(num)}/{int(den)}</text>'
        )
        if item.get('note'):
            out.append(
                f'  <text x="{rx0:.1f}" y="{ry + 36:.1f}" font-family="{MONO}" font-size="9.2" '
                f'fill="{PALETTE["subtle"]}">{esc(item["note"])}</text>'
            )
        ry += 54

    render_footer_bar(out, w, h, spec)
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_spec(spec: dict) -> str:
    kind = spec.get('kind', 'diagram')
    renderers = {
        'diagram': render_diagram,
        'timeline': render_timeline,
        'stack': render_stack,
        'waterfall': render_waterfall,
        'capacity-chart': render_capacity_chart,
        'cold-start-chart': render_cold_start_chart,
        'xy-curve': render_xy_curve,
        'log-bar': render_log_bar,
        'scatter-panels': render_scatter_panels,
        'eval-panels': render_eval_panels,
        'heatmap-bars': render_heatmap_bars,
    }
    fn = renderers.get(kind)
    if fn is None:
        raise ValueError(f'Unknown diagram spec kind: {kind!r}')
    return fn(spec)


def _reject_nonfinite(value: str) -> None:
    raise ValueError(f'nonfinite JSON constant: {value}')


def _read_regular_utf8(path: Path, max_bytes: int = MAX_FILE_BYTES) -> str:
    if path.is_symlink():
        raise ValueError(f'{path.name}: symlink not permitted')
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ValueError(f'{path.name}: symlink not permitted') from exc
        raise
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError(f'{path.name}: not a regular file')
        if st.st_size > max_bytes:
            raise ValueError(f'{path.name}: file exceeds {max_bytes} byte limit')
        with os.fdopen(fd, 'rb') as f:
            fd = -1
            raw = f.read(max_bytes + 1)
    finally:
        if fd != -1:
            os.close(fd)
    if len(raw) > max_bytes:
        raise ValueError(f'{path.name}: file exceeds {max_bytes} byte limit')
    return raw.decode('utf-8')


def _write_atomic_utf8(path: Path, text: str) -> None:
    if path.parent.is_symlink() or path.is_symlink():
        raise ValueError(f'{path.name}: symlink not permitted')
    tmp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
            tmp_name = f.name
            f.write(text)
        os.replace(tmp_name, path)
        tmp_name = None
    finally:
        if tmp_name is not None:
            try:
                os.unlink(tmp_name)
            except FileNotFoundError:
                pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Render portfolio diagrams from JSON specs.')
    parser.add_argument('--check', action='store_true', help='Exit non-zero if any rendered SVG is out of date.')
    args = parser.parse_args(argv)

    spec_paths = sorted(SPECS_DIR.glob('*.json'))
    if not spec_paths:
        print(f'ERROR: no diagram specs found in {SPECS_DIR}', file=sys.stderr)
        return 1

    stale: list[str] = []
    for sp in spec_paths:
        spec = json.loads(_read_regular_utf8(sp), parse_constant=_reject_nonfinite)
        svg = render_spec(spec)
        out_path = OUT_DIR / f'{sp.stem}.svg'
        if args.check:
            if out_path.is_symlink():
                stale.append(out_path.name)
                continue
            current = _read_regular_utf8(out_path) if out_path.exists() else None
            if current != svg:
                stale.append(out_path.name)
        else:
            _write_atomic_utf8(out_path, svg)

    if args.check:
        if stale:
            print(f'ERROR: stale SVG diagrams ({len(stale)}): {", ".join(stale)}', file=sys.stderr)
            return 1
        print(f'Verified {len(spec_paths)} rendered SVG diagrams match specs')
        return 0

    print(f'Rendered {len(spec_paths)} editorial SVG diagrams into {OUT_DIR}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
