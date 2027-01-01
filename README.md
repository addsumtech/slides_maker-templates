<p align="center">
  <a href="https://slides.addsumtech.com/?lang=en#languages"><img src="docs/readme/banner-en.webp" alt="slide-maker template library. Browse all 38 PowerPoint templates." width="100%"></a>
</p>

<p align="center">
  <strong>English</strong> · <a href="README_CN.md"><strong>简体中文</strong></a>
</p>

The [slide-maker template library](https://slides.addsumtech.com/?lang=en#languages) has 38 PowerPoint templates. You can preview each deck slide by slide or download the `.pptx` file and edit it in PowerPoint.

Once you’ve [installed slide-maker](https://github.com/addsumtech/slides_maker#quick-start), choose a design and click **Copy prompt**. Send the prompt and your own material to your AI assistant. You can also [browse sample slides](https://slides.addsumtech.com/?lang=en&view=templates#languages) to compare colors and layouts.

## Website maintenance

GitHub Pages serves the [English and Chinese site](https://slides.addsumtech.com/) from this repository. The [main repository](https://github.com/addsumtech/slides_maker) contains the slide-maker skill, agent configurations and scripts for creating presentations.

- [`tools/build_showcase.py`](tools/build_showcase.py) generates covers, slide images and animation data for the decks in [`showcase/catalog.json`](showcase/catalog.json).
- [`templates/decks/`](templates/decks/) contains the original PowerPoint files and full-size slide images for the English and Chinese editions listed in [`decks.js`](decks.js).
- [`deck.html`](deck.html) plays every deck. It shows speaker notes and lets you step through animations when available. Old `viewer.html` links redirect to the corresponding deck or the gallery.
- [`languages/`](languages/) contains the template catalog and preview images exported from the main repository. The samples show two color palettes and nine slide types.

Run these commands from the repository root.

- `python3 tools/build_examples.py` rebuilds covers, thumbnails and playback data for the bilingual decks in `decks.js` using the existing full-size slide images. Install `PyMuPDF`, `numpy`, `Pillow`, `python-pptx` and the `cwebp` command-line tool first.
- `python3 tools/check_languages_page.py` checks the desktop and mobile layouts in Chrome or Chromium.

## Usage analytics

The site sends event names to Addsum’s aggregate counter only on the production host. It respects Global Privacy Control, Do Not Track and earlier refusals. It sends no page URL, referrer, text or visitor ID, and uses no analytics cookies. A per-tab timestamp lets the first page view after 30 minutes of inactivity count as a new visit. Without session storage, views still count but visits cannot be estimated. Visit counts do not measure unique visitors.

The English and Chinese home pages and `deck.html` load `/analytics.js`. Switching languages counts as a new view. Searching, opening a template and moving between slides keep the same page. The legacy `/languages/` redirect has no counter. `template_copy` records a successful copy and `deck_download` records a PowerPoint download click.
