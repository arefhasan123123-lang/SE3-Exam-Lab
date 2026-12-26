import { h, icon, callout, confirmDialog, openSheet, plural, NOUN, toast } from '../dom.js';
import { codeView, preludeView } from '../codeview.js';
import { createEditor } from '../editor.js';
import { TYPES, TYPE_ORDER, loadQuestions } from '../data.js';
import { load, update } from '../store.js';
import { KINDS, DEFAULT_MARKS, limitOf, suggestMinutes, generateExam, submitExam, isAnswered, examTitle } from '../exam-core.js';
import { BUG_LOCATION_SHARE } from '../grade.js';
import { questionPrompt, starterOf, outputArea, RAISES_NOTE } from './practice.js';
import { mcqOptions, mcqStem } from './mcq.js';
import { crumbs, lectureCrumb, lecturePicker, formatDate, dock } from '../ui.js';

const sumOf = (object) => Object.values(object).reduce((a, b) => a + b, 0);
const MARK_NOUN = { output: 'سؤال خرج', write: 'سؤال كتابة', bug: 'سؤال أخطاء', mcq: 'سؤال أتمتة' };

// ---------------------------------------------------------------- إعداد الامتحان
export async function examSetup({ course, lecture, navigate }) {
  const all = course.open.map(({ number }) => number);
  const config = { kind: 'full', lectures: lecture ? [lecture.number] : [...all], counts: {}, marks: { ...DEFAULT_MARKS }, minutes: 90 };
  const limit = (type) => limitOf(course, config.lectures, type);

  // ------------------------------------------------ 1. المحاضرات
  const allButton = h('button', { class: 'lecture-pick all', type: 'button', onclick: () => setLectures(config.lectures.length === all.length ? [all[0]] : [...all]) }, 'الكل');
  const picker = lecturePicker(course, { multi: true, label: 'محاضرات الامتحان', selected: () => config.lectures, onPick: (number) => {
    // أول ضغطة والكل مختار تعني «هذه وحدها»، وهي النية الغالبة
    if (config.lectures.length === all.length) return setLectures([number]);
    const next = config.lectures.includes(number) ? config.lectures.filter((n) => n !== number) : [...config.lectures, number].sort((a, b) => a - b);
    return next.length ? setLectures(next) : toast('اختر محاضرة واحدة على الأقل');
  } });
  picker.prepend(allButton);
  const scopeNote = h('p', { class: 'note' });

  function setLectures(numbers) {
    config.lectures = numbers;
    if (config.kind === 'custom') TYPE_ORDER.forEach((type) => { config.counts[type] = Math.min(config.counts[type], limit(type)); });
    else applyKind(config.kind);
    paint();
  }

  // ------------------------------------------------ 2. النوع
  // عدد الأسئلة قد يفوق المتاح في محاضرة واحدة، فيُخفَّض هو والمدة معاً
  function applyKind(kind) {
    config.kind = kind;
    const preset = KINDS[kind];
    config.counts = Object.fromEntries(TYPE_ORDER.map((type) => [type, Math.min(preset.counts[type], limit(type))]));
    const complete = TYPE_ORDER.every((type) => config.counts[type] === preset.counts[type]);
    config.minutes = complete ? preset.minutes : suggestMinutes(config.counts);
  }
  const kinds = Object.entries(KINDS).map(([key, preset]) => h('button', { class: 'preset', type: 'button', dataset: { key }, onclick: () => { applyKind(key); paint(); } }, h('strong', null, preset.name), h('span')));

  // ------------------------------------------------ 3. التخصيص
  function stepper(label, get, set, min, max) {
    const value = h('output', null);
    const change = (delta) => { set(Math.min(max(), Math.max(min, get() + delta))); paint(); };
    const less = h('button', { type: 'button', 'aria-label': `إنقاص ${label}`, onclick: () => change(-1) }, '−');
    const more = h('button', { type: 'button', 'aria-label': `زيادة ${label}`, onclick: () => change(1) }, '+');
    const el = h('div', { class: 'stepper' }, less, value, more);
    el.refresh = () => { value.textContent = String(get()); less.disabled = get() <= min; more.disabled = get() >= max(); };
    return el;
  }
  const steppers = [];
  const rows = TYPE_ORDER.map((type) => {
    const count = stepper(`عدد أسئلة ${TYPES[type].name}`, () => config.counts[type], (v) => {
      config.counts[type] = v; config.kind = 'custom'; config.minutes = suggestMinutes(config.counts);
    }, 0, () => limit(type));
    const mark = stepper(`علامة ${MARK_NOUN[type]}`, () => config.marks[type], (v) => { config.marks[type] = v; }, 1, () => 30);
    const available = h('small');
    steppers.push(count, mark, { refresh: () => { available.textContent = `حتى ${limit(type)}`; } });
    return h('div', { class: 'custom-row' }, h('div', { class: 'custom-name' }, icon(TYPES[type].icon), h('span', null, h('strong', null, TYPES[type].name), available)),
      h('div', { class: 'custom-field' }, h('span', null, 'العدد'), count), h('div', { class: 'custom-field' }, h('span', null, 'علامة السؤال'), mark));
  });
  const minutesInput = h('input', { type: 'number', inputmode: 'numeric', min: '5', max: '240', step: '5', id: 'minutes', oninput: () => { config.minutes = Number(minutesInput.value); config.kind = 'custom'; paint(false); } });

  // ------------------------------------------------ الملخص والبدء
  const start = h('button', { class: 'btn primary', type: 'button', onclick: begin }, icon('play'), 'ابدأ الامتحان');
  const summary = h('p', { class: 'start-summary', role: 'status' });
  function paint(syncMinutes = true) {
    if (syncMinutes) minutesInput.value = String(config.minutes);
    picker.refresh();
    allButton.setAttribute('aria-pressed', String(config.lectures.length === all.length));
    steppers.forEach((item) => item.refresh());
    kinds.forEach((button) => {
      const preset = KINDS[button.dataset.key];
      const count = TYPE_ORDER.reduce((sum, type) => sum + Math.min(preset.counts[type], limit(type)), 0);
      button.lastChild.textContent = `${plural(count, NOUN.question)}`;
      button.setAttribute('aria-pressed', String(config.kind === button.dataset.key));
    });
    const training = config.counts.mcq > 0 && !config.lectures.some((n) => course.lecture(n).mcq.some((q) => q.official));
    scopeNote.textContent = training ? 'لا توجد أسئلة رسمية عن هذه المحاضرة، فأسئلة الأتمتة هنا تدريبية من إعداد المنصة.' : config.lectures.length === all.length ? 'امتحان شامل يوزع الأسئلة على المحاضرات الثماني.' : 'توزَّع الأسئلة بالتوازن على المحاضرات المختارة.';
    const questions = sumOf(config.counts);
    const marks = TYPE_ORDER.reduce((sum, type) => sum + config.counts[type] * config.marks[type], 0);
    const validTime = config.minutes >= 5 && config.minutes <= 240;
    start.disabled = questions === 0 || !validTime;
    summary.replaceChildren(...(questions === 0 ? ['اختر سؤالاً واحداً على الأقل'] : !validTime ? ['المدة من 5 إلى 240 دقيقة']
      : [h('strong', null, plural(questions, NOUN.question)), h('span', null, plural(config.minutes, NOUN.minute)), h('span', null, plural(marks, NOUN.mark))]));
  }
  function begin() {
    update((state) => { state.exam ||= generateExam(course, config); });
    navigate('#/exam');
  }
  applyKind('full');
  paint();

  const past = load().exams.slice(-4).reverse();
  return {
    title: 'الامتحان',
    el: h('div', { class: 'exam-setup' },
      lecture && crumbs(lectureCrumb(lecture), 'الامتحان'),
      h('h1', null, 'محاكاة الامتحان الورقي'),
      h('p', { class: 'lead' }, 'امتحان جديد في كل مرة، مع تفضيل الأسئلة والأرقام التي لم تظهر لك حديثاً.'),
      h('section', null, h('h2', null, 'المحاضرات'), picker, scopeNote),
      h('section', null, h('h2', null, 'نوع الامتحان'), h('div', { class: 'presets' }, kinds)),
      h('details', { class: 'customize' }, h('summary', null, icon('gear'), h('span', null, h('strong', null, 'تخصيص'), h('small', null, 'الأعداد والعلامات والمدة'))),
        h('div', { class: 'customize-body' }, rows,
          h('div', { class: 'custom-row' }, h('div', { class: 'custom-name' }, icon('clock'), h('label', { for: 'minutes' }, h('strong', null, 'المدة بالدقائق'), h('small', null, 'من 5 إلى 240'))), h('div', { class: 'custom-field' }, minutesInput)),
          h('p', { class: 'note' }, 'لم يحدد الدكتور توزيعاً رسمياً للعلامات. هذا توزيع افتراضي يمكنك تعديله.'))),
      h('div', { class: 'start-bar' }, summary, start),
      callout('exam', 'أثناء الامتحان', 'لا تشغيل للكود، ولا دخول إلى الشرح أو الحلول. المؤقت يستمر حتى لو أغلقت الصفحة، وإجاباتك تُحفظ أولاً بأول.'),
      h('details', { class: 'more' }, h('summary', null, 'كيف تُحسب العلامة؟'),
        h('ul', { class: 'bullets' },
          h('li', null, h('strong', null, 'الخرج: '), 'علامة عن كل سطر صحيح في مكانه.'),
          h('li', null, h('strong', null, 'الكتابة: '), 'نسبة الاختبارات الناجحة عند تشغيل كودك بعد التسليم. كسر سلوك كان يعمل يخصم.'),
          h('li', null, h('strong', null, 'تصحيح الأخطاء: '), `${BUG_LOCATION_SHARE * 100}% لتحديد السطر، والباقي لنجاح الإصلاح في الاختبارات.`),
          h('li', null, h('strong', null, 'الأتمتة: '), 'وفق مفتاح الإجابات الرسمي.')),
        h('p', null, 'إذا تعذر تشغيل Python بعد التسليم، تتحول أسئلة الكود إلى مراجعة ذاتية وتظهر علامتها منفصلة عن التصحيح الآلي.')),
      past.length > 0 && h('section', null, h('h2', null, 'امتحاناتك الأخيرة'), examHistory(past, course))),
  };
}

