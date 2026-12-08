#!/usr/bin/env python3
"""Generate the monochrome profile SVGs from assets/profile-data.json.

Light variants go to assets/, dark variants to assets/dark/. Every SVG paints
its own background, so nothing depends on the page behind it. Text is real
<text>, so it stays selectable and readable to screen readers.
"""
import json
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
DATA = ASSETS / 'profile-data.json'

W = 1000
PAD = 40
MONO = 'ui-monospace,SFMono-Regular,SF Mono,Menlo,Consolas,Liberation Mono,monospace'
SANS = '-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif'

LIGHT = dict(paper='#FFFFFF', ink='#0B0B0C', rule='#D8D8DC', muted='#6B6B72',
             faint='#9A9AA2', ghost='#F1F1F3')
DARK = dict(paper='#0D1117', ink='#E6EDF3', rule='#2A313B', muted='#8B949E',
            faint='#6E7681', ghost='#161B22')

# Six tones for the language bar, darkest first, per theme.
TONES = {
    'light': ['#0B0B0C', '#3A3A40', '#5C5C64', '#8A8A92', '#B4B4BC', '#D8D8DC'],
    'dark': ['#E6EDF3', '#B6BEC8', '#8B949E', '#656E79', '#454D57', '#2A313B'],
}


def t(x, y, s, size=12, fill='ink', weight=400, spacing=0, anchor='start',
      font=MONO, opacity=None):
    o = f' opacity="{opacity}"' if opacity is not None else ''
    sp = f' letter-spacing="{spacing}"' if spacing else ''
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="var(--{fill})" text-anchor="{anchor}"{sp}{o}>'
            f'{escape(s)}</text>')


def line(x1, y1, x2, y2, stroke='rule', width=1, opacity=None):
    o = f' opacity="{opacity}"' if opacity is not None else ''
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="var(--{stroke})" stroke-width="{width}"{o}/>')


def rect(x, y, w, h, stroke='rule', fill='none', width=1):
    f = 'none' if fill == 'none' else f'var(--{fill})'
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" '
            f'stroke="var(--{stroke})" stroke-width="{width}"/>')


def corners(x, y, w, h, size=10):
    out = []
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1),
                           (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        out.append(line(cx, cy, cx + dx * size, cy, 'ink'))
        out.append(line(cx, cy, cx, cy + dy * size, 'ink'))
    return ''.join(out)


def ring(cx, cy, r, pct, label, value, size=26):
    import math
    circ = 2 * math.pi * r
    on = circ * max(0.0, min(1.0, pct))
    caption = t(cx, cy + size * 0.36 + 15, label, 7, 'faint', spacing=1,
                anchor='middle') if label else ''
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="var(--rule)" stroke-width="2"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="var(--ink)" stroke-width="2" '
        f'stroke-linecap="butt" stroke-dasharray="{on:.1f} {circ - on:.1f}" '
        f'transform="rotate(-90 {cx} {cy})"/>'
        + t(cx, cy + size * 0.36 - (6 if label else 0), value, size=size, weight=700,
            anchor='middle', font=SANS)
        + caption
    )


def svg(name, height, body, theme, label):
    palette = LIGHT if theme == 'light' else DARK
    variables = ';'.join(f'--{k}:{v}' for k, v in palette.items())
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" '
           f'width="{W}" height="{height}" role="img" aria-label="{escape(label)}">'
           f'<g style="{variables}">'
           f'<rect width="{W}" height="{height}" fill="var(--paper)"/>'
           f'{body}</g></svg>\n')
    directory = ASSETS if theme == 'light' else ASSETS / 'dark'
    directory.mkdir(parents=True, exist_ok=True)
    (directory / name).write_text(out)


def thousands(n):
    return f'{n:,}'


def pretty(iso):
    if not iso:
        return '--'
    d = date.fromisoformat(iso)
    return d.strftime('%d %b %Y').lstrip('0')


