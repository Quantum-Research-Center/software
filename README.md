# Tools and games

The interactive models and games of the [Quantum Research Center](https://quantumresearch.center), served at
[quantumresearch.center/software/](https://quantumresearch.center/software/).

Each tool is a model you set and watch: a qubit on the Bloch sphere, two and three qubits with their entanglement, a symmetric
spin as a Majorana constellation. Each game is played by rules taken from a quantum effect, and its page says which rules are
physics and which are conventions of the game.

## Layout

| Path | What it holds |
|---|---|
| `content/tools.json`, `content/games.json` | the catalogue: title, summary, page, and the places of the quantum map each one models |
| `scripts/tools.py`, `scripts/games.py` | the pages: each tool's drawing is computed here, so a page shows a complete figure without JavaScript |
| `scripts/schmidt.py` | the Schmidt decomposition the two- and three-qubit tools draw |
| `scripts/shell.py` | the site's frame round every page (see below) |
| `tools/*.js`, `games/*.js`, `*.css` | the scripts that make each figure interactive, and their styles |
| `build.py` | writes the pages and `qrc.json`; `--publish _site` copies what is served |
| `tests/` | `python3 -m unittest discover -s tests` |

## How this repository joins the site

The site and this repository share two files and nothing else.

- **The frame, from the site.** The site publishes `assets/shell.json`, which contains its bar, footer, stylesheets and MathJax.
  `build.py` puts every page inside it. Locally it reads `../quantumresearchcenter/assets/shell.json`; on GitHub it reads the live
  site's copy. A change to the site's styles reaches these pages at once, since they load them from the site. A change to the bar
  reaches them at the next build: the daily workflow run, or any push.
- **The manifest, to the site.** `build.py` writes `qrc.json`: every page served here, with the places of the quantum map each tool
  or game is about. The site keeps a copy (`content/components/software.json`, refreshed by `python3 scripts/components.py fetch`). It
  uses that copy to place the tools on the map, list them on place pages, and check its links into this repository.
- **Read live by the site.** The build also writes `part.json` and `sitemap.xml`, which the site reads in the reader's browser: the tools figure on the site's landing page (each tool's own drawing, with `tools/tools.css`) and the tools in the bar's search and menu. A deploy of this repository reaches them at once, without a build of the site. The format is described in the site's `MAINTAINING.md` ("How the parts join").

## Building and previewing

```sh
python3 build.py                     # pages beside their sources, and qrc.json
python3 -m unittest discover -s tests
```

To see the pages inside the site, build the site and run `python3 scripts/components.py link` in its checkout. That links this
repository's folder as the site's `software/`, so a local server at the site's root serves both.

Code is under the Apache License 2.0 (`LICENSE`).
