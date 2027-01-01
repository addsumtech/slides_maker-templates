<p align="center">
  <a href="https://slides.addsumtech.com/?lang=en#languages"><img src="docs/readme/banner-en.webp" alt="slide-maker template library. Browse all 38 PowerPoint templates." width="100%"></a>
</p>

<p align="center">
  <strong>English</strong> · <a href="README_CN.md"><strong>简体中文</strong></a>
</p>

The bilingual website for [slide-maker](https://github.com/addsumtech/slides_maker), served by GitHub Pages at <https://slides.addsumtech.com>.

The gallery at `#languages` keeps the 30 finished decks in catalog order, followed by eight more designs in the same grid. The `#examples` link jumps to the first of those eight. Their covers, player links and prompts follow the page language.

- `showcase/catalog.json` lists decks built with registered templates. `tools/build_showcase.py` prepares their covers, pages and native animation steps.
- `decks.js` lists the eight bilingual works. Their original slides and downloads live in `templates/decks/`. Run `python3 tools/build_examples.py` with the dependencies of `build_showcase.py` and `cwebp` to rebuild the covers, thumbnails and playback data for both editions. Full-size slides are read from the existing renders.
- `deck.html` plays every deck. It shows the original notes and click steps when available. Old `viewer.html` links redirect to the corresponding player or the gallery.
- `?view=templates#languages` shows the templates with two palettes and nine sample page types each. The media and registry in `languages/` are exported from the main repository.

Run `python3 tools/check_languages_page.py` to check desktop and mobile layouts in Chrome.

The skill, agents, scripts and installation instructions live in the [main repository](https://github.com/addsumtech/slides_maker).

## Usage analytics

The site sends event names to Addsum’s aggregate counter only on the production host. It respects Global Privacy Control, Do Not Track and earlier refusals. It sends no page URL, referrer, text or visitor ID, and uses no analytics cookies. A per-tab timestamp lets the first page view after 30 minutes of inactivity count as a new visit. Without session storage, views still count but visits cannot be estimated. Visit counts do not measure unique visitors.

The English and Chinese home pages and `deck.html` load `/analytics.js`. Switching languages counts as a new view. Searching, opening a template and moving between slides keep the same page. The legacy `/languages/` redirect has no counter. `template_copy` records a successful copy and `deck_download` records a PowerPoint download click.
