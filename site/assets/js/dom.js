// أدوات بناء الواجهة. لا يُمرَّر أي نص من المستخدم إلى innerHTML.

export function h(tag, props, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key === 'class') el.className = value;
    else if (key === 'style') el.style.cssText = value;
    else if (key === 'dataset') Object.assign(el.dataset, value);
    else if (key.startsWith('on')) el.addEventListener(key.slice(2), value);
    else if (key in el && typeof value !== 'string' && key !== 'list') el[key] = value;
    else el.setAttribute(key, value === true ? '' : value);
  }
  append(el, children);
  return el;
}

function append(el, children) {
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child);
  }
}

// `كود` و **عريض** وعمليات حسابية (تُعزل باتجاه LTR كي لا تنقلب داخل النص العربي).
const INLINE = /(`[^`]+`|\*\*.+?\*\*|\d[\d.]*(?:\s*[-+×÷*/=<>≤≥]\s*\d[\d.]*)+)/g;

export function rich(text) {
  const out = document.createDocumentFragment();
  for (const part of String(text).split(INLINE)) {
    if (!part) continue;
    if (part[0] === '`') out.append(h('code', { dir: 'ltr', class: 'ic' }, part.slice(1, -1)));
    else if (part.startsWith('**') && part.endsWith('**') && part.length > 4) out.append(h('strong', null, rich(part.slice(2, -2))));
    else if (/^\d/.test(part) && /[-+×÷*/=<>≤≥]/.test(part)) out.append(h('bdi', { dir: 'ltr', class: 'math' }, part));
    else out.append(part);
  }
  return out;
}

const ICONS = {
  book: '<path d="M4 5.500A2.500 2.500 0 0 1 6.500 3H20v15H6.500A2.500 2.500 0 0 0 4 20.500z"/><path d="M4 20.500A2.500 2.500 0 0 0 6.500 21H20v-3"/>',
  terminal: '<rect x="3" y="4" width="18" height="16" rx="2.500"/><path d="m7 9 3 3-3 3M13 15h4"/>',
  pencil: '<path d="M4 20h4L19 9l-4-4L4 16zM13.500 6.500l4 4"/>',
  bug: '<rect x="8" y="8" width="8" height="12" rx="4"/><path d="M9 8a3 3 0 0 1 6 0M12 12v8M8 12H4M8 16l-3.500 2M16 12h4M16 16l3.500 2M8.500 9 6 6.500M15.500 9 18 6.500"/>',
  list: '<path d="m4 6 1.500 1.500L8 5M4 12l1.500 1.500L8 11M4 18l1.500 1.500L8 17M12 6h8M12 12h8M12 18h8"/>',
  exam: '<path d="M6 3h9l4 4v14H6zM15 3v4h4"/><path d="M9 12h6M9 16h4"/>',
  chart: '<path d="M4 20V4M4 20h16M8 16v-4M12 16V8M16 16v-6"/>',
  home: '<path d="m4 11 8-7 8 7v9H4zM10 20v-5h4v5"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 3v1.500M12 19.500V21M3 12h1.500M19.500 12H21M5.600 5.600l1 1M17.400 17.400l1 1M5.600 18.400l1-1M17.400 6.600l1-1"/>',
  moon: '<path d="M20 14.500A8.500 8.500 0 0 1 9.500 4a8.500 8.500 0 1 0 10.500 10.500z"/>',
  check: '<path d="m5 12.500 4.500 4.500L19 7.500"/>',
  x: '<path d="M6 6l12 12M18 6 6 18"/>',
  next: '<path d="m14 6-6 6 6 6"/>',
  prev: '<path d="m10 6 6 6-6 6"/>',
  play: '<path d="M7 5v14l12-7z"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V4H4v12h4"/>',
  reset: '<path d="M4 12a8 8 0 1 0 2.500-5.800M4 4v4.500h4.500"/>',
  flag: '<path d="M6 21V4M6 5h11l-2.500 4L17 13H6"/>',
  clock: '<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3.500 2"/>',
  lock: '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
  warn: '<path d="M12 4 2.500 20h19zM12 10v4.500M12 17.200v.1"/>',
  bulb: '<path d="M9 18h6M10 21h4M8.500 15.500a6 6 0 1 1 7 0c-.6.500-1 1.200-1 2h-5c0-.8-.4-1.500-1-2z"/>',
  target: '<circle cx="12" cy="12" r="8.500"/><circle cx="12" cy="12" r="4"/><path d="M12 12h.01"/>',
  shuffle: '<path d="M4 7h3.500c5 0 4 10 9 10H20M4 17h3.500c1.700 0 2.700-1.200 3.400-2.700M13.200 9.700C13.900 8.200 14.800 7 16.500 7H20M17.500 4.500 20 7l-2.500 2.500M17.500 14.500 20 17l-2.500 2.500"/>',
  download: '<path d="M12 4v11M7.500 11l4.500 4.500L16.500 11M5 20h14"/>',
  upload: '<path d="M12 16V5M7.500 9 12 4.500 16.500 9M5 20h14"/>',
  person: '<circle cx="12" cy="8" r="4"/><path d="M4.500 20c1-4 4-6 7.500-6s6.500 2 7.500 6"/>',
  grid: '<rect x="4" y="4" width="6" height="6" rx="1.500"/><rect x="14" y="4" width="6" height="6" rx="1.500"/><rect x="4" y="14" width="6" height="6" rx="1.500"/><rect x="14" y="14" width="6" height="6" rx="1.500"/>',
  gear: '<path d="M5 7h9M18 7h1M5 17h1M10 17h9"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',
};

