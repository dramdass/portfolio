#!/usr/bin/env python3
"""Deterministic editorial SVG renderer for dramdass/portfolio diagrams.

Reads JSON specs from diagrams/specs/*.json and writes self-contained,
explicit-dimension editorial SVGs to diagrams/<slug>.svg.

Usage:
    python3 scripts/render_diagrams.py           # render all specs
    python3 scripts/render_diagrams.py --check   # fail if any SVG differs
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import sys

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


def _label_bg(lx: float, ly: float, zones: list[dict]) -> str:
    for z in zones:
        if z['x'] <= lx <= z['x'] + z['w'] and z['y'] <= ly <= z['y'] + z['h']:
            zs = ZONE_STYLES.get(z.get('tone', 'surface'), ZONE_STYLES['surface'])
            return zs['fill']
    return PALETTE['page']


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
        via = edge.get('via')
        if via:
            pts = [p0, *[(float(vx), float(vy)) for vx, vy in via], p1]
        else:
            pts = auto_orthogonal_points(p0, s0, p1, s1)
        d = rounded_polyline_path(pts)
        tone = edge.get('tone', 'default')
        stroke = PALETTE['accent'] if tone == 'accent' else PALETTE['teal'] if tone == 'teal' else PALETTE['edge']
        marker = 'arrow-accent' if tone == 'accent' else 'arrow-teal' if tone == 'teal' else 'arrow'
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
            lbl_fill = PALETTE['accent'] if tone == 'accent' else PALETTE['teal'] if tone == 'teal' else PALETTE['quiet']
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
        out.append(
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3.5" '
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

    footer = spec.get('footer')
    legend = spec.get('legend')
    if footer or legend:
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

    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_capacity_chart(spec: dict) -> str:
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    bar_x = 290.0
    max_bar_w = 370.0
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
            f'  <text x="32" y="{y + 16}" font-family="{SANS}" font-size="13.2" '
            f'font-weight="{label_weight}" fill="{label_color}">{esc(row["label"])}</text>'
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

    fy = h - 21
    out.append(f'  <line x1="32" y1="{fy - 16}" x2="{w - 32}" y2="{fy - 16}" stroke="{PALETTE["line"]}" stroke-width="1"/>')
    out.append(
        f'  <text x="32" y="{fy}" font-family="{SANS}" font-size="11" fill="{PALETTE["subtle"]}">'
        f'{esc(spec["footer"])}</text>'
    )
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

    fy = h - 21
    out.append(f'  <line x1="32" y1="{fy - 16}" x2="{w - 32}" y2="{fy - 16}" stroke="{PALETTE["line"]}" stroke-width="1"/>')
    out.append(
        f'  <text x="32" y="{fy}" font-family="{SANS}" font-size="11" fill="{PALETTE["subtle"]}">'
        f'{esc(spec["footer"])}</text>'
    )
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_decision_chart(spec: dict) -> str:
    w, h = int(spec['width']), int(spec['height'])
    out = svg_header(w, h, spec['title'], spec['desc'])
    render_diagram_header(out, w, spec)

    acc_x = 200.0
    acc_w = 210.0
    cost_x = 505.0
    cost_w = 265.0
    max_cost = float(spec['maxCost'])

    out.append(
        f'  <text x="32" y="120" font-family="{MONO}" font-size="9.8" font-weight="650" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">MODEL &amp; FORMULATION</text>'
    )
    out.append(
        f'  <text x="{acc_x:.0f}" y="120" font-family="{MONO}" font-size="9.8" font-weight="650" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">ACCURACY (BALANCED N=600)</text>'
    )
    out.append(
        f'  <text x="{cost_x:.0f}" y="120" font-family="{MONO}" font-size="9.8" font-weight="650" '
        f'letter-spacing="0.7" fill="{PALETTE["subtle"]}">EST. COST PER 1,000 DECISIONS</text>'
    )
    out.append(
        f'  <line x1="482" y1="110" x2="482" y2="286" stroke="{PALETTE["line"]}" stroke-width="1"/>'
    )

    for idx, row in enumerate(spec['rows']):
        y = 144 + idx * 52
        winner = bool(row.get('winner'))
        fill = PALETTE['teal'] if winner else PALETTE['bar_muted'] if idx == 0 else PALETTE['bar_mid']
        out.append(
            f'  <text x="32" y="{y + 15.5}" font-family="{SANS}" font-size="13.2" '
            f'font-weight="{"650" if winner else "500"}" fill="{PALETTE["ink"] if winner else PALETTE["quiet"]}">'
            f'{esc(row["label"])}</text>'
        )
        aw = (float(row['accuracy']) / 100.0) * acc_w
        out.append(f'  <rect x="{acc_x:.0f}" y="{y}" width="{acc_w:.0f}" height="22" rx="2" fill="{PALETTE["surface"]}"/>')
        out.append(f'  <rect x="{acc_x:.0f}" y="{y}" width="{aw:.1f}" height="22" rx="2" fill="{fill}"/>')
        out.append(
            f'  <text x="{acc_x + acc_w + 54:.0f}" y="{y + 15.5}" text-anchor="end" font-family="{MONO}" '
            f'font-size="12.8" font-weight="700" fill="{PALETTE["teal"] if winner else PALETTE["ink"]}">'
            f'{row["accuracy"]:.1f}%</text>'
        )
        cost = row.get('cost')
        if cost is None:
            out.append(
                f'  <text x="{cost_x:.0f}" y="{y + 15.5}" font-family="{MONO}" font-size="11.8" '
                f'fill="{PALETTE["subtle"]}">{esc(row.get("costLabel", "Not shown"))}</text>'
            )
        else:
            cw = max(8.0, (float(cost) / max_cost) * cost_w)
            out.append(f'  <rect x="{cost_x:.0f}" y="{y}" width="{cost_w:.0f}" height="22" rx="2" fill="{PALETTE["surface"]}"/>')
            out.append(f'  <rect x="{cost_x:.0f}" y="{y}" width="{cw:.1f}" height="22" rx="2" fill="{fill}"/>')
            out.append(
                f'  <text x="{w - 32}" y="{y + 15.5}" text-anchor="end" font-family="{MONO}" '
                f'font-size="12.8" font-weight="700" fill="{PALETTE["teal"] if winner else PALETTE["ink"]}">'
                f'{esc(row["costLabel"])}</text>'
            )

    fy = h - 21
    out.append(f'  <line x1="32" y1="{fy - 16}" x2="{w - 32}" y2="{fy - 16}" stroke="{PALETTE["line"]}" stroke-width="1"/>')
    out.append(
        f'  <text x="32" y="{fy}" font-family="{SANS}" font-size="11" fill="{PALETTE["subtle"]}">'
        f'{esc(spec["footer"])}</text>'
    )
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def render_spec(spec: dict) -> str:
    kind = spec.get('kind', 'diagram')
    if kind == 'diagram':
        return render_diagram(spec)
    if kind == 'capacity-chart':
        return render_capacity_chart(spec)
    if kind == 'cold-start-chart':
        return render_cold_start_chart(spec)
    if kind == 'decision-chart':
        return render_decision_chart(spec)
    raise ValueError(f'Unknown diagram spec kind: {kind!r}')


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
        spec = json.loads(sp.read_text(encoding='utf-8'))
        svg = render_spec(spec)
        out_path = OUT_DIR / f'{sp.stem}.svg'
        if args.check:
            current = out_path.read_text(encoding='utf-8') if out_path.is_file() else None
            if current != svg:
                stale.append(out_path.name)
        else:
            out_path.write_text(svg, encoding='utf-8')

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