LOCATION = 'HIKKADUWA, LK · 6.14 N'

BIO = [
    'Software Engineering undergraduate at the Informatics Institute of Technology, Colombo, on the',
    'University of Westminster degree. I write backend and full-stack systems, native macOS apps in Swift,',
    'and Python ML pipelines. Most of my own time goes into retrieval, evaluation, and getting LLM',
    'features to behave predictably instead of impressively.',
]

ROWS = [
    ('FOCUS', 'BACKEND · FULL-STACK · APPLIED ML · NATIVE macOS'),
    ('BUILDING', 'GURUGE CINNAMON · AURAMAC · SUBLANKA · PETTAH FINDER'),
    ('ALSO', 'PEBBLE — AN EDUCATIONAL VIDEO BRAND WHOSE ANIMATION IS GENERATED IN CODE'),
    ('STUDY', 'SOFTWARE ENGINEERING, UNIVERSITY OF WESTMINSTER (IIT COLOMBO)'),
]

CLUSTERS = [
    ('PRODUCT', ['guruge-cinnamon', 'production-tracker', 'pettah-finder']),
    ('TOOLS', ['auramac', 'sublanka', 'yt2ascii']),
    ('AI / ML', ['llm-reliability-lab', 'actionvision', 'vivoassist', 'network-ml-lab']),
    ('PLATFORM', ['flowforge', 'devpulse', 'gedara']),
    ('MEDIA', ['pebble-studio', 'cartoon-shorts', 'long-videos']),
]

PROJECTS = [
    ('GURUGE CINNAMON', 'gurugecinnamon.site', [
        'Multilingual storefront for a Ceylon cinnamon business: product discovery, direct ordering and export',
        'enquiries, with a separate admin console and API. A production tracker records daily output and',
        'per-worker figures for the people actually running the operation.',
    ], 'NEXT.JS · TYPESCRIPT · EXPRESS · MONGODB · PYTHON'),
    ('AURAMAC', 'github.com/gurugetnm/AuraMac', [
        'Native macOS lighting control for the wired ASUS ROG Strix Impact P303. A SwiftUI workspace with',
        'Lighting Studio, Presets and Audio Sync, where system audio drives six reactive modes off a live FFT',
        'spectrum. Audio is analysed in memory and never recorded. Ships as a downloadable DMG, v0.2.0.',
    ], 'SWIFT · SWIFTUI · CORE AUDIO · ACCELERATE · APPLE SILICON · GPL-3.0'),
    ('LLM RELIABILITY LAB', 'github.com/gurugetnm/llm-reliability-lab', [
        'Local-first lab for comparing models, prompts, RAG configurations, embedding models and retrieval',
        'strategies against each other, with the tracking, tracing and evaluation that comparison needs.',
        'Experiment and evaluation workflows run; the RAG engine is still open.',
    ], 'PYTHON · FASTAPI · NEXT.JS · POSTGRESQL · DOCKER'),
    ('SUBLANKA', 'github.com/gurugetnm/sublanka', [
        'Sinhala-first Chrome extension that finds, translates and plays synchronized Sinhala subtitles over',
        'web video. Milestone 4 adds English to Sinhala machine translation that keeps every cue timing, with',
        'preview, editing and SRT or WebVTT export.',
    ], 'TYPESCRIPT · REACT · VITE · CHROME EXTENSION · GOOGLE CLOUD TRANSLATION'),
    ('PETTAH FINDER', 'github.com/gurugetnm/pettah-finder', [
        'Map-first public shopping guide for Pettah, Colombo. Search products, aliases, categories and street',
        'names, browse verified shops and open directions. No accounts, no dashboard, no separate backend.',
    ], 'NEXT.JS · REACT · TYPESCRIPT · TAILWIND · LEAFLET'),
    ('ACTIONVISION', 'github.com/gurugetnm/human-action-recognition', [
        'Human action recognition from video on the UCF101 dataset: frame sampling, CNN feature extraction,',
        'temporal modelling, a REST API and a demo UI. Educational, and deliberately not a surveillance or',
        'safety system.',
    ], 'PYTHON · PYTORCH · OPENCV · UCF101'),
]

