import { h, icon, callout, confirmDialog, plural, NOUN, toast } from '../dom.js';
import { codeView, preludeView } from '../codeview.js';
import { createEditor } from '../editor.js';
import { TYPES } from '../data.js';
import { load, update } from '../store.js';
import { PRESETS, DEFAULT_MARKS, TYPE_ORDER, generateExam, submitExam, isAnswered } from '../exam-core.js';
import { BUG_LOCATION_SHARE } from '../grade.js';
import { questionPrompt, starterOf, outputArea, RAISES_NOTE } from './practice.js';
import { mcqOptions, mcqStem } from './mcq.js';
import { lectureName } from './home.js';

export const formatDate = (time) => new Intl.DateTimeFormat('ar-SY-u-nu-latn', { day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit' }).format(time);
const sumOf = (object) => Object.values(object).reduce((a, b) => a + b, 0);

// ---------------------------------------------------------------- إعداد الامتحان
export async function examSetup({ lecture, navigate }) {
  const config = { minutes: PRESETS.full.minutes, counts: { ...PRESETS.full.counts }, marks: { ...DEFAULT_MARKS } };
  const summary = h('tbody');
  const totalCell = h('td');
  const countCell = h('td');
  const cells = {};
  const start = h('button', { class: 'btn primary', type: 'button', onclick: begin }, icon('play'), 'ابدأ الامتحان');
  const minutesInput = h('input', { type: 'number', min: '5', max: '240', step: '5', id: 'minutes', oninput: () => { config.minutes = Number(minutesInput.value); paint(); } });
  minutesInput.value = String(config.minutes);
  const presets = Object.entries(PRESETS).map(([key, preset]) => h('button', { class: 'preset', type: 'button', dataset: { key }, onclick: () => {
    Object.assign(config.counts, preset.counts);
    config.minutes = preset.minutes;
    minutesInput.value = String(preset.minutes);
    build(); paint();
  } }, h('strong', null, `امتحان ${preset.name}`), h('span', null, `${plural(preset.minutes, NOUN.minute)}، ${plural(sumOf(preset.counts), NOUN.question)}`)));

  function stepper(label, get, set, min, max) {
    const value = h('output', null, String(get()));
    const change = (delta) => { set(Math.min(max, Math.max(min, get() + delta))); value.textContent = String(get()); paint(); };
    return h('div', { class: 'stepper' },
      h('button', { type: 'button', 'aria-label': `زيادة ${label}`, onclick: () => change(1) }, '+'), value,
      h('button', { type: 'button', 'aria-label': `إنقاص ${label}`, onclick: () => change(-1) }, '−'));
  }
  function build() {
    summary.replaceChildren(...TYPE_ORDER.map((type) => {
      const info = TYPES[type];
      cells[type] = h('td');
      return h('tr', null, h('th', { scope: 'row' }, icon(info.icon), ' ', info.name),
        h('td', null, stepper(`عدد أسئلة ${info.name}`, () => config.counts[type], (v) => { config.counts[type] = v; }, 0, lecture[info.key].length)),
        h('td', null, stepper(`علامة سؤال ${info.name}`, () => config.marks[type], (v) => { config.marks[type] = v; }, 1, 30)),
        cells[type]);
    }));
  }
  function paint() {
    TYPE_ORDER.forEach((type) => { cells[type].textContent = String(config.counts[type] * config.marks[type]); });
    totalCell.textContent = String(TYPE_ORDER.reduce((sum, t) => sum + config.counts[t] * config.marks[t], 0));
    countCell.textContent = String(sumOf(config.counts));
    start.disabled = sumOf(config.counts) === 0 || !(config.minutes >= 5 && config.minutes <= 240);
    presets.forEach((button) => {
      const preset = PRESETS[button.dataset.key];
      button.setAttribute('aria-pressed', String(config.minutes === preset.minutes && TYPE_ORDER.every((t) => preset.counts[t] === config.counts[t])));
    });
  }
  function begin() {
    if (!load().exam) update((state) => { state.exam = generateExam(lecture, config); });
    navigate('#/exam');
  }
  build(); paint();

  const past = load().exams.filter((e) => e.lecture === lecture.number).slice(-5).reverse();
  return {
    title: 'محاكاة الامتحان',
    el: h('div', null,
      h('p', { class: 'crumbs' }, h('a', { href: `#/l/${lecture.number}` }, lectureName(lecture.number)), ' / الامتحان'),
      h('h1', null, 'محاكاة الامتحان الورقي'),
      h('p', { class: 'lead' }, 'امتحان جديد في كل مرة من الأنواع الأربعة، مع تفضيل الأسئلة والأرقام التي لم تظهر لك حديثاً.'),
      h('div', { class: 'presets' }, presets),
      h('section', { class: 'panel' },
        h('div', { class: 'field-row' }, h('label', { for: 'minutes' }, icon('clock'), ' المدة بالدقائق (5 إلى 240)'), minutesInput),
        h('div', { class: 'table-wrap' }, h('table', { class: 'exam-table' },
          h('thead', null, h('tr', null, ['النوع', 'عدد الأسئلة', 'علامة السؤال', 'المجموع'].map((t) => h('th', { scope: 'col' }, t)))),
          summary,
          h('tfoot', null, h('tr', null, h('th', { scope: 'row' }, 'الإجمالي'), countCell, h('td'), totalCell)))),
        h('p', { class: 'note' }, 'لم يحدد الدكتور توزيعاً رسمياً للعلامات، فهذا توزيع افتراضي يمكنك تعديله.')),
      callout('exam', 'أثناء الامتحان', 'لا تشغيل للكود، ولا تلوين في محرر الإجابة، ولا دخول إلى الشرح أو الحلول. المؤقت يستمر حتى لو أغلقت الصفحة، وإجاباتك تُحفظ أولاً بأول.'),
      h('div', { class: 'row' }, start),
      h('section', { class: 'panel' }, h('h2', null, 'كيف تُحسب العلامة؟'),
        h('ul', { class: 'bullets' },
          h('li', null, h('strong', null, 'الخرج: '), 'علامة عن كل سطر صحيح في مكانه.'),
          h('li', null, h('strong', null, 'الكتابة: '), 'نسبة الاختبارات الناجحة عند تشغيل كودك بعد التسليم. كسر سلوك كان يعمل يخصم.'),
          h('li', null, h('strong', null, 'تصحيح الأخطاء: '), `${BUG_LOCATION_SHARE * 100}% لتحديد السطر، والباقي لنجاح الإصلاح في الاختبارات.`),
          h('li', null, h('strong', null, 'الأتمتة: '), 'وفق مفتاح الإجابات الرسمي.')),
        h('p', null, 'إذا تعذر تشغيل Python بعد التسليم، تتحول أسئلة الكود إلى مراجعة ذاتية وتظهر علامتها منفصلة عن التصحيح الآلي.')),
      past.length > 0 && h('section', null, h('h2', null, 'امتحاناتك الأخيرة'), examHistory(past))),
  };
}

export function examHistory(exams) {
  return h('ul', { class: 'question-list' }, exams.map((exam) => h('li', null, h('a', { href: `#/result/${exam.id}` },
    h('span', { class: 'status-dot' }, icon('exam')),
    h('span', { class: 'question-name' }, formatDate(exam.submittedAt),
      h('small', null, `${plural(exam.items.length, NOUN.question)}، ${plural(Math.max(1, Math.round((exam.submittedAt - exam.startedAt) / 60000)), NOUN.minute)}`)),
    h('span', { class: 'question-state' }, exam.final ? `${exam.final.percent}%${exam.final.selfMarks ? ' (جزء منها مراجعة ذاتية)' : ''}` : 'بانتظار التصحيح')))));
}

// ---------------------------------------------------------------- أثناء الامتحان
export async function examRun({ lecture, navigate }) {
  const exam = load().exam;
  const cleanups = [];
  const answers = structuredClone(exam.answers);
  let flags = [...exam.flags];
  let position = Math.min(exam.current || 0, exam.items.length - 1);
  let submitting = false;
  let saveTimer = null;

  // ------------------------------------------------ الحفظ التلقائي
  const saved = h('span', { class: 'saved' }, icon('check'), 'محفوظ');
  const persist = (change) => update((state) => { if (state.exam?.id === exam.id) change(state.exam); });
  function flush() {
    if (!saveTimer) return;
    clearTimeout(saveTimer);
    saveTimer = null;
    persist((e) => { e.answers = answers; e.flags = flags; });
    saved.replaceChildren(icon('check'), 'محفوظ');
  }
  function touch(patch) {
    answers[position] = { ...answers[position], ...patch };
    saved.replaceChildren('يجري الحفظ...');
    clearTimeout(saveTimer);
    saveTimer = setTimeout(flush, 350);
    paintNav();
  }
  window.addEventListener('pagehide', flush);
  document.addEventListener('visibilitychange', flush);
  cleanups.push(() => {
    window.removeEventListener('pagehide', flush);
    document.removeEventListener('visibilitychange', flush);
    flush();
  });

  // ------------------------------------------------ المؤقت
  // يعتمد على وقت النهاية المحفوظ وليس على العدّ، فلا يتأثر بإعادة التحميل أو نوم الجهاز
  const clock = h('span', { class: 'clock', role: 'timer' });
  const announce = h('span', { class: 'sr', role: 'status' });
  const warnings = [300, 60].filter((mark) => exam.endsAt - Date.now() > mark * 1000);
  function tick() {
    const seconds = Math.ceil(Math.max(0, exam.endsAt - Date.now()) / 1000);
    clock.textContent = `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
    clock.classList.toggle('low', seconds <= 300);
    if (warnings.length && seconds <= warnings[0]) {
      const text = `بقي ${plural(warnings.shift() / 60, NOUN.minute)}`;
      announce.textContent = text;
      toast(text);
    }
    if (seconds === 0) submit(true);
  }
  const interval = setInterval(tick, 500);
  cleanups.push(() => clearInterval(interval));

  // ------------------------------------------------ التنقل
  const answered = (i) => isAnswered(exam.items[i], answers[i], lecture.byId[exam.items[i].id]);
  const nav = h('ol', { class: 'exam-nav' }, exam.items.map((item, i) => h('li', null, h('button', { type: 'button', onclick: () => go(i) }, String(i + 1)))));
  const host = h('section', { class: 'exam-paper' });
  const flagButton = h('button', { class: 'btn ghost', type: 'button', onclick: () => {
    flags = flags.includes(position) ? flags.filter((i) => i !== position) : [...flags, position];
    touch({});
  } });
  const back = h('button', { class: 'btn ghost', type: 'button', onclick: () => go(position - 1) }, icon('prev'), 'السابق');
  const forward = h('button', { class: 'btn ghost', type: 'button', onclick: () => go(position + 1) }, 'التالي', icon('next'));

  function paintNav() {
    [...nav.children].forEach((li, i) => {
      const button = li.firstChild;
      const flagged = flags.includes(i);
      button.className = `${answered(i) ? 'answered' : ''}${flagged ? ' flagged' : ''}`;
      button.setAttribute('aria-current', i === position ? 'true' : 'false');
      button.setAttribute('aria-label', `السؤال ${i + 1}${answered(i) ? '، مُجاب' : '، دون إجابة'}${flagged ? '، معلَّم للمراجعة' : ''}`);
    });
    const on = flags.includes(position);
    flagButton.setAttribute('aria-pressed', String(on));
    flagButton.replaceChildren(icon('flag'), on ? 'أزل العلامة' : 'علّم للمراجعة');
  }

  function go(target) {
    flush();
    position = Math.max(0, Math.min(exam.items.length - 1, target));
    persist((e) => { e.current = position; });
    const item = exam.items[position];
    host.replaceChildren(
      h('div', { class: 'exam-question-head' }, h('h1', null, `السؤال ${position + 1}: ${TYPES[item.type].name}`), h('span', { class: 'marks' }, plural(item.max, NOUN.mark))),
      ...questionForm(item, answers[position] || {}).filter(Boolean));
    back.disabled = position === 0;
    forward.disabled = position === exam.items.length - 1;
    paintNav();
    window.scrollTo(0, 0);
  }

  function questionForm(item, answer) {
    const question = lecture.byId[item.id];
    if (item.type === 'output') {
      return [
        preludeView(lecture, question),
        codeView(question.variants[item.variant].code, { title: 'ما الذي يطبعه هذا الكود؟', copy: false }),
        question.raises && callout('note', 'انتبه', RAISES_NOTE),
        h('label', { class: 'field-label', for: 'answer' }, 'الخرج، كل سطر طباعة في سطر'),
        outputArea(answer.text || '', (text) => touch({ text }), 7),
      ];
    }
    if (item.type === 'mcq') {
      return [...mcqStem(question), mcqOptions(question, { chosen: answer.choice ?? null, onChoose: (choice) => touch({ choice }), name: `exam-${position}` })];
    }
    const isBug = item.type === 'bug';
    const editor = createEditor({ value: answer.code ?? starterOf(question), plain: true, label: 'إجابتك', onChange: (code) => touch({ code }) });
    return [
      questionPrompt(question, { hint: false }),
      preludeView(lecture, question),
      isBug && codeView(question.buggy, { title: 'اختر سطر الخطأ (سطر واحد أو سطران)', copy: false, picked: answer.lines || [], onPick: (lines) => touch({ lines }) }),
      h('h2', { class: 'field-label' }, isBug ? 'الكود بعد الإصلاح' : 'اكتب إجابتك'),
      editor.el,
      isBug && whyField(answer),
    ];
  }

  function whyField(answer) {
    const area = h('textarea', { id: 'why', class: 'text-area', rows: '3' });
    area.value = answer.why || '';
    area.addEventListener('input', () => touch({ why: area.value }));
    return h('div', null, h('label', { class: 'field-label', for: 'why' }, 'سبب الخطأ باختصار ', h('small', null, '(اختياري، تقارنه بنفسك بعد التسليم ولا يدخل في العلامة)')), area);
  }

  // ------------------------------------------------ التسليم
  async function ask() {
    flush();
    const missing = exam.items.map((_, i) => i).filter((i) => !answered(i)).map((i) => i + 1);
    const ok = await confirmDialog({
      title: 'تسليم الامتحان؟',
      body: missing.length ? `أسئلة دون إجابة: ${missing.join('، ')}. لا يمكنك التعديل بعد التسليم.` : 'أجبت عن كل الأسئلة. لا يمكنك التعديل بعد التسليم.',
      confirm: 'سلّم', cancel: 'متابعة الحل',
    });
    if (ok) submit(false);
  }
  function submit(auto) {
    if (submitting) return;
    submitting = true;
    flush();
    clearInterval(interval);
    document.querySelectorAll('dialog[open]').forEach((dialog) => dialog.close('no'));
    const id = submitExam(lecture, { auto });
    if (auto) toast('انتهى الوقت، وسُلّمت إجاباتك تلقائياً');
    navigate(id ? `#/result/${id}` : `#/l/${lecture.number}/exam`);
  }

  go(position);
  tick();
  return {
    title: 'الامتحان',
    cleanup: () => cleanups.forEach((fn) => fn()),
    el: h('div', { class: 'exam' },
      h('div', { class: 'exam-bar' }, h('div', { class: 'exam-clock' }, icon('clock'), clock, announce), saved, h('button', { class: 'btn small primary', type: 'button', onclick: ask }, 'تسليم')),
      nav, host,
      h('div', { class: 'pager' }, back, flagButton, forward)),
  };
}

// تظهر عند محاولة فتح أي صفحة أخرى أثناء امتحان جارٍ.
export function examLock({ lecture, navigate, rerender }) {
  return {
    title: 'امتحان جارٍ',
    el: h('section', { class: 'lock' }, icon('lock'), h('h1', null, 'لديك امتحان جارٍ'),
      h('p', null, 'الشرح والحلول مغلقة حتى تسلّم الامتحان. المؤقت ما زال يعمل.'),
      h('div', { class: 'row center' },
        h('a', { class: 'btn primary', href: '#/exam' }, icon('exam'), 'عد إلى الامتحان'),
        h('button', { class: 'btn ghost', type: 'button', onclick: async () => {
          if (await confirmDialog({ title: 'تسليم الامتحان الآن؟', body: 'ستُصحَّح الإجابات المحفوظة كما هي.', confirm: 'سلّم' })) navigate(`#/result/${submitExam(lecture)}`);
        } }, 'سلّمه الآن'),
        h('button', { class: 'btn ghost', type: 'button', onclick: async () => {
          if (await confirmDialog({ title: 'إلغاء الامتحان؟', body: 'تُحذف إجاباته ولا تُسجَّل له نتيجة.', confirm: 'ألغِ الامتحان', danger: true })) {
            update((state) => { state.exam = null; });
            rerender();
          }
        } }, 'ألغِه دون نتيجة'))),
  };
}
