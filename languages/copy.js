/* Copy only the prompt the reader chose. A later action supersedes an unfinished write. */
(() => {
  let current;

  function reset() {
    if (!current) return;
    const { button, label, manual, original, live, timer } = current;
    current = null;
    clearTimeout(timer);
    button.textContent = label;
    manual?.remove();
    if (original) original.hidden = false;
    if (live) live.textContent = '';
  }

  // Only on the original click in browsers without the Clipboard API.
  function legacyCopy(button, text) {
    const field = document.createElement('textarea');
    field.value = text;
    field.readOnly = true;
    field.style.cssText = 'position:fixed;opacity:0;top:0;left:0';
    (button.closest('dialog') || document.body).append(field);
    try {
      field.focus({ preventScroll: true });
      field.select();
      return document.execCommand('copy') === true;
    } finally {
      field.remove();
      button.focus({ preventScroll: true });
    }
  }

  async function copy(text, button, original) {
    if (current?.button === button && !current.manual) return;
    reset();
    const zh = document.documentElement.lang.startsWith('zh');
    const dialog = button.closest('dialog');
    const live = dialog ? dialog.querySelector('[role="status"]') : document.getElementById('vlLive');
    const job = current = { button, original, live, label: button.textContent };
    let ok = false;
    try {
      if (navigator.clipboard?.writeText) {
        job.waiting = true;
        ok = await Promise.race([
          navigator.clipboard.writeText(text).then(() => true),
          new Promise(resolve => { job.timer = setTimeout(() => resolve(false), 1000); })
        ]);
      } else ok = legacyCopy(button, text);
    } catch { /* permission denied or write failed: let the reader copy by hand */ }
    if (current !== job) return;
    job.waiting = false;
    clearTimeout(job.timer);
    if (!button.isConnected || (dialog && !dialog.open)) return reset();
    if (ok) {
      button.textContent = zh ? '已复制' : 'Copied';
      if (live) live.textContent = button.textContent;
      job.timer = setTimeout(reset, 1400);
      document.dispatchEvent(new Event('template-copied'));
      return;
    }

    const hint = zh ? '未能自动复制，请手动复制下方提示词。' : 'Couldn’t copy automatically. Copy the prompt below.';
    const manual = job.manual = document.createElement('label');
    manual.className = 'prompt-manual';
    manual.textContent = hint;
    const field = document.createElement('textarea');
    field.readOnly = true;
    field.value = text;
    manual.append(field);
    if (original) {
      original.hidden = true;
      original.after(manual);
    } else button.closest('.vl-cbody, .vl-card').append(manual);
    if (live) live.textContent = hint;
    field.style.height = field.scrollHeight + 2 + 'px';
    field.focus({ preventScroll: true });
    field.select();
    (original ? original.parentElement : manual).scrollIntoView({ block: 'end', behavior: 'instant' });
  }

  // A slow permission prompt must not steal focus or scroll back after the reader moves on.
  for (const type of ['focusin', 'pointerdown', 'keydown', 'wheel', 'touchmove']) {
    document.addEventListener(type, event => {
      if (!current?.waiting) return;
      if (event.target === current.button && (type === 'focusin' || type === 'pointerdown' || event.key === 'Enter' || event.key === ' ')) return;
      reset();
    }, { passive: true });
  }
  window.addEventListener('pagehide', reset);
  window.slideMakerCopy = { copy, reset };
})();