export function examHistory(exams, course) {
  return h('ul', { class: 'question-list' }, exams.map((exam) => h('li', null, h('a', { href: `#/result/${exam.id}` },
    h('span', { class: 'status-dot' }, icon('exam')),
    h('span', { class: 'question-name' }, h('strong', null, examTitle(exam, course.open.length)),
      h('small', null, `${formatDate(exam.submittedAt)}، ${plural(exam.items.length, NOUN.question)}${exam.final?.selfMarks ? '، جزء منه مراجعة ذاتية' : ''}`)),
    h('span', { class: `question-state${exam.final ? ' percent' : ''}` }, exam.final ? `${exam.final.percent}%` : 'بانتظار التصحيح')))));
}

// ---------------------------------------------------------------- أثناء الامتحان
export async function examRun({ course, navigate }) {
  const { exam } = load();
  const questions = await loadQuestions(exam.items.map((item) => item.id));
  const cleanups = [];
  const answers = structuredClone(exam.answers);
  let flags = [...exam.flags];
  let position = Math.min(exam.current || 0, exam.items.length - 1);
  let submitting = false;
  let saveTimer = null;

  // ------------------------------------------------ الحفظ التلقائي
  const saved = h('span', { class: 'saved', 'aria-label': 'محفوظ' }, icon('check'), h('span', null, 'محفوظ'));
  const persist = (change) => update((state) => { if (state.exam?.id === exam.id) change(state.exam); });
  const paintSaved = (done) => { saved.classList.toggle('busy', !done); saved.lastChild.textContent = done ? 'محفوظ' : 'يحفظ'; };
  function flush() {
    if (!saveTimer) return;
    clearTimeout(saveTimer);
    saveTimer = null;
    persist((e) => { e.answers = answers; e.flags = flags; });
    paintSaved(true);
  }
  function touch(patch) {
    answers[position] = { ...answers[position], ...patch };
    paintSaved(false);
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
  const answered = (i) => isAnswered(exam.items[i], answers[i], questions.get(exam.items[i].id));
  const missing = () => exam.items.map((_, i) => i).filter((i) => !answered(i)).map((i) => i + 1);
  function map(onPick) {
    const list = h('ol', { class: 'exam-nav' }, exam.items.map((item, i) => h('li', null, h('button', { type: 'button', onclick: () => onPick(i) }, String(i + 1)))));
    paintMap(list);
    return list;
  }
  function paintMap(list) {
    [...list.children].forEach((li, i) => {
      const button = li.firstChild;
      const flagged = flags.includes(i);
      const done = answered(i);
      button.className = `${done ? 'answered' : ''}${flagged ? ' flagged' : ''}`;
      button.setAttribute('aria-current', i === position ? 'true' : 'false');
      button.setAttribute('aria-label', `السؤال ${i + 1}، ${TYPES[exam.items[i].type].name}${done ? '، مُجاب' : '، دون إجابة'}${flagged ? '، معلَّم للمراجعة' : ''}`);
    });
  }
  const side = map((i) => go(i));
  const host = h('section', { class: 'exam-paper' });
  const flagButton = h('button', { class: 'flag-btn', type: 'button', onclick: () => {
    flags = flags.includes(position) ? flags.filter((i) => i !== position) : [...flags, position];
    touch({});
  } });
  const bar = dock({
    onBack: () => go(position - 1),
    onForward: () => (position + 1 < exam.items.length ? go(position + 1) : ask()),
    onList: () => openSheet('أسئلة الامتحان', (close) => {
      const left = missing().length;
      return h('div', null, h('p', { class: 'muted' }, left ? `بقي ${plural(left, NOUN.question)} دون إجابة.` : 'أجبت عن كل الأسئلة.'),
        map((i) => { close(); go(i); }),
        h('p', { class: 'legend' }, h('span', { class: 'answered' }, 'مُجاب'), h('span', { class: 'flagged' }, 'للمراجعة'), h('span', null, 'دون إجابة')),
        h('div', { class: 'row stretch' }, h('button', { class: 'btn primary', type: 'button', onclick: () => { close(); ask(); } }, icon('check'), 'سلّم الامتحان')));
    }),
  });

  function paintNav() {
    paintMap(side);
    const on = flags.includes(position);
    flagButton.setAttribute('aria-pressed', String(on));
    flagButton.replaceChildren(icon('flag'), h('span', null, on ? 'للمراجعة' : 'علّم للمراجعة'));
    const last = position + 1 === exam.items.length;
    bar.paint({ position, count: exam.items.length, forwardLabel: last ? 'تسليم' : 'التالي', strong: true });
  }

  function go(target) {
    flush();
    position = Math.max(0, Math.min(exam.items.length - 1, target));
    persist((e) => { e.current = position; });
    const item = exam.items[position];
    host.replaceChildren(
      h('div', { class: 'exam-question-head' },
        h('div', null, h('h1', null, `السؤال ${position + 1}`), h('p', { class: 'muted' }, `${TYPES[item.type].name}، ${plural(item.max, NOUN.mark)}`)), flagButton),
      ...questionForm(item, answers[position] || {}).filter(Boolean));
    paintNav();
    window.scrollTo(0, 0);
  }

  function questionForm(item, answer) {
    const question = questions.get(item.id);
    if (item.type === 'output') {
      return [
        preludeView(question),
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
      questionPrompt(question),
      preludeView(question),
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
    const left = missing();
    const names = left.length > 12 ? `${left.slice(0, 12).join('، ')} وغيرها` : left.join('، ');
    const ok = await confirmDialog({
      title: 'تسليم الامتحان؟',
      body: left.length ? `بقي ${plural(left.length, NOUN.question)} دون إجابة (${names}). لا يمكنك التعديل بعد التسليم.` : 'أجبت عن كل الأسئلة. لا يمكنك التعديل بعد التسليم.',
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
    const id = submitExam(questions, { auto });
    if (auto) toast('انتهى الوقت، وسُلّمت إجاباتك تلقائياً');
    navigate(id ? `#/result/${id}` : '#/exams');
  }

  go(position);
  tick();
  return {
    title: 'الامتحان', focus: true,
    cleanup: () => cleanups.forEach((fn) => fn()),
    el: h('div', { class: 'exam' },
      h('div', { class: 'exam-bar' }, h('div', { class: 'exam-clock' }, icon('clock'), clock, announce), h('span', { class: 'exam-name' }, examTitle(exam, course.open.length)), saved, h('button', { class: 'btn small ghost', type: 'button', onclick: ask }, 'تسليم')),
      side, host, bar.el),
  };
}

// تظهر عند محاولة فتح أي صفحة أخرى أثناء امتحان جارٍ.
export function examLock({ navigate, rerender }) {
  return {
    title: 'امتحان جارٍ',
    el: h('section', { class: 'lock' }, icon('lock'), h('h1', null, 'لديك امتحان جارٍ'),
      h('p', null, 'الشرح والحلول مغلقة حتى تسلّم الامتحان. المؤقت ما زال يعمل.'),
      h('div', { class: 'stack' },
        h('a', { class: 'btn primary', href: '#/exam' }, icon('exam'), 'عد إلى الامتحان'),
        h('button', { class: 'btn ghost', type: 'button', onclick: async () => {
          if (!(await confirmDialog({ title: 'تسليم الامتحان الآن؟', body: 'ستُصحَّح الإجابات المحفوظة كما هي.', confirm: 'سلّم' }))) return;
          const { exam } = load();
          if (!exam) { rerender(); return; }
          try { navigate(`#/result/${submitExam(await loadQuestions(exam.items.map((i) => i.id)))}`); } catch { toast('تعذر تحميل الأسئلة. تحقق من الاتصال، إجاباتك محفوظة.', 'bad'); }
        } }, 'سلّمه الآن'),
        h('button', { class: 'btn ghost', type: 'button', onclick: async () => {
          if (await confirmDialog({ title: 'إلغاء الامتحان؟', body: 'تُحذف إجاباته ولا تُسجَّل له نتيجة.', confirm: 'ألغِ الامتحان', danger: true })) {
            update((state) => { state.exam = null; });
            rerender();
          }
        } }, 'ألغِه دون نتيجة'))),
  };
}
