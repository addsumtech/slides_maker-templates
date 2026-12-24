# slides.addsumtech.com — slide-maker template library

The bilingual website for [slide-maker](https://github.com/addsumtech/slides_maker), served by GitHub Pages at <https://slides.addsumtech.com>.

The home page introduces the workflow with a video, followed by 30 template styles. Each style has two palettes, seven page previews and a copyable prompt. The library data and media live in `languages/` and are exported from the main repository's style registry.

The library has two views. The first shows the cover of a finished deck made with each template; `?view=templates` shows the template pages. `showcase/catalog.json` names the 30 decks. A deck marked `play` there opens in `deck.html`, where it runs click by click with the speaker's script, and can be downloaded. `tools/build_showcase.py` draws those pages and the covers from the finished `.pptx` files.

After the template library come twelve example decks (`#examples`), each in English and Chinese. Templates set the look; the example decks show what a finished deck contains, such as charts, tables, timelines and diagrams. Each one can be flipped through in `viewer.html` or downloaded as a `.pptx`. Their files are in `templates/decks/`, their list is in `decks.js`, and their cover images are in `docs/assets/screenshots/`.

The skill, agents, scripts and installation instructions live in the [main repository](https://github.com/addsumtech/slides_maker).

## Usage analytics

The site sends event names to Addsum’s aggregate counter only on the production host. It respects Global Privacy Control, Do Not Track and earlier refusals. It sends no page URL, referrer, text or visitor ID, and uses no analytics cookies. A per-tab timestamp lets the first page view after 30 minutes of inactivity count as a new visit. Without session storage, views still count but visits cannot be estimated. Visit counts do not measure unique visitors.

The English and Chinese home pages, the deck viewer and `deck.html` load `/analytics.js`. Switching languages counts as a new view. Searching, opening a template and moving between slides keep the same page. The legacy `/languages/` redirect has no counter. `template_copy` records a successful copy and `deck_download` records a PowerPoint download click.
