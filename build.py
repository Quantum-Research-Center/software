#!/usr/bin/env python3
"""Build the tools and games of the Quantum Research Center, served at <site>/software/.

    python3 build.py                  write the pages beside their sources, and qrc.json
    python3 build.py --publish _site  then copy what is served (pages, scripts, styles, qrc.json) to _site
    python3 build.py --shell PATH|URL the site's frame (default: ../quantumresearchcenter/assets/shell.json, else the live site)

Pages are build output and are not committed. qrc.json is this repository's manifest: every page it serves, with
the places of the quantum map each tool or game is about; the site reads it for the map and its link checks.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
import shell  # noqa: E402
from tools import figure_svg, render_tools  # noqa: E402
from games import render_games  # noqa: E402

SERVED = ('index.html', 'qrc.json', 'part.json', 'sitemap.xml', 'tools/', 'games/')
SUFFIXES = {'.html', '.js', '.css', '.json', '.xml'}


def stamp(source, text):
    """Add ?v=<content hash> to this repository's own scripts and stylesheets, so each deploy fetches what it expects."""
    def one(m):
        target = (ROOT / source).parent / m.group(2)
        return f'{m.group(1)}="{m.group(2)}?v={hashlib.sha256(target.read_bytes()).hexdigest()[:10]}"' if target.is_file() else m.group(0)
    return re.sub(r'(href|src)="((?![a-z]+:)[^"?#]+\.(?:css|js))"', one, text)


def manifest(pages):
    """qrc.json, contract 1: the pages this repository serves, relative to its folder on the site."""
    tools = json.loads((ROOT / 'content/tools.json').read_text())['tools']
    games = json.loads((ROOT / 'content/games.json').read_text())['games']
    items = [{'href': 'index.html', 'title': 'Tools and games', 'kind': 'list'}]
    items += [{'href': t['href'], 'title': t['title'], 'kind': 'tool', 'summary': t['summary'], 'places': t.get('places', []),
               'scale': t['scale']} for t in tools]
    items += [{'href': g['href'], 'title': g['title'], 'kind': 'game', 'summary': g['summary'], 'places': g.get('places', [])} for g in games]
    missing = sorted(set(i['href'] for i in items) - set(pages))
    if missing:
        raise SystemExit('pages in the manifest that were not built: ' + ', '.join(missing))
    return {'contract': 1, 'component': 'software', 'mount': shell.MOUNT, 'title': 'Tools', 'front': 'index.html', 'pages': items,
            'files': ['tools/tools.css', 'part.json', 'sitemap.xml']}


def build(frame):
    pages = {}

    def write(source, title, description, body, assets='', **_):
        pages[source] = stamp(source, shell.page(frame, source, title, description, body, assets))

    render_tools(ROOT, write)
    render_games(ROOT, write)
    for source, text in pages.items():
        (ROOT / source).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / source).write_text(text)
    built = manifest(pages)
    (ROOT / 'qrc.json').write_text(json.dumps(built, indent=1, ensure_ascii=False) + '\n')
    (ROOT / 'part.json').write_text(json.dumps(part(built, pages), ensure_ascii=False, separators=(',', ':')) + '\n')
    (ROOT / 'sitemap.xml').write_text(sitemap(built, frame['site']['url']))
    return pages


def part(built, pages):
    """part.json, contract 1: what the site reads from the tools in the reader's browser, so that a new or changed tool
    reaches the site's landing page, search and bar menu without a build of the site.

        pages:   [[title, site path, kind, context, [place ids]]]  every page
        menu:    [[label, site path, note]]                       the front page's two parts, then the front page
        figures: {site path: [scale, svg]}                        each tool's own drawing as a still, as the Tools page
                 shows it, so the landing page shows the tool rather than a picture of it
        css:     the stylesheet the drawings need (site path, with its content version)
    """
    site = lambda href: f'{shell.MOUNT}/{href}'
    kinds = {'tool': 'Tool', 'game': 'Game', 'list': 'Tools'}
    entries = [[p['title'], site(p['href']), kinds[p['kind']], '', p.get('places', [])] for p in built['pages']]
    tools = json.loads((ROOT / 'content/tools.json').read_text())['tools']
    css = ROOT / 'tools/tools.css'
    return {'contract': 1, 'part': 'software', 'pages': entries,
            'menu': [['Visualizations', site('index.html#visualizations'), ''], ['Games', site('index.html#games'), ''],
                     ['All tools and games', site('index.html'), '']],
            'figures': {site(t['href']): [t['scale'], figure_svg(pages[t['href']], t['figure'])] for t in tools},
            'css': f"{site('tools/tools.css')}?v={hashlib.sha256(css.read_bytes()).hexdigest()[:10]}"}


def sitemap(built, base):
    """sitemap.xml: the tools' and games' pages, which the site's sitemap index lists with the other parts'."""
    from html import escape
    urls = ''.join(f'<url><loc>{escape(base.rstrip("/"))}/{shell.MOUNT}/{escape(p["href"].removesuffix("index.html"))}</loc></url>'
                   for p in built['pages'])
    return '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + '</urlset>\n'


def publish(target):
    target = Path(target)
    if target.exists():
        shutil.rmtree(target)
    for entry in SERVED:
        for path in ([ROOT / entry] if not entry.endswith('/') else sorted((ROOT / entry).rglob('*'))):
            if path.is_file() and path.suffix in SUFFIXES:
                (target / path.relative_to(ROOT)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target / path.relative_to(ROOT))
    (target / '.nojekyll').write_text('')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--shell', help="the site's frame, a path or a URL")
    parser.add_argument('--publish', metavar='DIR', help='after building, copy what is served to DIR')
    args = parser.parse_args()
    pages = build(shell.load(args.shell))
    print(f'Built {len(pages)} pages.')
    if args.publish:
        publish(args.publish)
        print(f'Published to {args.publish}.')


if __name__ == '__main__':
    main()