STACK = [
    ('LANGUAGES', 'Python · TypeScript · Swift · Java · Dart · SQL'),
    ('FRONTEND', 'React · Next.js · Tailwind · Vite · SwiftUI · Flutter'),
    ('BACKEND', 'FastAPI · Express · Node.js · Spring Boot'),
    ('DATA', 'PostgreSQL · pgvector · MongoDB · ChromaDB · Firebase'),
    ('ML & AI', 'PyTorch · scikit-learn · OpenCV · LlamaIndex · LangGraph · Azure OpenAI'),
    ('PLATFORM', 'Docker · Azure · Vercel · GitHub Actions · Git'),
]

FOOTER = [
    'Shipping AuraMac releases, extending SubLanka past translation, and reading about retrieval evaluation.',
    'Open to backend, full-stack and applied ML work.',
]


def build_header(data, theme):
    height = 300
    b = [corners(PAD, 24, W - 2 * PAD, height - 72)]
    b.append(t(PAD + 18, 50, 'PROFILE / INDEX', 9, 'faint', spacing=3))
    b.append(t(W - PAD - 18, 50, LOCATION, 9, 'faint', spacing=3, anchor='end'))
    b.append(line(PAD, 64, W - PAD, 64))
    b.append(t(PAD + 18, 140, 'Thevindu Guruge', 54, 'ink', weight=700, font=SANS, spacing=-1))
    b.append(t(PAD + 18, 172, 'SOFTWARE ENGINEERING UNDERGRADUATE  ·  BACKEND, FULL-STACK & APPLIED ML',
               12, 'muted', spacing=1))
    b.append(t(PAD + 18, 196, 'IIT COLOMBO  ·  UNIVERSITY OF WESTMINSTER', 11, 'faint', spacing=1))
    b.append(line(PAD, 220, W - PAD, 220))
    cells = [
        f"{data['repositories']['public_nonfork']} PUBLIC REPOSITORIES",
        f"{thousands(data['this_year']['contributions'])} CONTRIBUTIONS IN {data['this_year']['year']}",
        f"{data['streaks']['active_days']} ACTIVE DAYS",
        f"SINCE {pretty(data['joined']).upper()}",
    ]
    span = (W - 2 * PAD) / len(cells)
    for i, cell in enumerate(cells):
        b.append(t(PAD + 18 + i * span, 248, cell, 10, 'muted', spacing=2))
        if i:
            b.append(line(PAD + i * span, 220, PAD + i * span, 264))
    b.append(line(PAD, 264, W - PAD, 264))
    return height, ''.join(b)


def build_section(number, title, theme):
    height = 92
    b = [t(PAD, 62, number, 44, 'muted', weight=700, font=SANS, opacity=0.55)]
    b.append(t(PAD + 72, 56, title, 13, 'ink', spacing=5, weight=700))
    start = PAD + 72 + len(title) * 13 * 0.6 + 5 * len(title) + 24
    b.append(line(start, 51, W - PAD - 70, 51))
    b.append(t(W - PAD, 55, f'//{number}', 10, 'faint', spacing=2, anchor='end'))
    return height, ''.join(b)


def build_whoami(data, theme):
    height = 240
    b = []
    y = 34
    for row in BIO:
        b.append(t(PAD, y, row, 12.5, 'ink'))
        y += 22
    y += 12
    for label, value in ROWS:
        b.append(t(PAD, y, label, 10, 'faint', spacing=2))
        b.append(t(PAD + 110, y, value, 11, 'muted', spacing=1))
        y += 24
    b.append(line(PAD, height - 24, W - PAD, height - 24))
    return height, ''.join(b)


