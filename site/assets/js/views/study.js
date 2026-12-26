import { h, icon, rich, callout, plural, NOUN, toast } from '../dom.js';
import { codeView, outputView } from '../codeview.js';
import { openPlayground } from '../playground.js';
import { questionHref, loadStudy, TYPES } from '../data.js';
import { load, update, lectureState, markSection, setLast, percentOf } from '../store.js';
import { lectureName, crumbs, lectureCrumb, meter } from '../ui.js';

export async function study({ course, lecture, id, navigate }) {
  const slot = lectureState(load(), lecture.number);
  const { sections } = lecture;
  if (!id) {
    const target = sections.find((s) => !slot.study[s.id]?.done) || sections[0];
    navigate(`#/l/${lecture.number}/study/${target.id}`, true);
    return null;
  }
  const index = sections.findIndex((s) => s.id === id);
  if (index < 0) return undefined;
  const content = await loadStudy(lecture.number);
  const section = content.study.find((s) => s.id === id);
  const base = `#/l/${lecture.number}/study`;
  setLast(`${base}/${id}`, section.title);

  const previous = sections[index - 1];
  const next = sections[index + 1];
  let done = Boolean(slot.study[id]?.done);

  const tocList = () => h('ol', { class: 'toc-list' }, sections.map((s) => h('li', { class: slot.study[s.id]?.done ? 'done' : '', dataset: { id: s.id } },
    h('a', { href: `${base}/${s.id}`, 'aria-current': s.id === id ? 'page' : null }, s.title))));
  const tocs = [tocList(), tocList()];

  const doneButton = h('button', { class: 'btn', type: 'button', onclick: () => {
    done = !done;
    markSection(lecture.number, id, done);
    paintDone();
    if (done) toast(next ? 'سُجّل القسم كمكتمل' : 'أتممت آخر قسم في المحاضرة', 'good');
  } });
  function paintDone() {
    doneButton.className = `btn ${done ? 'ghost' : 'primary'}`;
    doneButton.replaceChildren(icon('check'), done ? 'مكتمل، اضغط للتراجع' : 'أتممت هذا القسم');
    tocs.forEach((toc) => toc.querySelector(`[data-id="${id}"]`).classList.toggle('done', done));
  }
  paintDone();

  // الانتقال إلى محاضرة أخرى دون العودة إلى الرئيسية
  const switcher = h('select', { class: 'select', 'aria-label': 'انتقل إلى محاضرة', onchange: () => navigate(`#/l/${switcher.value}/study`) },
    course.open.map((item) => h('option', { value: String(item.number), selected: item.number === lecture.number }, `${lectureName(item.number)}: ${item.title}`)));

  const context = { course, lecture, section, snippets: content.snippets, slot };
  const article = h('article', { class: 'lesson' },
    crumbs(lectureCrumb(lecture), `القسم ${index + 1} من ${sections.length}`),
    h('h1', null, section.title),
    h('p', { class: 'goal' }, icon('target'), h('span', null, h('strong', null, 'الهدف: '), rich(section.goal), h('span', { class: 'muted' }, ` نحو ${plural(section.minutes, NOUN.minute)}.`))),
    section.blocks.map((block, position) => BLOCKS[block.type](block, { ...context, position })),
    h('div', { class: 'lesson-end' }, doneButton,
      h('div', { class: 'lesson-nav' },
        previous && h('a', { class: 'nav-card', href: `${base}/${previous.id}` }, h('small', null, icon('prev'), 'السابق'), previous.title),
        next ? h('a', { class: 'nav-card forward', href: `${base}/${next.id}` }, h('small', null, 'التالي', icon('next')), next.title)
          : h('a', { class: 'nav-card forward', href: `#/l/${lecture.number}/exam` }, h('small', null, 'التالي', icon('next')), 'اختبر نفسك في هذه المحاضرة'))));

  return {
    title: section.title,
    el: h('div', { class: 'study-layout' },
      h('aside', { class: 'toc', 'aria-label': 'أقسام المحاضرة' }, switcher, tocs[0]),
      h('div', { class: 'study-main' },
        h('details', { class: 'toc-mobile' },
          h('summary', null, icon('list'), h('span', null, `المحاضرة ${lecture.number}، القسم ${index + 1} من ${sections.length}`)),
          h('div', { class: 'toc-mobile-body' }, switcherCopy(switcher), tocs[1], h('a', { class: 'btn ghost', href: `#/l/${lecture.number}` }, 'صفحة المحاضرة والتمارين'))),
        h('div', { class: 'read-progress' }, meter(percentOf(index + 1, sections.length), `القسم ${index + 1} من ${sections.length}`)),
        article)),
  };
}

