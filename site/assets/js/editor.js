// محرر Python خفيف: حقل نص شفاف فوق طبقة ملوّنة.
// اختيار مقصود بدل CodeMirror: لا تبعيات، ويعمل مع لوحة مفاتيح الهاتف والتراجع (Ctrl+Z) الأصلي.
// على الهاتف يطفو شريط الرموز فوق لوحة المفاتيح مباشرة، لأن الأقواس والنقطتين والشرطة مخفية في لوحاتها.

import { h } from './dom.js';
import { paint } from './highlight.js';

const INDENT = '    ';

export function createEditor({ value = '', onChange, label = 'محرر الكود', plain = false, minLines = 8 } = {}) {
  const layer = h('pre', { class: 'ed-layer', 'aria-hidden': 'true' });
  const gutter = h('pre', { class: 'ed-gutter', 'aria-hidden': 'true' });
  const area = h('textarea', {
    class: 'ed-area', dir: 'ltr', spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', autocorrect: 'off', wrap: 'off', 'aria-label': label,
  });
  const body = h('div', { class: 'ed-body' }, layer, area);
  const keys = h('div', { class: 'ed-keys', role: 'toolbar', 'aria-label': 'رموز سريعة' },
    ['⇥', ':', '( )', '[ ]', '{ }', '" "', '_', '=', '.', ',', '<', '>', '#'].map((symbol) => h('button', {
      type: 'button', tabindex: '-1',
      onpointerdown: (event) => event.preventDefault(),   // يُبقي لوحة المفاتيح مفتوحة
      onclick: () => typeSymbol(symbol),
    }, symbol)));
  const el = h('div', { class: `editor${plain ? ' plain' : ''}`, dir: 'ltr' }, h('div', { class: 'ed-main' }, gutter, body), h('div', { class: 'ed-keys-slot' }, keys));

  area.value = value;

  function render() {
    const text = area.value;
    if (plain) layer.textContent = text; else paint(layer, text);
    layer.append('\n');
    const count = text.split('\n').length;
    gutter.textContent = Array.from({ length: count }, (_, i) => i + 1).join('\n');
    area.style.height = 'auto';
    const lineHeight = parseFloat(getComputedStyle(area).lineHeight) || 24;
    area.style.height = `${Math.max(count, minLines) * lineHeight + 28}px`;
  }

  // execCommand يحافظ على سجل التراجع الأصلي، بعكس تعديل value مباشرة
  function insert(text, start = area.selectionStart, end = area.selectionEnd) {
    area.focus();
    area.setSelectionRange(start, end);
    if (!document.execCommand('insertText', false, text)) {
      area.setRangeText(text, start, end, 'end');
      area.dispatchEvent(new Event('input', { bubbles: true }));
    }
  }
  function remove(start, end) {
    area.setSelectionRange(start, end);
    if (!document.execCommand('delete')) {
      area.setRangeText('', start, end, 'end');
      area.dispatchEvent(new Event('input', { bubbles: true }));
    }
  }

  function typeSymbol(symbol) {
    if (symbol === '⇥') { insert(INDENT); return; }
    const pair = symbol.split(' ');
    if (pair.length === 2) {
      const chosen = area.value.slice(area.selectionStart, area.selectionEnd);
      insert(pair[0] + chosen + pair[1]);
      area.setSelectionRange(area.selectionStart - 1, area.selectionStart - 1);
    } else insert(symbol);
  }

  function editBlock(change) {
    const { selectionStart: from, selectionEnd: to, value: text } = area;
    const start = text.lastIndexOf('\n', from - 1) + 1;
    let end = text.indexOf('\n', to > from && text[to - 1] === '\n' ? to - 1 : to);
    if (end < 0) end = text.length;
    const before = text.slice(start, end);
    const after = change(before.split('\n')).join('\n');
    if (after === before) return;
    insert(after, start, end);
    if (from === to) {
      const caret = Math.max(start, from + after.length - before.length);
      area.setSelectionRange(caret, caret);
    } else area.setSelectionRange(start, start + after.length);
  }

  area.addEventListener('keydown', (event) => {
    const { selectionStart: from, selectionEnd: to, value: text } = area;
    if (event.isComposing) return;
    if (event.key === 'Tab' && !event.ctrlKey && !event.metaKey && !event.altKey) {
      if (el.classList.contains('tab-free')) return;      // بعد Esc يعود Tab للتنقل
      event.preventDefault();
      if (event.shiftKey) editBlock((lines) => lines.map((line) => line.replace(/^ {1,4}/, '')));
      else if (text.slice(from, to).includes('\n')) editBlock((lines) => lines.map((line) => (line ? INDENT + line : line)));
      else {
        const column = from - (text.lastIndexOf('\n', from - 1) + 1);
        insert(' '.repeat(4 - (column % 4)));
      }
      return;
    }
    if (event.key === 'Escape') { el.classList.add('tab-free'); return; }
    el.classList.remove('tab-free');
    if (event.key === 'Enter' && !event.ctrlKey && !event.metaKey) {
      event.preventDefault();
      const line = text.slice(text.lastIndexOf('\n', from - 1) + 1, from);
      let indent = /^ */.exec(line)[0];
      const code = line.replace(/#.*$/, '').trimEnd();
      if (/[:([{]$/.test(code)) indent += INDENT;
      else if (/^\s*(return|raise|pass|break|continue)\b/.test(code)) indent = indent.slice(4);
      insert(`\n${indent}`);
      return;
    }
    if (event.key === 'Backspace' && from === to) {
      const line = text.slice(text.lastIndexOf('\n', from - 1) + 1, from);
      if (line && /^ +$/.test(line)) {
        event.preventDefault();
        remove(from - ((line.length - 1) % 4 + 1), from);
      }
      return;
    }
    if ((event.ctrlKey || event.metaKey) && event.key === '/') {
      event.preventDefault();
      editBlock((lines) => {
        const full = lines.filter((line) => line.trim());
        const commented = full.length > 0 && full.every((line) => /^\s*#/.test(line));
        return lines.map((line) => (!line.trim() ? line : commented ? line.replace(/^(\s*)# ?/, '$1') : line.replace(/^(\s*)/, '$1# ')));
      });
    }
  });
  area.addEventListener('input', () => { render(); onChange?.(area.value); revealCaret(); });
  area.addEventListener('scroll', () => { layer.scrollLeft = area.scrollLeft; });
  area.addEventListener('focus', () => { el.classList.add('focused'); followKeyboard(true); });
  area.addEventListener('blur', () => { el.classList.remove('focused', 'tab-free'); followKeyboard(false); });

  // ------------------------------------------------ لوحة مفاتيح الهاتف
  const viewport = window.visualViewport;
  function placeKeys() {
    const covered = Math.max(0, window.innerHeight - viewport.height - viewport.offsetTop);
    keys.style.setProperty('--keyboard', `${covered}px`);
  }
  function followKeyboard(on) {
    if (!viewport || !matchMedia('(pointer: coarse)').matches) return;
    el.classList.toggle('floating', on);
    for (const type of ['resize', 'scroll']) {
      viewport.removeEventListener(type, placeKeys);
      if (on) viewport.addEventListener(type, placeKeys);
    }
    if (on) placeKeys();
  }
  // المتصفح يُظهر المؤشر فوق لوحة المفاتيح، لكنه لا يعرف شريط الرموز الذي فوقها
  function revealCaret() {
    if (!el.classList.contains('floating')) return;
    const line = area.value.slice(0, area.selectionStart).split('\n').length;
    const bottom = area.getBoundingClientRect().top + 14 + line * (parseFloat(getComputedStyle(area).lineHeight) || 26);
    const limit = viewport.offsetTop + viewport.height - keys.offsetHeight - 12;
    if (bottom > limit) window.scrollBy(0, bottom - limit);
  }

  render();
  requestAnimationFrame(render);
  document.fonts?.ready.then(() => { if (el.isConnected) render(); });

  return {
    el, area,
    get value() { return area.value; },
    set value(text) { area.value = text; render(); onChange?.(text); },
  };
}