def build_map(data, theme):
    height = 330
    b = []
    cx, cw = W / 2, 200
    b.append(rect(cx - cw / 2, 26, cw, 40, 'ink'))
    b.append(t(cx, 51, 'THEVINDU.SYS', 13, 'ink', weight=700, spacing=2, anchor='middle'))
    b.append(line(cx, 66, cx, 104, 'rule'))
    slot = (W - 2 * PAD) / len(CLUSTERS)
    centers = [PAD + slot / 2 + i * slot for i in range(len(CLUSTERS))]
    b.append(line(centers[0], 104, centers[-1], 104))
    for center, (name, children) in zip(centers, CLUSTERS):
        b.append(line(center, 104, center, 132))
        bw = slot - 28
        b.append(rect(center - bw / 2, 132, bw, 34))
        b.append(t(center, 154, name, 11, 'ink', weight=700, spacing=2, anchor='middle'))
        y = 188
        for child in children:
            b.append(t(center, y, child, 9.5, 'muted', anchor='middle'))
            y += 18
        b.append(line(center, 166, center, 174, 'rule'))
    b.append(line(PAD, height - 36, W - PAD, height - 36))
    b.append(t(PAD, height - 16, f"{data['repositories']['total_nonfork']} REPOSITORIES "
               f"· {data['repositories']['public_nonfork']} PUBLIC "
               f"· {data['repositories']['private_nonfork']} PRIVATE", 9, 'faint', spacing=2))
    b.append(t(W - PAD, height - 16, 'SOURCE / DATA IN MOTION', 9, 'faint', spacing=2, anchor='end'))
    return height, ''.join(b)


def build_projects(data, theme):
    step = 132
    height = len(PROJECTS) * step + 20
    b = []
    y = 34
    for i, (name, link, lines, tech) in enumerate(PROJECTS, start=1):
        b.append(t(PAD, y, f'{i:02d}', 12, 'faint', weight=700, spacing=1))
        b.append(t(PAD + 36, y, name, 16, 'ink', weight=700, spacing=1))
        b.append(t(W - PAD, y, link, 10, 'faint', anchor='end'))
        y += 24
        for row in lines:
            b.append(t(PAD + 36, y, row, 12, 'muted'))
            y += 20
        y += 6
        b.append(t(PAD + 36, y, tech, 9.5, 'faint', spacing=2))
        y += 20
        if i < len(PROJECTS):
            b.append(line(PAD, y, W - PAD, y))
        y = 34 + i * step
    return height, ''.join(b)


def build_stack(data, theme):
    height = len(STACK) * 34 + 50
    b = [line(PAD, 20, W - PAD, 20)]
    y = 48
    for label, items in STACK:
        b.append(t(PAD, y, label, 10, 'faint', spacing=2))
        b.append(t(PAD + 130, y, items, 12.5, 'ink'))
        y += 34
    b.append(line(PAD, height - 22, W - PAD, height - 22))
    return height, ''.join(b)


def language_split(data, top=6):
    items = list(data['languages_by_bytes'].items())
    total = sum(v for _, v in items) or 1
    head = items[:top]
    rest = sum(v for _, v in items[top:])
    split = [(name, value / total) for name, value in head]
    if rest:
        split.append(('Other', rest / total))
    return split


