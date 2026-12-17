// Only public pages on this site, after a choice. Never send search terms, fragments or clipboard text.
(() => {
  const id = 'G-4LV0W0TRFH';
  if (location.origin !== 'https://slides.addsumtech.com' || window !== top ||
      navigator.globalPrivacyControl || window['ga-disable-' + id] || document.getElementById('usage-choice')) return;
  const viewer = location.pathname === '/viewer.html';
  if (!viewer && !/^\/(?:cn\/)?(?:index\.html)?$/.test(location.pathname)) return;
  const deck = viewer && (new URLSearchParams(location.search).get('deck') || 'en/transformer-talk');
  if (viewer && !window.DECKS?.some(item => item.id === deck)) return;
  const key = 'addsum.analytics';
  let choice = null, loaded = false, last = '', page;
  try { choice = localStorage.getItem(key); } catch {}
  const box = document.createElement('div');
  box.id = 'usage-choice';
  const style = document.createElement('style');
  style.textContent = `
    #usage-choice { display:flex; flex-wrap:wrap; align-items:center; justify-content:center;
      gap:6px 14px; padding:10px 14px; font-size:13px; line-height:1.5; text-align:center;
      color:var(--ink); background:var(--sheet, var(--card, #fff)); border-bottom:1px solid var(--line); }
    #usage-choice button { cursor:pointer; font:inherit; color:inherit; background:none;
      border:1px solid var(--line); border-radius:6px; padding:6px 14px; }
    #usage-choice button:hover { border-color:currentColor; }
    #usage-choice button + button { margin-left:8px; }
    #usage-choice.settings { background:transparent; border:none; padding:4px 8px 12px; }
    #usage-choice.settings button { font-size:12px; text-decoration:underline; text-underline-offset:3px; border:none; }
  `;
  document.head.appendChild(style);

  function tag() { window.dataLayer.push(arguments); }
  function loadTag(retry) {
    if (choice !== 'yes') return;
    const script = document.createElement('script');
    script.async = true;
    script.referrerPolicy = 'origin';
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    if (retry) script.onerror = () => {
      script.remove();
      // Retry the same loader once, never the queued views or user actions.
      setTimeout(() => loadTag(false), 3000);
    };
    document.head.appendChild(script);
  }
  function track(name) {
    if (last && choice === 'yes') tag('event', name, { ...page, send_to: id });
  }
  function measure() {
    if (choice !== 'yes') return;
    const url = viewer ? location.origin + '/viewer.html?deck=' + deck : location.origin + location.pathname;
    if (last === url) return;
    const referrer = /^https?:\/\//.test(document.referrer) ? new URL(document.referrer).origin : '';
    page = { page_location: url, page_referrer: last || referrer,
      page_title: document.title, language: document.documentElement.lang };
    if (!loaded) {
      window.dataLayer = window.dataLayer || [];
      tag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied',
        ad_user_data: 'denied', ad_personalization: 'denied' });
      tag('js', new Date());
      tag('config', id, { ...page, send_page_view: false, allow_google_signals: false,
        allow_ad_personalization_signals: false, cookie_domain: 'none', cookie_flags: 'SameSite=Lax;Secure' });
      loadTag(true);
      loaded = true;
    } else if (!last) {
      window['ga-disable-' + id] = false;
      tag('consent', 'update', { analytics_storage: 'granted' });
    }
    last = url;
    track('page_view');
  }

  function draw(edit = !choice) {
    const zh = document.documentElement.lang.startsWith('zh');
    box.className = edit ? '' : 'settings';
    if (edit) {
      const question = zh ? '允许 Google Analytics 使用 Cookie 统计浏览、模板复制和下载点击吗？' : 'Allow Google Analytics cookies to count visits, template copies and download clicks?';
      box.innerHTML = '<span>' + question + '</span><span><button type="button" value="yes">' +
        (zh ? '允许' : 'Allow') + '</button><button type="button" value="no">' + (zh ? '拒绝' : 'Decline') + '</button></span>';
      document.querySelector('.hero nav.brand, header:not(.hero)').after(box);
    } else {
      const label = choice === 'yes' ? (zh ? '统计已开启' : 'Analytics on') : (zh ? '统计已关闭' : 'Analytics off');
      box.innerHTML = '<button type="button">' + label + (zh ? ' · 更改' : ' · Change') + '</button>';
      (document.querySelector('footer') || document.body).appendChild(box);
    }
  }
  function choose(value) {
    choice = value;
    if (choice !== 'yes' && loaded) {
      window['ga-disable-' + id] = true;
      last = '';
      tag('consent', 'update', { analytics_storage: 'denied' });
      for (const name of ['_ga', '_ga_' + id.slice(2)])
        document.cookie = name + '=; Max-Age=0; Path=/; Secure; SameSite=Lax';
    }
    draw();
    measure();
  }
  box.addEventListener('click', e => {
    if (e.target.tagName !== 'BUTTON') return;
    const value = e.target.value;
    if (!value) {
      draw(true);
      box.scrollIntoView({block: 'center', behavior: 'instant'});
      box.querySelector('button').focus({preventScroll: true});
      return;
    }
    try { localStorage.setItem(key, value); } catch {}
    choose(value);
  });
  window.addEventListener('storage', e => {
    if (e.key === key || e.key === null) choose(e.newValue);
  });
  // Only a language change is a new home page. Filter edits and preview dialogs also change history.
  new MutationObserver(() => { draw(!choice || !box.className); measure(); })
    .observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});
  document.addEventListener('template-copied', () => track('template_copy'));
  document.addEventListener('click', e => {
    if (e.target.closest('a[download][href$=".pptx"]')) track('deck_download');
  });
  draw();
  measure();
})();
