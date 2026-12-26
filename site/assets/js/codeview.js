import { h, icon, copyText } from './dom.js';
import { highlightLines } from './highlight.js';

// عرض كود للقراءة. lines: أسطر مميزة. onPick: يجعل الأسطر قابلة للاختيار (سؤال تصحيح الأخطاء).
export function codeView(code, { title, lines = [], kind = 'focus', copy = true, onPick, picked = [], maxPick = 2, label = 'كود Python' } = {}) {
  const selected = new Set(picked);
  const rows = highlightLines(code).map((tokens, index) => {
    const number = index + 1;
    const source = h('span', { class: 'src' }, tokens.length ? tokens.map(([type, text]) => (type ? h('span', { class: `t-${type}` }, text) : text)) : '\u200b');
    if (!onPick) return h('div', { class: 'ln', dataset: { n: number } }, h('span', { class: 'no', 'aria-hidden': 'true' }, String(number)), source);
    return h('button', { class: 'ln', type: 'button', dataset: { n: number }, 'aria-pressed': String(selected.has(number)), 'aria-label': `السطر ${number}`, onclick: () => toggle(number) },
      h('span', { class: 'no' }, String(number)), source);
  });

  function toggle(number) {
    if (selected.has(number)) selected.delete(number);
    else {
      if (selected.size >= maxPick) selected.delete(selected.values().next().value);
      selected.add(number);
    }
    rows.forEach((row) => row.setAttribute('aria-pressed', String(selected.has(Number(row.dataset.n)))));
    onPick([...selected].sort((a, b) => a - b));
  }

  function mark(numbers, cls = kind) {
    rows.forEach((row) => row.classList.remove('focus', 'bad', 'good'));
    numbers.forEach((n) => rows[n - 1]?.classList.add(cls));
  }
  mark(lines);

  const el = h('figure', { class: `code${onPick ? ' pickable' : ''}`, dir: 'ltr' },
    (title || copy) && h('figcaption', { class: 'code-head' },
      h('span', { class: 'code-title', dir: 'auto' }, title || 'Python'),
      copy && h('button', { class: 'icon-btn small', type: 'button', title: 'نسخ الكود', 'aria-label': 'نسخ الكود', onclick: () => copyText(code) }, icon('copy'))),
    h('div', { class: 'code-scroll', tabindex: onPick ? null : '0', role: 'group', 'aria-label': label }, h('div', { class: 'code-lines' }, rows)));
  el.mark = mark;
  return el;
}

export function outputView(text, { title = 'الناتج', error = false } = {}) {
  return h('div', { class: `output${error ? ' error' : ''}` },
    h('div', { class: 'output-title' }, title),
    text === '' ? h('pre', { class: 'no-output', dir: 'rtl' }, 'لا يوجد خرج') : h('pre', { dir: 'ltr', tabindex: '0' }, text));
}

export function preludeView(question, open = false) {
  const { snippet } = question;
  if (!snippet) return null;
  const details = h('details', { class: 'prelude', open },
    h('summary', null, icon('book'), h('span', null, h('strong', null, 'كود معطى مع السؤال'), h('small', null, snippet.title))));
  // يُبنى الكود عند الفتح فقط لأن بعضه طويل
  const fill = () => { if (details.open && details.children.length === 1) details.append(codeView(snippet.code, { copy: true })); };
  details.addEventListener('toggle', fill);
  fill();
  return details;
}