def build_stats(data, theme):
    height = 250
    tones = TONES[theme]
    year = data['this_year']
    b = [rect(PAD, 20, W - 2 * PAD, height - 48)]
    mid = W / 2
    b.append(line(mid, 20, mid, height - 28))

    b.append(t(PAD + 24, 50, f'GITHUB STATS · {year["year"]}', 11, 'ink', weight=700, spacing=3))
    b.append(line(PAD + 24, 62, mid - 24, 62))
    rows = [
        ('CONTRIBUTIONS', thousands(year['contributions'])),
        ('COMMITS', thousands(year['commits'])),
        ('PULL REQUESTS', thousands(year['pull_requests'])),
        ('CODE REVIEWS', thousands(year['reviews'])),
        ('REPOSITORIES WORKED IN', thousands(year['repositories_contributed_to'])),
    ]
    y = 88
    for label, value in rows:
        b.append(t(PAD + 24, y, label, 10.5, 'muted', spacing=1))
        b.append(t(mid - 170, y, value, 12, 'ink', weight=700, anchor='end'))
        y += 26
    active = data['streaks']['active_days']
    b.append(ring(mid - 92, 136, 46, active / 365, 'ACTIVE DAYS', str(active), size=24))

    b.append(t(mid + 24, 50, 'MOST USED LANGUAGES', 11, 'ink', weight=700, spacing=3))
    b.append(line(mid + 24, 62, W - PAD - 24, 62))
    split = language_split(data)
    bar_x, bar_w, bar_y = mid + 24, (W - PAD - 24) - (mid + 24), 84
    x = bar_x
    for i, (_, share) in enumerate(split):
        w = bar_w * share
        b.append(f'<rect x="{x:.1f}" y="{bar_y}" width="{max(w, 0.6):.1f}" height="14" '
                 f'fill="{tones[i % len(tones)]}"/>')
        x += w
    b.append(rect(bar_x, bar_y, bar_w, 14, 'rule'))
    col_w = bar_w / 2
    for i, (name, share) in enumerate(split):
        cx = bar_x + (i % 2) * col_w
        cy = 126 + (i // 2) * 24
        b.append(f'<rect x="{cx}" y="{cy - 8}" width="9" height="9" '
                 f'fill="{tones[i % len(tones)]}" stroke="var(--rule)" stroke-width="0.5"/>')
        b.append(t(cx + 16, cy, f'{name} {share * 100:.1f}%', 10.5, 'muted'))
    b.append(t(PAD, height - 8, f'BY BYTES ACROSS {data["repositories"]["public_nonfork"]} '
               f'PUBLIC NON-FORK REPOSITORIES', 9, 'faint', spacing=2))
    b.append(t(W - PAD, height - 8, f'UPDATED {data["generated_utc"][:10]}', 9, 'faint',
               spacing=2, anchor='end'))
    return height, ''.join(b)


def build_streak(data, theme):
    height = 230
    streaks, all_time = data['streaks'], data['all_time']
    b = [rect(PAD, 20, W - 2 * PAD, height - 48)]
    third = (W - 2 * PAD) / 3
    for i in (1, 2):
        b.append(line(PAD + third * i, 44, PAD + third * i, height - 52))
    centers = [PAD + third / 2 + third * i for i in range(3)]

    b.append(t(centers[0], 110, thousands(all_time['contributions']), 44, 'ink',
               weight=700, anchor='middle', font=SANS))
    b.append(t(centers[0], 140, 'TOTAL CONTRIBUTIONS', 11, 'muted', spacing=2, anchor='middle'))
    b.append(t(centers[0], 164, f'{pretty(data["joined"]).upper()} · PRESENT', 9.5, 'faint',
               spacing=1, anchor='middle'))

    current = streaks['current_days']
    b.append(ring(centers[1], 92, 36, min(current / max(streaks['longest_days'], 1), 1.0),
                  '', str(current), size=28))
    b.append(t(centers[1], 140, 'CURRENT STREAK', 11, 'ink', weight=700, spacing=2, anchor='middle'))
    rng = streaks['current_range']
    b.append(t(centers[1], 164, f'{pretty(rng[0]).upper()} · {pretty(rng[1]).upper()}'
               if rng[0] else 'NO ACTIVE STREAK', 9.5, 'faint', spacing=1, anchor='middle'))

    b.append(t(centers[2], 110, str(streaks['longest_days']), 44, 'ink',
               weight=700, anchor='middle', font=SANS))
    b.append(t(centers[2], 140, 'LONGEST STREAK', 11, 'muted', spacing=2, anchor='middle'))
    lrng = streaks['longest_range']
    b.append(t(centers[2], 164, f'{pretty(lrng[0]).upper()} · {pretty(lrng[1]).upper()}'
               if lrng[0] else '--', 9.5, 'faint', spacing=1, anchor='middle'))

    b.append(t(PAD, height - 8, 'DAYS COUNTED IN UTC · TODAY COUNTS ONCE IT HAS COMMITS',
               9, 'faint', spacing=2))
    b.append(t(W - PAD, height - 8, f'UPDATED {data["generated_utc"][:10]}', 9, 'faint',
               spacing=2, anchor='end'))
    return height, ''.join(b)


def build_footer(data, theme):
    height = 150
    b = [line(PAD, 24, W - PAD, 24)]
    b.append(t(PAD, 56, 'CURRENTLY', 10, 'faint', spacing=3))
    y = 56
    for row in FOOTER:
        b.append(t(PAD + 130, y, row, 12.5, 'ink'))
        y += 22
    b.append(line(PAD, 108, W - PAD, 108))
    b.append(t(PAD, 132, 'THEVINDUGURUGE.SITE', 10, 'muted', spacing=2))
    b.append(t(W / 2, 132, 'GURUGETNM@GMAIL.COM', 10, 'muted', spacing=2, anchor='middle'))
    b.append(t(W - PAD, 132, 'IN/THEVINDU-GURUGE', 10, 'muted', spacing=2, anchor='end'))
    return height, ''.join(b)


def build_link(label, theme):
    width, height = max(150, len(label) * 9 + 40), 36
    palette = LIGHT if theme == 'light' else DARK
    variables = ';'.join(f'--{k}:{v}' for k, v in palette.items())
    body = (rect(0.5, 0.5, width - 1, height - 1, 'ink')
            + t(width / 2, height / 2 + 4, label, 11, 'ink', weight=700,
                spacing=3, anchor='middle'))
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
           f'width="{width}" height="{height}" role="img" aria-label="{escape(label)}">'
           f'<g style="{variables}"><rect width="{width}" height="{height}" fill="var(--paper)"/>'
           f'{body}</g></svg>\n')
    return out