function switcherCopy(original) {
  const copy = original.cloneNode(true);
  copy.selectedIndex = original.selectedIndex;
  copy.addEventListener('change', () => { original.value = copy.value; original.dispatchEvent(new Event('change')); });
  return copy;
}

const CALLOUT_TITLES = { trap: 'فخ امتحاني', why: 'لماذا؟', note: 'ملاحظة', exam: 'في الامتحان' };
const isError = (text) => /^\w+(Error|Exception):/m.test(text);
const plainText = (text) => text.replace(/[`*]/g, '');
const codeTitle = (block) => (block.prelude ? 'يعمل فوق كود المحاضرة' : 'Python');

const BLOCKS = {
  p: (b) => h('p', null, rich(b.text)),
  h: (b) => h('h2', null, rich(b.text)),
  list: (b) => h('ul', { class: 'bullets' }, b.items.map((item) => h('li', null, rich(item)))),
  callout: (b) => callout(b.kind, b.title || CALLOUT_TITLES[b.kind], rich(b.text)),
  // الجداول ذات الأعمدة الثلاثة فأكثر تتحول على الهاتف إلى بطاقات، وعنوان العمود يظهر داخل كل خلية
  table: (b) => h('div', { class: 'table-wrap' },
    h('table', { class: b.head.length > 2 ? 'stacks' : null },
      h('thead', null, h('tr', null, b.head.map((cell) => h('th', { scope: 'col' }, rich(cell))))),
      h('tbody', null, b.rows.map((row) => h('tr', null, row.map((cell, i) => h(i ? 'td' : 'th', i ? { dataset: { label: plainText(b.head[i]) } } : { scope: 'row' }, h('span', null, rich(cell))))))))),

  analogy: (b) => h('section', { class: 'analogy' },
    h('p', { class: 'analogy-kicker' }, 'من الحياة اليومية'),
    h('h2', null, b.title),
    h('p', null, rich(b.text)),
    h('dl', null, b.pairs.map(([real, code]) => h('div', null, h('dt', null, rich(real)), h('dd', null, rich(code)))))),

  code: (b, ctx) => h('section', { class: 'block-code' },
    h('h3', null, rich(b.title), b.source && h('span', { class: 'source' }, b.source)),
    codeView(b.code, { title: codeTitle(b) }),
    outputView(b.output),
    b.note && h('p', { class: 'note' }, rich(b.note)),
    h('div', { class: 'row' }, tryButton(b, ctx))),

  trace: (b) => traceBlock(b),
  whatif: (b, ctx) => whatifBlock(b, ctx),

  erratum: (b) => {
    const note = b.kind === 'note';
    return h('section', { class: `erratum${note ? ' soft' : ''}` },
      h('p', { class: 'erratum-kicker' }, icon('warn'), `${note ? 'ملاحظة على الملف الأصلي' : 'خطأ في الملف الأصلي'}، صفحة ${b.page}`),
      h('h3', null, rich(b.title)),
      h('p', null, rich(b.text)),
      h('div', { class: 'pair' },
        h('div', null, codeView(b.original, { title: note ? 'كما ورد' : 'الأصل', copy: false }), outputView(b.originalOutput, { error: isError(b.originalOutput) })),
        h('div', null, codeView(b.corrected, { title: note ? 'للمقارنة' : 'بعد التصحيح' }), outputView(b.correctedOutput))),
      h('p', null, h('strong', null, 'التفسير: '), rich(b.why)));
  },

  check: (b, ctx) => checkBlock(b, ctx),

  practice: (b, { course }) => h('section', { class: 'practice-links' }, h('h3', null, 'تدرّب على هذه الفكرة'),
    h('ul', null, b.ids.map((qid) => {
      const question = course.byId.get(qid);
      return h('li', null, h('a', { href: questionHref(question) }, icon(TYPES[question.type].icon), h('span', null, question.title), h('small', null, TYPES[question.type].short)));
    }))),
};

function tryButton(block, { snippets }) {
  return h('button', { class: 'btn small ghost', type: 'button', onclick: () => openPlayground({ code: block.code, prelude: block.prelude ? snippets[block.prelude].code : '' }) }, icon('play'), 'عدّل وجرّب');
}

function traceBlock(block) {
  const view = codeView(block.code, { copy: false, title: 'السطر المميز على وشك التنفيذ' });
  let position = 0;
  const counter = h('span', { class: 'trace-count' });
  const note = h('p', { class: 'trace-note' });
  const vars = h('dl', { class: 'trace-vars', dir: 'ltr' });
  const printed = h('pre', { dir: 'ltr' });
  const back = h('button', { class: 'btn small ghost', type: 'button', onclick: () => go(position - 1) }, icon('prev'), 'السابق');
  const forward = h('button', { class: 'btn small primary', type: 'button', onclick: () => go(position === block.steps.length - 1 ? 0 : position + 1) });

  function go(target) {
    position = Math.max(0, Math.min(block.steps.length - 1, target));
    const step = block.steps[position];
    const last = position === block.steps.length - 1;
    view.mark([step.line]);
    // على الشاشات الضيقة صندوق الكود محدود الارتفاع: نحرّكه داخلياً دون تحريك الصفحة
    const box = view.querySelector('.code-scroll');
    const active = view.querySelector('.ln.focus');
    if (box.scrollHeight > box.clientHeight) box.scrollTop = active.offsetTop - box.offsetTop - box.clientHeight / 2;
    counter.textContent = `الخطوة ${position + 1} من ${block.steps.length}، السطر ${step.line}`;
    note.replaceChildren(rich(step.text));
    vars.replaceChildren(...step.vars.map(([name, value]) => h('div', null, h('dt', null, name), h('dd', null, value))));
    vars.hidden = step.vars.length === 0;
    printed.textContent = step.output || 'لم يُطبع شيء بعد';
    printed.className = step.output ? '' : 'no-output';
    printed.dir = step.output ? 'ltr' : 'rtl';
    back.disabled = position === 0;
    forward.replaceChildren(last ? 'من البداية' : 'التالي', icon(last ? 'reset' : 'next'));
  }

  const el = h('section', { class: 'trace' },
    h('h3', null, icon('play'), `تتبّع: ${block.title}`),
    h('div', { class: 'trace-grid' }, view,
      h('div', { class: 'trace-side' },
        h('div', { class: 'trace-controls' }, back, forward),
        h('div', { role: 'status' }, counter, note),
        vars,
        h('div', { class: 'trace-out' }, h('span', null, 'طُبع حتى الآن'), printed))));
  el.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft') { go(position + 1); event.preventDefault(); }
    if (event.key === 'ArrowRight') { go(position - 1); event.preventDefault(); }
  });
  go(0);
  return el;
}

function whatifBlock(block, ctx) {
  return h('section', { class: 'whatif' }, h('h3', null, icon('shuffle'), rich(block.title)),
    block.items.map((item) => {
      const answer = h('div', { hidden: true }, outputView(item.output, { error: isError(item.output) }), h('p', null, rich(item.text)));
      const reveal = h('button', { class: 'btn small primary', type: 'button', onclick: () => { answer.hidden = false; reveal.remove(); } }, 'توقّع أولاً، ثم اكشف الناتج');
      return h('details', null, h('summary', null, h('span', null, rich(item.change))),
        h('div', { class: 'whatif-body' }, codeView(item.code, { title: codeTitle(item) }), h('div', { class: 'row' }, reveal, tryButton(item, ctx)), answer));
    }));
}

function checkBlock(block, { lecture, section, position, slot }) {
  const saved = slot.study[section.id]?.checks?.[position];
  const reply = h('p', { class: 'check-reply', role: 'status' });
  const buttons = block.options.map((option, index) => h('button', { class: 'option', type: 'button', onclick: () => choose(index, true) }, h('span', null, rich(option))));
  function choose(index, store) {
    const ok = index === block.answer;
    buttons.forEach((button, i) => { button.className = `option${i === index ? (ok ? ' good' : ' bad') : ''}`; button.setAttribute('aria-pressed', String(i === index)); });
    reply.className = `check-reply ${ok ? 'good' : 'bad'}`;
    reply.replaceChildren(icon(ok ? 'check' : 'x'), h('span', null, rich(block.feedback[index])));
    if (store) update((state) => { ((lectureState(state, lecture.number).study[section.id] ||= {}).checks ||= {})[position] = index; });
  }
  if (saved !== undefined && saved < buttons.length) choose(saved, false);
  return h('section', { class: 'quick-check' }, h('h3', null, 'تحقق من فهمك'), h('p', null, rich(block.question)), h('div', { class: 'options' }, buttons), reply);
}