export function icon(name) {
  const holder = document.createElement('template');
  holder.innerHTML = `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name]}</svg>`;
  return holder.content.firstChild;
}

export function toast(message, kind = 'info') {
  const el = h('div', { class: `toast ${kind}` }, message);
  document.getElementById('toasts').append(el);
  setTimeout(() => el.remove(), 4500);
}

// نافذة تأكيد. تعيد Promise<boolean>. زر الهروب أو النقر على إلغاء = false.
export function confirmDialog({ title, body, confirm, cancel = 'رجوع', danger = false }) {
  return new Promise((resolve) => {
    const dialog = h('dialog', { class: 'dialog', 'aria-label': title },
      h('h2', null, title),
      h('div', { class: 'dialog-body' }, body),
      h('div', { class: 'row end' },
        h('button', { class: 'btn ghost', type: 'button', onclick: () => dialog.close('no') }, cancel),
        h('button', { class: `btn ${danger ? 'danger' : 'primary'}`, type: 'button', onclick: () => dialog.close('yes') }, confirm)));
    dialog.addEventListener('close', () => { dialog.remove(); resolve(dialog.returnValue === 'yes'); });
    document.body.append(dialog);
    dialog.showModal();
  });
}

// لوح ينزلق من أسفل الشاشة على الهاتف، ونافذة في الوسط على الشاشات الأوسع.
// build تستقبل دالة الإغلاق وتعيد المحتوى.
export function openSheet(title, build) {
  const dialog = h('dialog', { class: 'dialog sheet', 'aria-label': title });
  const close = () => dialog.close();
  dialog.append(h('div', { class: 'dialog-top' }, h('h2', null, title), h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'إغلاق', onclick: close }, icon('x'))), h('div', { class: 'sheet-body' }, build(close)));
  dialog.addEventListener('click', (event) => { if (event.target === dialog) close(); });   // النقر على الخلفية
  dialog.addEventListener('close', () => { window.removeEventListener('hashchange', close); dialog.remove(); });
  window.addEventListener('hashchange', close);
  document.body.append(dialog);
  dialog.showModal();
}

export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    toast('نُسخ الكود');
  } catch {
    toast('تعذر النسخ في هذا المتصفح', 'bad');
  }
}

export const LEVELS = { 1: 'متوسط', 2: 'صعب', 3: 'متقدم' };

export function levelBadge(level) {
  return h('span', { class: 'level', title: `المستوى: ${LEVELS[level]}` },
    h('span', { class: 'level-dots', 'aria-hidden': 'true' }, [1, 2, 3].map((n) => h('i', { class: n <= level ? 'on' : '' }))),
    LEVELS[level]);
}

export function callout(kind, title, ...body) {
  const icons = { trap: 'warn', why: 'bulb', note: 'book', exam: 'target', erratum: 'warn' };
  return h('aside', { class: `callout ${kind}` }, h('div', { class: 'callout-title' }, icon(icons[kind] || 'bulb'), title), h('div', { class: 'callout-body' }, ...body));
}

// معدود عربي سليم: 1 سؤال واحد، 2 سؤالان، 3-10 أسئلة، 11+ سؤالاً
export function plural(n, [one, two, few, many]) {
  if (n === 0) return `0 ${few}`;
  if (n === 1) return one;
  if (n === 2) return two;
  const tail = n % 100;
  return `${n} ${tail >= 3 && tail <= 10 ? few : tail >= 11 ? many : one.split(' ')[0]}`;
}
export const NOUN = {
  question: ['سؤال واحد', 'سؤالان', 'أسئلة', 'سؤالاً'],
  minute: ['دقيقة واحدة', 'دقيقتان', 'دقائق', 'دقيقة'],
  mark: ['علامة واحدة', 'علامتان', 'علامات', 'علامة'],
  exercise: ['تمرين واحد', 'تمرينان', 'تمارين', 'تمريناً'],
  attempt: ['محاولة واحدة', 'محاولتان', 'محاولات', 'محاولة'],
  section: ['قسم واحد', 'قسمان', 'أقسام', 'قسماً'],
};