SECTIONS = [('01', 'WHOAMI'), ('02', 'SYSTEM MAP'), ('03', 'PROJECTS'),
            ('04', 'TELEMETRY'), ('05', 'STACK')]

BUILDERS = [
    ('header.svg', build_header, 'Thevindu Guruge, Software Engineering undergraduate'),
    ('whoami.svg', build_whoami, 'About Thevindu Guruge: focus, current work and study'),
    ('map.svg', build_map, 'System map of project clusters'),
    ('projects.svg', build_projects, 'Six selected projects with their stacks'),
    ('stats.svg', build_stats, 'GitHub statistics and most used languages'),
    ('streak.svg', build_streak, 'Total contributions, current streak and longest streak'),
    ('stack.svg', build_stack, 'Technical stack by category'),
    ('footer.svg', build_footer, 'Current work and contact details'),
]


def main():
    data = json.loads(DATA.read_text())
    for theme in ('light', 'dark'):
        for name, builder, label in BUILDERS:
            height, body = builder(data, theme)
            svg(name, height, body, theme, label)
        for number, title in SECTIONS:
            height, body = build_section(number, title, theme)
            svg(f's{number}.svg', height, body, theme, f'Section {number}: {title}')
        for key, label in (('portfolio', 'PORTFOLIO'), ('linkedin', 'LINKEDIN'), ('email', 'EMAIL')):
            directory = ASSETS if theme == 'light' else ASSETS / 'dark'
            directory.mkdir(parents=True, exist_ok=True)
            (directory / f'link-{key}.svg').write_text(build_link(label, theme))
    print(f'built {len(BUILDERS) + len(SECTIONS) + 3} assets per theme')


if __name__ == '__main__':
    main()
