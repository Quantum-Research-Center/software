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

SERVED = ('index.html', 'qrc.json', 'tools/', 'games/')
SUFFIXES = {'.html', '.js', '.css', '.json'}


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
    # Each tool with its own drawing as a still (as the Tools page shows it), styled by tools/tools.css, so the site's
    # landing page can show the tool rather than a picture of it.
    items += [{'href': t['href'], 'title': t['title'], 'kind': 'tool', 'summary': t['summary'], 'places': t.get('places', []),
               'scale': t['scale'], 'figure': figure_svg(pages[t['href']], t['figure'])} for t in tools]
    items += [{'href': g['href'], 'title': g['title'], 'kind': 'game', 'summary': g['summary'], 'places': g.get('places', [])} for g in games]
    missing = sorted(set(i['href'] for i in items) - set(pages))
    if missing:
        raise SystemExit('pages in the manifest that were not built: ' + ', '.join(missing))
    return {'contract': 1, 'component': 'software', 'mount': shell.MOUNT, 'title': 'Tools', 'front': 'index.html', 'pages': items,
            'files': ['tools/tools.css']}


def build(frame):
    pages = {}

    def write(source, title, description, body, assets='', **_):
        pages[source] = stamp(source, shell.page(frame, source, title, description, body, assets))

    render_tools(ROOT, write)
    render_games(ROOT, write)
    for source, text in pages.items():
        (ROOT / source).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / source).write_text(text)
    (ROOT / 'qrc.json').write_text(json.dumps(manifest(pages), indent=1, ensure_ascii=False) + '\n')
    return pages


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
