/* The template library at #languages. Data and media are exported from the main repository's style registry.
   The home page calls window.slideMakerLibrary.setLang(lang) when its language changes. */
(function () {
  'use strict';
  var BASE = '/languages/';           // library.json and its media stay where the exporter writes them
  var HASH = 'vl-';                   // #vl-<id> opens a language (a bare #<id> could be any section of the page)
  var FEATURED = ['editorial', 'poster', 'ink', 'circuit'];   // first in the template view
  var DECKS = '/showcase/';           // catalog.json: the finished deck behind each template; <id>/: one that can be played

  var T = {
    en: {
      searchLabel: 'Search templates',
      all: 'All', imageLed: 'With images', drawn: 'No images needed', view: 'Show', viewDecks: 'Finished decks', viewTemplates: 'Template pages',
      imageCredits: 'Image credits',
      langLabel: 'Switch the page to Chinese',
      decks: {
        search: 'Search by design, topic or occasion',
        count: function (n, t) { return n === t ? t + ' designs' : n + ' of ' + t; },
        headline: function (n) { return n + ' reusable PowerPoint designs'; },
        lede: 'Open any deck to play it slide by slide or download the PPTX to edit in PowerPoint. When you find a design you like, click “Copy prompt” and send it to your AI assistant along with your material.'
      },
      templates: {
        search: 'Search by name or topic',
        headline: function (n) { return 'Choose from ' + n + ' templates'; },
        lede: 'Every template includes two palettes and nine page types, with matching typography and charts. ' +
          'Preview the pages, choose a palette, then paste the prompt into your AI assistant with slide-maker installed and provide your material.'
      },
      count: function (n, t) { return n === t ? t + ' templates' : n + ' of ' + t; },
      empty: function (q) { return q ? 'No design matches “' + q + '”.' : 'No designs in this category yet.'; },
      clear: 'Clear filters', copyPrompt: 'Copy prompt', details: 'See all pages', copied: 'Copied',
      copyFailed: 'Copy failed — open the template and select the text',
      pagesH: 'Nine page types', pagesNote: 'Click a page for a full-size view. These previews use the same text across templates, so you can compare their layouts.',
      notRendered: 'The page renders for this ground are not exported yet; the sample sheets below show the look.',
      sheetsH: 'Sample pages in both palettes', sheetsNote: 'See how this template looks with content suited to its style.',
      useH: 'How to use it', prompt: 'Paste this prompt into your AI assistant with slide-maker installed, and provide your material.', ground: 'Palette', close: 'Close',
      enlarge: 'Enlarge', original: 'Open original image', loadFail: 'The library could not be loaded.',
      loading: 'Loading templates…', retry: 'Retry loading templates'
    },
    zh: {
      searchLabel: '搜索模板',
      imageCredits: '图片来源',
      all: '全部', imageLed: '搭配图片', drawn: '无需配图', view: '显示', viewDecks: '看作品', viewTemplates: '看模板',
      langLabel: '切换为英文页面',
      decks: {
        search: '搜索设计、主题或场合',
        headline: function (n) { return n + ' 套可复用的 PPT 设计'; },
        lede: '点开任意一套，就能逐页播放，也可以下载 PPTX 在 PowerPoint 里编辑。看中哪套，就点「复制提示词」，把提示词和自己的材料一起发给 AI 助手。'
      },
      templates: {
        search: '搜索模板名称或主题',
        headline: function (n) { return n + ' 套模板，选一套开始'; },
        lede: '每套都有两种配色、九类页面，以及配套的字体和图表。点开样张看完整页面，选好配色后复制提示词，粘贴到已安装 slide-maker 的 AI 助手中，并提供你的材料。'
      },
      count: function (n, t) { return n === t ? '共 ' + t + ' 套' : n + ' / ' + t + ' 套'; },
      empty: function (q) { return q ? '没有匹配“' + q + '”的设计。' : '这一类暂时还没有。'; },
      clear: '清除筛选', copyPrompt: '复制提示词', details: '看全部页面', copied: '已复制',
      copyFailed: '复制失败，请打开这套模板手动选中文字',
      pagesH: '九种页面', pagesNote: '点击单页可查看高清图。每套模板使用同一份演示文字，方便在相同内容上比较画风。',
      notRendered: '这种底色的页面渲染还没有导出；下方的样张展示了它的外观。',
      sheetsH: '两种配色的样张', sheetsNote: '结合适合这套画风的题材，看看实际排版效果。',
      useH: '怎么用', prompt: '将提示词粘贴到已安装 slide-maker 的 AI 助手中，并提供你的材料。', ground: '配色', close: '关闭',
      enlarge: '放大查看', original: '查看原图', loadFail: '模板库加载失败。',
      loading: '正在加载模板…', retry: '重试加载模板'
    }
  };

  var state = { works: [], lang: 'en', view: 'decks', q: '', use: 'all', kind: 'all', ground: {}, lib: null, uses: [], credits: [], opener: null, zoomOpener: null, pushed: false };
  var $ = function (id) { return document.getElementById(id); };

  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'text') n.textContent = v;
      else if (k === 'on') Object.keys(v).forEach(function (e) { n.addEventListener(e, v[e]); });
      else if (k === 'style') n.setAttribute('style', v);
      else n.setAttribute(k, v === true ? '' : v);
    });
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return n;
  }
  function t(key) { var w = T[state.lang]; return w[state.view][key] || w[key]; }
  function L(obj) { return obj ? (obj[state.lang] || obj.en || '') : ''; }
  function templatePrompt(g) { return L(g.prompt).replace(/visual language/g, 'template').replace(/视觉语言/g, '模板'); }
  function hex(h) { return '#' + String(h || '').replace(/^#/, ''); }
  function asset(p) { return /^(?:[a-z]+:|\/)/i.test(p || '') ? p : BASE + p; }   // library.json paths are relative to it

  function pickLang() { return /^zh\b/i.test(document.documentElement.lang || '') ? 'zh' : 'en'; }   // the home page's

  function groundOf(x) {
    var id = state.ground[x.id];
    for (var i = 0; i < x.grounds.length; i++) if (x.grounds[i].id === id) return x.grounds[i];
    return x.grounds[0];
  }

  function copy(text, btn) {
    var old = btn.textContent, settled = false;
    function report(ok) {               // drawn on the button AND announced; never "Copied" for a copy that failed
      if (ok) document.dispatchEvent(new Event('template-copied'));
      var live = $('vlLive'), msg = ok ? t('copied') : t('copyFailed');
      btn.textContent = ok ? t('copied') : '✕';
      if (live) live.textContent = ok ? msg + ': ' + text : msg;
      setTimeout(function () { btn.textContent = old; }, ok ? 1400 : 2600);
    }
    function fallback() {
      var ta = el('textarea', { style: 'position:fixed;opacity:0;top:0;left:0' }), ok = false;
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      try { ok = document.execCommand('copy') === true; } catch (e) { ok = false; }
      ta.remove();
      report(ok);
    }
    function once(fn) { return function () { if (!settled) { settled = true; fn(); } }; }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(once(function () { report(true); }), once(fallback));
      setTimeout(once(fallback), 1000);   // a write that never settles (a permission prompt nobody answers) still ends
    } else fallback();
  }

  /* ---------- url state ---------- */
  function readUrl() {
    var p = new URLSearchParams(location.search);
    state.q = (p.get('q') || '').slice(0, 80);
    state.use = p.get('for') || 'all';
    var k = p.get('kind');
    state.kind = (k === 'image-led' || k === 'drawn') ? k : 'all';
    state.view = p.get('view') === 'templates' || state.kind !== 'all' ? 'templates' : 'decks';   // ?kind= is a link from before there were two views
  }
  function writeUrl() {
    var p = new URLSearchParams();
    if (state.q) p.set('q', state.q);
    if (state.view === 'templates') p.set('view', 'templates');
    if (state.view === 'decks' && state.use !== 'all') p.set('for', state.use);
    if (state.view === 'templates' && state.kind !== 'all') p.set('kind', state.kind);
    var s = p.toString();
    var hash = location.hash;
    if ((hash === '#examples' && s) || hash.indexOf('#card-') === 0) hash = '#languages';
    history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + hash);
  }

  /* ---------- static text ---------- */
  function paintCredits() {
    var credits = $('vlCredits');
    credits.hidden = !state.credits.length;
    credits.querySelector('summary').textContent = t('imageCredits');
    var sources = credits.querySelector('div');
    sources.replaceChildren();
    state.credits.forEach(function (c) {
      var parts = c[0].split(': ');   // English title / Chinese title: attribution
      var titles = parts.shift().split(' / ');
      var link = el('a', { href: c[1], rel: 'noopener', text: state.lang === 'zh' ? titles[1] : titles[0] });
      var info = c[2] || {};
      var byline = parts.join(': ');
      var row = el('p', null, [link, state.lang === 'zh' ? '：' : ': ']);
      if (info.licenseUrl) {
        var split = byline.lastIndexOf(', ') + 2;
        row.append(byline.slice(0, split), el('a', { href: info.licenseUrl, text: byline.slice(split) }));
      } else row.append(byline);
      if (info.note) row.append(L(info.note));
      sources.appendChild(row);
    });
  }

  function paintChrome() {
    var lib = state.lib;
    document.querySelectorAll('#languages [data-vl-i18n]').forEach(function (n) { n.textContent = t(n.getAttribute('data-vl-i18n')); });
    $('vlQ').placeholder = t('search');
    $('vlClose').setAttribute('aria-label', t('close'));
    $('vlZoomClose').setAttribute('aria-label', t('close'));
    $('vlOriginal').textContent = t('original');
    if (!lib) return;
    $('vlHeadline').textContent = t('headline')(state.view === 'templates' ? lib.languages.length : state.works.length);
    $('vlLede').textContent = t('lede');
    fill($('vlView'), [['decks', t('viewDecks')], ['templates', t('viewTemplates')]], 'view');
    if (state.view === 'templates') fill($('vlKinds'), [['all', t('all')], ['image-led', t('imageLed')], ['drawn', t('drawn')]], 'kind');
    else fill($('vlKinds'), [['all', t('all')]].concat(state.uses.map(function (u) { return [u.id, L(u.name)]; })), 'use');
    $('vlView').setAttribute('aria-label', t('view'));
  }

  // a row of choices for state[key]
  function fill(box, choices, key) {
    box.innerHTML = '';
    choices.forEach(function (k) {
      var attrs = { type: 'button', 'aria-pressed': String(state[key] === k[0]), text: k[1],
        on: { click: function () { state[key] = k[0]; writeUrl(); paintChrome(); paintGrid(); box.querySelector('[data-' + key + '="' + k[0] + '"]').focus(); } } };
      attrs['data-' + key] = k[0];
      box.appendChild(el('button', attrs));
    });
  }

  /* ---------- the grid ---------- */
  function matches(x) {
    if (state.view === 'templates' ? state.kind !== 'all' && x.kind !== state.kind
      : state.use !== 'all' && x.deck.use.indexOf(state.use) < 0) return false;
    var q = state.q.trim().toLowerCase();
    if (!q) return true;
    // both languages' words: a tag clicked in 中文 must still find its languages after switching to EN
    var hay = [x.id, x.name.en, x.name.zh, x.blurb.en, x.blurb.zh, x.deck.title.en, x.deck.title.zh, x.deck['for'].en, x.deck['for'].zh, (x.best_for.en || []).join(' '),
      (x.best_for.zh || []).join(' ')].join(' ').toLowerCase();
    return q.split(/\s+/).every(function (w) { return hay.indexOf(w) !== -1; });
  }

  function deckCard(x) {
    var d = x.deck, page = '/deck.html?deck=' + x.id + '&lang=' + state.lang;
    var cover = (d.reference ? 'examples/' + state.lang + '/' : '') + x.id;
    var dots = d.reference ? d.colors.map(function (color) {
      return el('i', { style: 'background:' + hex(color) });
    }) : x.grounds.map(function (g) {
      return el('i', { style: 'background:' + hex(g.swatches.ground), title: L(g.label) });
    });
    return el('article', { 'class': 'vl-card', id: 'card-' + x.id, 'data-id': x.id }, [
      el('a', { href: page, referrerpolicy: 'origin', 'class': 'vl-cover', tabindex: '-1', 'aria-hidden': 'true' }, [
        el('img', { src: DECKS + 'covers/' + cover + '.webp', alt: '', loading: 'lazy', decoding: 'async', width: '960', height: '540' })]),
      el('div', { 'class': 'vl-crow' }, [
        el('h3', { 'class': 'vl-title' }, [el('a', { href: page, referrerpolicy: 'origin', text: L(x.name) })]),
        el('span', { 'class': 'vl-dots' }, dots),
        el('button', { 'class': 'vl-copy', type: 'button', text: t('copyPrompt'),
          on: { click: function (e) { copy(d.reference ? d.reference(state.lang).prompt : templatePrompt(groundOf(x)), e.currentTarget); } } })
      ]),
      el('p', { 'class': 'vl-for' }, [el('b', { text: L(d.title) }), el('span', { text: L(d['for']) })])
    ]);
  }

  function templateCard(x) {
    var g = groundOf(x);
    var img = el('img', { src: asset(g.sample), alt: L(x.name) + ' — ' + L(g.label), loading: 'lazy', decoding: 'async',
      width: '1400', height: '800' });
    var sheet = el('button', { 'class': 'vl-sheet', type: 'button', 'aria-label': t('details') + ': ' + L(x.name),
      on: { click: function () { openDetail(x.id, sheet); } } }, [img]);
    var kids = [sheet];
    kids.push(el('div', { 'class': 'vl-crow' }, [x.grounds.length > 1 ?
      el('div', { 'class': 'vl-grounds', role: 'group', 'aria-label': t('ground') }, x.grounds.map(function (gg) {
        return el('button', { type: 'button', 'aria-pressed': String(gg.id === g.id), 'data-ground': gg.id,
          on: { click: function () { state.ground[x.id] = gg.id; paintGrid(); focusGround(x.id, gg.id); } } },
          [el('i', { style: 'background:' + hex(gg.swatches.ground) }), L(gg.label)]);
      })) : null]));
    var name = el('h3', null, [el('button', { type: 'button', text: L(x.name),
      on: { click: function (e) { openDetail(x.id, e.currentTarget); } } })]);
    kids.push(el('div', { 'class': 'vl-cbody' }, [
      el('div', { 'class': 'vl-cname' }, [name]),
      el('div', { 'class': 'vl-tags' }, (x.best_for[state.lang] || []).map(function (tag) {
        return el('button', { type: 'button', text: tag, on: { click: function () { setQuery(tag); } } });
      })),
      el('div', { 'class': 'vl-cfoot' }, [
        el('button', { 'class': 'btn primary', type: 'button', text: t('copyPrompt'),
          on: { click: function (e) { copy(templatePrompt(g), e.currentTarget); } } }),
        el('button', { 'class': 'btn ghost', type: 'button', text: t('details'),
          on: { click: function (e) { openDetail(x.id, e.currentTarget); } } })
      ])
    ]));
    return el('article', { 'class': 'vl-card', id: 'card-' + x.id, 'data-id': x.id }, kids);
  }

  function focusGround(id, gid) {
    var b = document.querySelector('#card-' + id + ' .vl-grounds button[data-ground="' + gid + '"]');
    if (b) b.focus();
  }

  function paintGrid() {
    var lib = state.lib, grid = $('vlGrid');
    grid.innerHTML = '';
    var templates = state.view === 'templates', items = templates ? lib.languages : state.works;
    var shown = items.filter(matches);
    if (templates) shown.sort(function (a, b) {
      var ai = FEATURED.indexOf(a.id), bi = FEATURED.indexOf(b.id);
      return (ai < 0 ? FEATURED.length : ai) - (bi < 0 ? FEATURED.length : bi) || a.place - b.place;
    });
    grid.classList.toggle('vl-templates', templates);
    shown.forEach(function (x) { grid.appendChild(templates ? templateCard(x) : deckCard(x)); });
    $('vlCount').textContent = t('count')(shown.length, items.length);
    $('vlEmpty').hidden = shown.length > 0;
    $('vlEmptyText').textContent = t('empty')(state.q.trim());
    if ($('vlQ').value !== state.q) $('vlQ').value = state.q;
  }

  function setQuery(q) {
    state.q = q;
    writeUrl();
    paintGrid();
    $('vlQ').focus();
    window.scrollTo({ top: $('vlQ').getBoundingClientRect().top + window.scrollY - 80,
      behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }

  /* ---------- the detail dialog ---------- */
  function find(id) {
    var ls = state.lib ? state.lib.languages : [];
    for (var i = 0; i < ls.length; i++) if (ls[i].id === id) return ls[i];
    return null;
  }

  function openDetail(id, opener) {
    state.opener = opener || null;
    if (location.hash !== '#' + HASH + id) {
      history.pushState(null, '', location.pathname + location.search + '#' + HASH + id);
      state.pushed = true;        // closing pops this entry, so Back never reopens the dialog
    }
    showDetail();
  }

  function copyRow(text) {
    return el('div', { 'class': 'vl-copyrow' }, [el('span', { text: text }),
      el('button', { 'class': 'btn ghost', type: 'button', text: t('copyPrompt').replace(/ prompt|提示词/, ''),
        on: { click: function (e) { copy(text, e.currentTarget); } } })]);
  }

  function preview(src, label, width, height, fullSrc) {
    var button = el('button', { 'class': 'vl-preview', type: 'button', 'aria-label': t('enlarge') + ': ' + label,
      on: { click: function () { openZoom(fullSrc || src, label, button); } } }, [
      el('img', { src: src, alt: label, loading: 'lazy', decoding: 'async', width: width, height: height })
    ]);
    return button;
  }

  function openZoom(src, label, opener) {
    state.zoomOpener = opener;
    $('vlZoomTitle').textContent = label;
    $('vlZoomImage').src = src;
    $('vlZoomImage').alt = label;
    $('vlOriginal').href = src;
    $('vlZoom').showModal();
    $('vlZoomClose').focus();
  }

  function closeZoom() {
    if ($('vlZoom').open) {
      $('vlZoom').close();
      restoreZoomFocus();
    }
  }

  function restoreZoomFocus() {
    var opener = state.zoomOpener;
    state.zoomOpener = null;
    if (opener && document.contains(opener) && $('vlDetail').open) opener.focus();
  }

  function renderDetail(x) {
    var g = groundOf(x);
    $('vlDTitle').textContent = L(x.name);
    var body = $('vlDBody');
    body.innerHTML = '';
    body.appendChild(el('p', { 'class': 'vl-blurb', text: L(x.blurb) }));
    if (x.grounds.length > 1) {
      body.appendChild(el('div', { 'class': 'vl-grounds', role: 'group', 'aria-label': t('ground'), style: 'padding:12px 0 0' },
        x.grounds.map(function (gg) {
          return el('button', { type: 'button', 'aria-pressed': String(gg.id === g.id), 'data-ground': gg.id,
            on: { click: function () { state.ground[x.id] = gg.id; renderDetail(x); paintGrid();
              var b = document.querySelector('#vlDBody .vl-grounds button[data-ground="' + gg.id + '"]'); if (b) b.focus(); } } },
            [el('i', { style: 'background:' + hex(gg.swatches.ground) }), L(gg.label)]);
        })));
    }
    body.appendChild(el('h4', { text: t('pagesH') }));
    var pts = state.lib.page_types || [];
    var have = pts.filter(function (p) { return g.pages && g.pages[p.id]; });
    if (have.length) {
      body.appendChild(el('div', { 'class': 'vl-pages' }, have.map(function (p) {
        return el('figure', null, [preview(asset(g.pages[p.id]), L(x.name) + ' ' + L(p.name) + ' ' + L(g.label), '960', '540',
          g.pages_hd && g.pages_hd[p.id] ? asset(g.pages_hd[p.id]) : null),
          el('figcaption', { text: L(p.name) })]);
      })));
      body.appendChild(el('p', { 'class': 'vl-note', text: t('pagesNote') }));
    } else body.appendChild(el('p', { 'class': 'vl-note', text: t('notRendered') }));
    body.appendChild(el('h4', { text: t('sheetsH') }));
    body.appendChild(el('div', { 'class': 'vl-sheets' }, x.grounds.map(function (gg) {
      return el('figure', null, [preview(asset(gg.sample), L(x.name) + ' ' + L(gg.label), '1400', '800'),
        el('figcaption', { text: L(gg.label) })]);
    })));
    body.appendChild(el('p', { 'class': 'vl-note', text: t('sheetsNote') }));
    body.appendChild(el('h4', { text: t('useH') }));
    body.appendChild(el('p', { 'class': 'vl-note', text: t('prompt'), style: 'margin:0 0 6px' }));
    body.appendChild(copyRow(templatePrompt(g)));
  }

  function showDetail() {
    closeZoom();
    var d = $('vlDetail');
    var raw = location.hash.replace(/^#/, ''), id = '';
    if (raw.indexOf(HASH) === 0) {
      try { id = decodeURIComponent(raw.slice(HASH.length)); } catch (e) { id = ''; }   // a malformed escape names nothing
    }
    var x = id ? find(id) : null;
    if (!x) { state.pushed = false; if (d.open) d.close(); return; }
    renderDetail(x);
    d.setAttribute('data-last', x.id);
    if (!d.open) {
      if (typeof d.showModal === 'function') d.showModal(); else d.setAttribute('open', '');
    }
    d.scrollTop = 0;
    $('vlClose').focus();
  }

  function closeDetail() {
    closeZoom();
    var d = $('vlDetail');
    if (state.pushed && location.hash) {   // we added the #vl-id entry: step back over it (popstate closes the dialog)
      state.pushed = false;
      history.back();
      return;
    }
    state.pushed = false;                   // a deep link: drop the hash without adding an entry
    if (location.hash) history.replaceState(null, '', location.pathname + location.search + '#languages');
    if (d.open) d.close();
  }

  /* ---------- wiring ---------- */
  // Existing #examples links go to the first additional card in the same grid.
  function showMore() {
    if (location.hash !== '#examples' || !state.lib) return;
    var first = state.works[state.lib.languages.length];
    if (!first) return;
    if (state.view !== 'decks' || state.q || $('vlQ').value || state.use !== 'all') {
      state.view = 'decks'; state.q = ''; state.use = 'all'; state.kind = 'all';
      writeUrl(); paintChrome(); paintGrid();
    }
    scrollToCard($('card-' + first.id));
  }

  function scrollToCard(card) {
    var top = card.getBoundingClientRect().top;
    var bar = document.querySelector('#languages .vl-bar');
    window.scrollBy({ top: top - bar.offsetHeight - 16, behavior: 'instant' });
  }

  // Consume only this trip back from a player. A later reload belongs to the reader.
  function takeDeck() {
    var id = history.state && history.state.deckCard;
    if (id) history.replaceState(null, '');
    return id;
  }
  var initialDeck = takeDeck();
  var navigation = performance.getEntriesByType('navigation')[0];
  if (!initialDeck && location.hash.indexOf('#card-') === 0 && (!navigation || navigation.type !== 'reload')) {
    initialDeck = location.hash.slice(1);
  }
  var interrupted = false;

  function restoreDeck(id) {
    if (!id) return;
    var card = $(id);
    var link = card && card.matches('#vlGrid .vl-card') && card.querySelector('h3 a');
    if (!link) return;
    requestAnimationFrame(function () {
      if (interrupted || document.activeElement === $('vlQ') || !link.isConnected) return;
      link.focus({ preventScroll: true });
      scrollToCard(card);
    });
  }

  function wire() {
    window.addEventListener('hashchange', function () {
      if (location.hash.indexOf('#card-') !== 0) return showMore();
      // A link to another card in the same document is a new navigation.
      interrupted = false;
      restoreDeck(location.hash.slice(1));
    });
    // Don't pull the reader back if they started interacting before the grid arrived.
    ['pointerdown', 'wheel', 'keydown'].forEach(function (type) {
      window.addEventListener(type, function () { interrupted = true; }, { passive: true });
    });
    window.addEventListener('pageshow', function (e) {
      if (e.persisted) { interrupted = false; restoreDeck(takeDeck()); }
      if (history.scrollRestoration === 'manual') requestAnimationFrame(function () { history.scrollRestoration = 'auto'; });
    });
    $('vlGrid').addEventListener('click', function (e) {
      if (e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      var link = e.target.closest('a[href^="/deck.html?"]');
      // Keep only the public card ID here. The filters already belong to this history entry.
      if (!link) return;
      history.replaceState({ deckCard: link.closest('article').id }, '');
      history.scrollRestoration = 'manual';   // don't let WebKit overwrite the card position on load
    });
    $('vlCredits').addEventListener('toggle', function () {
      if (this.open) this.scrollIntoView({ block: 'nearest' });
    });
    $('exBtn').addEventListener('click', function () {
      clearTimeout(timer);
      if (location.hash === '#examples') showMore();
    });
    var timer = null;
    $('vlQ').addEventListener('input', function (e) {
      clearTimeout(timer);
      var v = e.target.value.slice(0, 80);
      timer = setTimeout(function () { state.q = v; writeUrl(); paintGrid(); }, 120);
    });
    $('vlClear').addEventListener('click', function () { state.q = ''; state.use = 'all'; state.kind = 'all'; writeUrl(); paintChrome(); paintGrid(); });
    $('vlClose').addEventListener('click', closeDetail);
    $('vlZoomClose').addEventListener('click', closeZoom);
    var zoom = $('vlZoom');
    zoom.addEventListener('cancel', function (e) { e.preventDefault(); closeZoom(); });
    zoom.addEventListener('click', function (e) { if (e.target === zoom) closeZoom(); });
    zoom.addEventListener('close', restoreZoomFocus);
    var d = $('vlDetail');
    d.addEventListener('cancel', function (e) { e.preventDefault(); closeDetail(); });
    d.addEventListener('click', function (e) { if (e.target === d) closeDetail(); });   // the backdrop
    d.addEventListener('close', function () {
      var o = state.opener;
      state.opener = null;
      if (o && document.contains(o)) o.focus();
      else {
        var id = d.getAttribute('data-last');
        var c = id && document.querySelector('#card-' + id + ' h3 button');
        if (c) c.focus();
      }
    });
    window.addEventListener('hashchange', showDetail);
    window.addEventListener('popstate', function () { readUrl(); paintChrome(); paintGrid(); showDetail(); });
    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && document.activeElement !== $('vlQ') && !$('vlDetail').open) { e.preventDefault(); $('vlQ').focus(); }
    });
  }

  window.slideMakerLibrary = {
    setLang: function (lang) {
      state.lang = lang === 'zh' ? 'zh' : 'en';
      paintCredits();
      paintChrome();
      if (state.lib) { paintGrid(); if ($('vlDetail').open) showDetail(); }
      else paintLoadState();
    }
  };
  state.lang = pickLang();
  readUrl();
  wire();
  paintChrome();

  var loadFailed = false;
  function paintLoadState() {
    var grid = $('vlGrid');
    var status = el('p', { 'class': 'vl-status', role: 'status', text: t(loadFailed ? 'loadFail' : 'loading') });
    grid.replaceChildren(status);
    if (loadFailed) {
      status.appendChild(document.createTextNode(' '));
      status.appendChild(el('button', { 'class': 'btn ghost', type: 'button', text: t('retry'), on: { click: loadLibrary } }));
    }
  }

  function loadLibrary() {
    loadFailed = false;
    paintLoadState();
    Promise.all([BASE + 'library.json', DECKS + 'catalog.json'].map(function (u) {
      return fetch(u, { cache: 'no-cache', signal: AbortSignal.timeout(12000) }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      });
    })).then(function (both) {
      var lib = both[0], cat = both[1];
      if (!cat || cat.schema !== 1) throw new Error('unknown catalog.json schema');
      if (!lib || lib.schema !== 1 || !Array.isArray(lib.languages)) throw new Error('unknown library.json schema');
      lib.languages = lib.languages.filter(function (x) { return x && x.id && x.grounds && x.grounds.length; });
      if (!lib.languages.length) throw new Error('empty template library');
      lib.languages.forEach(function (x, i) { x.place = i; x.deck = cat.decks.find(function (d) { return d.id === x.id; }); });
      lib.languages = lib.languages.filter(function (x) { return x.deck; });      // the decks follow the catalog's order
      lib.languages.sort(function (a, b) { return cat.decks.indexOf(a.deck) - cat.decks.indexOf(b.deck); });
      // Only the finished-deck view includes reference works. Keep the catalog in its original order.
      var extra = (window.DECKS || []).filter(function (d) { return d.reference; }).map(function (d) {
        var tags = { zh: d.keywords.zh.split(', '), en: d.keywords.en.split(', ') };
        return { id:d.id, name:d.name, blurb:d.about, best_for:tags, deck:d };
      });
      state.works = lib.languages.concat(extra);
      state.uses = cat.uses;
      state.credits = cat.credits || [];
      paintCredits();
      if (!cat.uses.some(function (u) { return u.id === state.use; })) state.use = 'all';
      state.lib = lib;
      paintChrome();
      paintGrid();
      showDetail();
      if (initialDeck) restoreDeck(initialDeck);
      else showMore();
    }).catch(function () {
      loadFailed = true;
      paintLoadState();
    });
  }
  loadLibrary();
})();
