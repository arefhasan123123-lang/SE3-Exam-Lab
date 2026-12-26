import { h, icon, rich, callout, levelBadge, toast, LEVELS, plural, NOUN } from '../dom.js';
import { codeView, outputView, preludeView } from '../codeview.js';
import { createEditor } from '../editor.js';
import { TYPES, questionHref, loadBank, preludeCode } from '../data.js';
import { load, lectureState, lectureStats, courseStats, recordAttempt, saveDraft, setLast, entryOf, mistakes, percentOf } from '../store.js';
import { gradeOutput, scoreTests, gradeLocation, sameCode } from '../grade.js';
import { gradeCode, warmUp } from '../runner.js';
import { statusLine, describeFailure, testReport } from '../runtime-ui.js';
import { lectureName, crumbs, lectureCrumb, lecturePicker, linkRow, formatDate } from '../ui.js';
import { reviewStep, startReview, endReview } from '../review-queue.js';
import { typeRows } from './home.js';

const INTRO = {
  output: 'اكتب ما يطبعه الكود سطراً بسطر كما ستفعل على الورق. التصحيح يقارن إجابتك بالخرج الحقيقي المأخوذ من Python.',
  write: 'اكتب الحل ثم شغّل الاختبارات. يُحكم على سلوك الكود وليس على شكله، فأي حل يحقق المطلوب مقبول.',
  bug: 'حدد سطر الخطأ أولاً، ثم أصلح الكود.',
};
export const RAISES_NOTE = 'هذا البرنامج يتوقف باستثناء غير معالج. اكتب كل ما طُبع قبله، ثم اسم نوع الاستثناء وحده في السطر الأخير.';

export function statusOf(entry) {
  if (!entry) return ['', 'لم تُجرَّب'];
  if (entry.last === false) return ['bad', 'تحتاج إعادة'];
  if (entry.solved) return ['good', 'محلول'];
  if (entry.solvedSelf) return ['self', 'مراجعة ذاتية'];
  return ['', 'جُرّبت'];
}

// ---------------------------------------------------------------- مركز التدريب
export async function practiceHub({ course, current }) {
  let number = Number(current);
  const host = h('section');
  const state = load();
  const stats = courseStats(state, course);
  const wrong = mistakes(state, course);
  const bankDone = course.official.filter((q) => entryOf(state, q)?.solved).length;
  function paint() {
    const lecture = course.lecture(number);
    host.replaceChildren(h('h2', null, `${lectureName(number)}: ${lecture.title}`), typeRows(lecture, lectureStats(state, lecture)));
  }
  paint();
  return {
    title: 'التدريب',
    el: h('div', null,
      h('h1', null, 'التدريب'),
      h('p', { class: 'lead' }, `${stats.total - course.lectures.reduce((sum, l) => sum + (l.mcq?.length || 0), 0)} تمرين كود و ${course.official.length} سؤال رسمي من بنك الدكتور.`),
      h('div', { class: 'link-rows' },
        linkRow({ href: '#/bank', name: 'list', title: 'بنك الأتمتة الرسمي كاملاً', note: 'الأسئلة المئة، تدريباً أو اختباراً', value: `${bankDone}/${course.official.length}`, percent: percentOf(bankDone, course.official.length) }),
        linkRow({ href: '#/mistakes', name: 'reset', title: 'مراجعة الأخطاء', note: wrong.length ? 'كل سؤال آخر إجابة لك عنه خاطئة' : 'لا أخطاء بانتظارك الآن', value: String(wrong.length) })),
      h('h2', null, 'اختر المحاضرة'),
      lecturePicker(course, { selected: () => [number], onPick: (n) => { number = n; paint(); } }),
      host),
  };
}

// ---------------------------------------------------------------- مراجعة الأخطاء
const FILTERS = [['all', 'الكل'], ...Object.entries(TYPES).map(([type, info]) => [type, info.short])];

export async function mistakesPage({ course, navigate }) {
  endReview();
  const state = load();
  const all = mistakes(state, course);
  let filter = 'all';
  const host = h('div');
  const chips = FILTERS.map(([key, label]) => h('button', { class: 'filter', type: 'button', onclick: () => { filter = key; paint(); } }, `${label} `, h('span', null, String(key === 'all' ? all.length : all.filter((q) => q.type === key).length))));
  function paint() {
    const shown = filter === 'all' ? all : all.filter((q) => q.type === filter);
    chips.forEach((chip, i) => chip.setAttribute('aria-pressed', String(FILTERS[i][0] === filter)));
    const open = (question) => { startReview(shown); navigate(questionHref(question)); };
    host.replaceChildren(...(shown.length ? [
      h('div', { class: 'row stretch' }, h('button', { class: 'btn primary', type: 'button', onclick: () => open(shown[0]) }, icon('play'), `راجعها بالترتيب (${shown.length})`)),
      h('div', { class: 'link-rows' }, shown.map((question) => {
        const entry = entryOf(state, question);
        return linkRow({ onclick: () => open(question), name: TYPES[question.type].icon, tone: 'bad', title: question.title, note: `المحاضرة ${question.lecture}، ${TYPES[question.type].name}، ${formatDate(entry.at)}` });
      })),
    ] : [h('p', { class: 'empty-state' }, icon('check'), all.length ? 'لا أخطاء من هذا النوع.' : 'لا توجد أخطاء للمراجعة. كل سؤال تخطئ فيه سيظهر هنا حتى تجيب عنه صحيحاً.')]));
  }
  paint();
  return {
    title: 'مراجعة الأخطاء',
    el: h('div', null, crumbs(['التدريب', '#/practice'], 'الأخطاء'), h('h1', null, 'مراجعة الأخطاء'),
      h('p', { class: 'lead' }, 'كل سؤال كانت آخر إجابة لك عنه خاطئة، من التدريب أو الامتحان. يخرج السؤال من القائمة عند أول إجابة صحيحة.'),
      all.length > 0 && h('div', { class: 'filters', role: 'group', 'aria-label': 'نوع السؤال' }, chips), host),
  };
}

// ---------------------------------------------------------------- قائمة نوع واحد
export async function questionList({ course, lecture, type, navigate }) {
  const info = TYPES[type];
  const slot = lectureState(load(), lecture.number);
  const questions = lecture[info.key];
  const next = questions.find((q) => !slot.q[q.id]?.solved) || questions[0];
  const solved = questions.filter((q) => slot.q[q.id]?.solved).length;
  return {
    title: info.name,
    el: h('div', null,
      crumbs(lectureCrumb(lecture), info.name),
      h('h1', null, info.name), h('p', { class: 'lead' }, INTRO[type]),
      lecturePicker(course, { selected: () => [lecture.number], onPick: (n) => navigate(`#/l/${n}/${info.path}`) }),
      h('div', { class: 'row stretch' }, h('a', { class: 'btn primary', href: questionHref(next) }, icon('play'), h('span', { class: 'clip' }, `${solved ? 'تابع' : 'ابدأ'}: ${next.title}`))),
      [1, 2, 3].map((level) => {
        const group = questions.filter((q) => q.level === level);
        return group.length > 0 && h('section', null, h('h2', { class: 'level-title' }, `المستوى ${LEVELS[level]}`, h('small', null, plural(group.length, NOUN.exercise))), h('ul', { class: 'question-list' }, group.map((q) => {
          const [tone, label] = statusOf(slot.q[q.id]);
          return h('li', null, h('a', { href: questionHref(q) },
            h('span', { class: `status-dot ${tone}` }, tone === 'good' ? icon('check') : String(q.position + 1)),
            h('span', { class: 'question-name' }, h('strong', null, q.title), h('small', null, q.label || q.topics.map((t) => lecture.topics[t].name).join('، '))),
            h('span', { class: `question-state ${tone}` }, label)));
        })));
      })),
  };
}

// ---------------------------------------------------------------- صفحة السؤال
export async function questionPage({ course, lecture, type, id }) {
  const entry = course.byId.get(id);
  if (!entry || entry.type !== type || entry.lecture !== lecture.number) return undefined;
  const question = (await loadBank(lecture.number)).get(id);
  setLast(questionHref(question), question.title);
  const list = lecture[TYPES[type].key];
  const listHref = `#/l/${lecture.number}/${TYPES[type].path}`;
  const cleanups = [];
  const body = (type === 'output' ? outputBody : codeBody)(question, (fn) => cleanups.push(fn));
  return {
    title: question.title,
    cleanup: () => cleanups.forEach((fn) => fn()),
    el: h('article', { class: 'question-page' },
      crumbs(lectureCrumb(lecture), [TYPES[type].name, listHref], `${question.position + 1} من ${list.length}`),
      h('h1', null, question.title),
      h('div', { class: 'meta-row' }, levelBadge(question.level),
        (question.kind || question.category) && h('span', { class: 'chip' }, question.kind || question.category),
        question.topics.map((t) => h('a', { class: 'chip link-chip', href: `#/l/${lecture.number}/study/${lecture.topics[t].section}`, title: 'افتح الشرح' }, icon('book'), h('span', null, lecture.topics[t].name)))),
      body,
      pager(course, question, list, listHref)),
  };
}

function pager(course, question, list, listHref) {
  const review = reviewStep(question.id);
  const target = (id) => questionHref(course.byId.get(id));
  const previous = review ? review.previous && target(review.previous) : list[question.position - 1] && questionHref(list[question.position - 1]);
  const next = review ? review.next && target(review.next) : list[question.position + 1] && questionHref(list[question.position + 1]);
  return h('nav', { class: 'pager', 'aria-label': 'التنقل بين الأسئلة' },
    previous ? h('a', { class: 'btn ghost', href: previous }, icon('prev'), 'السابق') : h('span'),
    review ? h('a', { class: 'pager-mid', href: '#/mistakes' }, `الخطأ ${review.position + 1} من ${review.count}`) : null,
    next ? h('a', { class: 'btn ghost', href: next }, review ? 'الخطأ التالي' : 'التالي', icon('next'))
      : h('a', { class: 'btn ghost', href: review ? '#/mistakes' : listHref }, review ? 'كل الأخطاء' : 'كل الأسئلة', icon('list')));
}

// ---------------------------------------------------------------- استنتاج الخرج
export function outputArea(value, onInput, lines = 4) {
  const area = h('textarea', { class: 'answer-area', dir: 'ltr', id: 'answer', rows: String(lines), spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', autocorrect: 'off' });
  const fit = () => { area.style.height = 'auto'; area.style.height = `${area.scrollHeight + 2}px`; };
  area.value = value;
  area.addEventListener('input', () => { fit(); onInput(area.value); });
  requestAnimationFrame(() => { if (area.value && area.isConnected) fit(); });
  return area;
}

function outputBody(question) {
  const root = h('div');
  let variantIndex = 0;

  function show() {
    const variant = question.variants[variantIndex];
    const key = `${question.id}:${variantIndex}`;
    const view = codeView(variant.code, { title: 'ما الذي يطبعه هذا الكود؟' });
    const area = outputArea(lectureState(load(), question.lecture).drafts[key] || '', (text) => saveDraft(question.lecture, key, text || null), 5);
    const result = h('div');
    const actions = h('div', { class: 'row stretch' },
      h('button', { class: 'btn primary', type: 'button', onclick: () => check(false) }, icon('check'), 'صحّح إجابتي'),
      h('button', { class: 'btn ghost', type: 'button', onclick: () => check(true) }, 'لا أعرف، اشرح لي'));

    function check(skipped) {
      if (skipped) area.value = '';       // «لا أعرف» ليست إجابة، حتى لو بقي نص من محاولة سابقة
      const graded = gradeOutput(area.value, variant.expected);
      if (graded.blank && !skipped) { toast('اكتب توقعك أولاً، ولو كان تخميناً', 'bad'); area.focus(); return; }
      saveDraft(question.lecture, key, null);
      recordAttempt({ question, ok: graded.ok, src: 'practice' });
      area.readOnly = true;
      actions.remove();
      result.replaceChildren(outputResult(question, variant, area.value, view),
        h('div', { class: 'row stretch' },
          h('button', { class: 'btn ghost', type: 'button', onclick: show }, icon('reset'), 'أعد المحاولة'),
          question.variants.length > 1 && h('button', { class: 'btn primary', type: 'button', onclick: () => { variantIndex = (variantIndex + 1) % question.variants.length; show(); root.scrollIntoView({ block: 'start' }); } }, icon('shuffle'), 'جرّب بقيم أخرى')));
      result.scrollIntoView({ block: 'start' });
    }
    root.replaceChildren(
      preludeView(question) || '', view,
      question.raises ? callout('note', 'انتبه', RAISES_NOTE) : '',
      h('label', { class: 'field-label', for: 'answer' }, 'الخرج المتوقع، كل سطر طباعة في سطر'),
      area, actions, result);
  }
  show();
  return root;
}

export function outputResult(question, variant, answer, view) {
  const graded = gradeOutput(answer, variant.expected);
  const expected = variant.expected.split('\n');
  const right = graded.rows.filter((r) => r.ok).length;
  const line = (label, text, tone) => h('div', { class: `diff-line ${tone}` }, label && h('small', { dir: 'rtl' }, label), h('code', null, text));
  return h('section', { class: 'result' },
    h('div', { class: `verdict ${graded.ok ? 'good' : 'bad'}`, role: 'status' }, icon(graded.ok ? 'check' : 'x'),
      graded.ok ? 'إجابة صحيحة' : graded.blank ? 'هذا هو الخرج الصحيح' : `الأسطر الصحيحة: ${right} من ${graded.rows.length}`),
    h('ol', { class: 'diff', dir: 'ltr', 'aria-label': 'مقارنة إجابتك بالخرج الصحيح سطراً بسطر' }, graded.rows.map((row, i) => h('li', { class: row.ok ? 'good' : 'bad' },
      h('span', { class: 'diff-no' }, String(i + 1)),
      h('div', { class: 'diff-body' },
        row.ok ? line('', row.right, '') : [
          !graded.blank && line('إجابتك', row.mine ?? '—', 'mine'),
          line(graded.blank ? '' : 'الصحيح', row.right ?? '—', 'right')],
        row.hint && h('small', { class: 'diff-hint', dir: 'rtl' }, row.hint)),
      h('span', { class: 'diff-mark' }, icon(row.ok ? 'check' : 'x'), h('span', { class: 'sr' }, row.ok ? 'صحيح' : 'خطأ'))))),
    h('h3', null, 'التنفيذ خطوة بخطوة'),
    h('ol', { class: 'steps' }, variant.steps.map((step) => h('li', null,
      h('button', { class: 'line-ref', type: 'button', title: 'ميّز السطر في الكود', onclick: () => { view.mark(step.lines); view.scrollIntoView({ block: 'center' }); } },
        `${step.lines.length > 1 ? 'الأسطر' : 'السطر'} ${step.lines.join('، ')}`),
      h('p', null, rich(step.text)),
      step.prints.length > 0 && h('pre', { class: 'step-out', dir: 'ltr' }, step.prints.map((i) => expected[i]).join('\n'))))),
    callout('trap', 'الفخ في هذا السؤال', rich(question.trap)));
}

// ---------------------------------------------------------------- كتابة الكود وتصحيح الأخطاء
export function questionPrompt(question) {
  if (question.type === 'write') {
    return h('section', { class: 'prompt' }, question.prompt.map((text) => h('p', null, rich(text))),
      h('h2', null, 'المطلوب'), h('ul', { class: 'bullets' }, question.requirements.map((text) => h('li', null, rich(text)))));
  }
  return h('section', { class: 'prompt' }, h('p', null, h('strong', null, 'السلوك المطلوب: '), rich(question.goal)));
}

// تلميحات متدرجة: تظهر واحداً بعد الآخر، ولا تظهر في الامتحان.
function hintsView(question) {
  const steps = question.type === 'write'
    ? question.hints.map((text) => h('p', null, rich(text)))
    : [
      question.hint && h('p', null, rich(question.hint)),
      question.demo && h('div', null, h('p', null, 'هذا ما يحدث عند تشغيل الكود الخاطئ مع هذا المثال:'), codeView(question.demo.code, { copy: false, title: 'مثال' }), outputView(question.demo.before, { title: 'الناتج قبل الإصلاح', error: true })),
    ].filter(Boolean);
  if (!steps.length) return null;
  const list = h('ol', { class: 'hints-list', 'aria-live': 'polite' });
  let shown = 0;
  const button = h('button', { class: 'btn ghost small', type: 'button', onclick: () => {
    list.append(h('li', null, steps[shown]));
    shown += 1;
    paint();
  } });
  function paint() {
    button.hidden = shown === steps.length;
    button.replaceChildren(icon('bulb'), shown ? `التلميح التالي (${shown + 1} من ${steps.length})` : `أحتاج تلميحاً (${steps.length})`);
  }
  paint();
  return h('div', { class: 'hints' }, list, button);
}

export const starterOf = (question) => (question.type === 'bug' ? question.buggy : question.starter);

function codeBody(question, onCleanup) {
  const isBug = question.type === 'bug';
  const starter = starterOf(question);
  let picked = [];
  let submitted = null;
  let loggedFailure = false;
  let loggedSuccess = false;
  let saveTimer = null;

  const save = (text) => saveDraft(question.lecture, question.id, text === starter ? null : text);
  const editor = createEditor({
    value: lectureState(load(), question.lecture).drafts[question.id] ?? starter,
    label: isBug ? 'الكود بعد إصلاحك' : 'محرر الحل',
    onChange: (text) => { clearTimeout(saveTimer); saveTimer = setTimeout(save, 400, text); },
  });
  const flush = () => { clearTimeout(saveTimer); save(editor.value); };
  window.addEventListener('pagehide', flush);
  document.addEventListener('visibilitychange', flush);     // الهاتف قد يغلق التبويب دون pagehide
  onCleanup(() => { window.removeEventListener('pagehide', flush); document.removeEventListener('visibilitychange', flush); flush(); });
  editor.area.addEventListener('focus', warmUp, { once: true });

  const status = statusLine();
  onCleanup(status.stop);
  const report = h('div', { 'aria-live': 'polite' });
  const solution = h('div');
  const picker = isBug && codeView(question.buggy, { title: 'اختر سطر الخطأ (سطر واحد أو سطران)', copy: false, onPick: (lines) => { picked = lines; } });

  const run = h('button', { class: 'btn primary', type: 'button', onclick: grade }, icon('play'), isBug ? 'صحّح إجابتي' : 'شغّل الاختبارات');
  const reveal = h('button', { class: 'btn ghost', type: 'button', disabled: true, title: 'يتاح بعد أول محاولة', onclick: () => { showSolution(); solution.scrollIntoView({ block: 'start' }); } }, icon('bulb'), 'الحل النموذجي');
  const self = h('button', { class: 'btn ghost small', type: 'button', onclick: () => { if (attempted()) showSolution(true); } }, icon('person'), 'مراجعة ذاتية دون تشغيل');
  const reset = h('button', { class: 'btn ghost small', type: 'button', onclick: () => { editor.value = starter; report.replaceChildren(); } }, icon('reset'), 'الكود الأصلي');

  function attempted() {
    if (isBug && picked.length === 0) { toast('اختر سطر الخطأ في الكود أولاً', 'bad'); picker.scrollIntoView({ block: 'start' }); return false; }
    if (sameCode(editor.value, starter)) { toast(isBug ? 'لم تعدّل الكود بعد' : 'اكتب محاولتك أولاً', 'bad'); editor.area.focus(); return false; }
    return true;
  }

  async function grade() {
    if (!attempted()) return;
    run.disabled = true;
    report.replaceChildren(h('p', { class: 'muted' }, 'يجري تشغيل الاختبارات على كودك...'));
    const code = editor.value;
    flush();
    const outcome = await gradeCode(code, question, preludeCode(question));
    run.disabled = false;
    if (outcome.status === 'unavailable') { report.replaceChildren(describeFailure(outcome)); return; }
    reveal.disabled = false;
    const located = !isBug || gradeLocation(picked, question);
    let passed = false;
    if (outcome.status !== 'ok') report.replaceChildren(describeFailure(outcome));
    else {
      const { results, error } = outcome.data;
      passed = scoreTests(question.tests, results).ok;
      report.replaceChildren(
        isBug ? h('div', { class: `verdict ${located ? 'good' : 'bad'}` }, icon(located ? 'check' : 'x'),
          located ? 'موضع الخطأ صحيح' : passed ? 'الإصلاح يعمل، لكن السطر الذي اخترته ليس موضع الخطأ' : 'السطر الذي اخترته ليس موضع الخطأ') : '',
        testReport(question.tests, results, error));
    }
    report.scrollIntoView({ block: 'nearest' });
    const ok = passed && located;
    // قد يشغّل الطالب الاختبارات عشر مرات أثناء التجريب، فنسجل فشلاً واحداً ونجاحاً واحداً لكل زيارة
    const answer = `${picked}|${code}`;      // تغيير السطر المختار وحده محاولة جديدة أيضاً
    if (answer !== submitted && (ok ? !loggedSuccess : !loggedFailure && !loggedSuccess)) {
      recordAttempt({ question, ok, src: 'practice' });
      if (ok) loggedSuccess = true; else loggedFailure = true;
    }
    submitted = answer;
    if (ok) showSolution();
  }

  function showSolution(selfReview = false) {
    solution.replaceChildren(solutionView(question), selfReview ? selfReviewView(question, (met) => {
      recordAttempt({ question, ok: met === question.rubric.length, src: 'practice', self: true });
      toast('سُجّلت مراجعتك الذاتية. لا تدخل في نسبة الإجابات الصحيحة.');
    }) : '');
    if (selfReview) solution.scrollIntoView({ block: 'start' });
  }

  return h('div', null, questionPrompt(question), preludeView(question), picker, hintsView(question),
    h('h2', { class: 'field-label' }, isBug ? 'اكتب الكود بعد الإصلاح' : 'إجابتك'), editor.el,
    h('div', { class: 'row stretch' }, run, reveal), h('div', { class: 'row tools' }, reset, self, status.el), report, solution);
}

export function solutionView(question) {
  const isBug = question.type === 'bug';
  return h('section', { class: 'solution' }, h('h2', null, isBug ? 'موضع الخطأ والتصحيح' : 'الحل النموذجي'),
    isBug ? [
      codeView(question.buggy, { title: `الخطأ في السطر ${question.bugLines.join(' و ')}`, lines: question.bugLines, kind: 'bad', copy: false }),
      codeView(question.fixed, { title: 'بعد التصحيح', lines: question.fixedLines, kind: 'good' }),
      question.demo && h('div', { class: 'demo' }, h('h3', null, 'الأثر على مثال'), codeView(question.demo.code, { copy: false, title: 'مثال' }),
        h('div', { class: 'before-after' }, outputView(question.demo.before, { title: 'قبل', error: true }), outputView(question.demo.after, { title: 'بعد' })))]
      : codeView(question.solution, { title: 'أحد الحلول الصحيحة' }),
    h('h3', null, 'التفسير'), h('ul', { class: 'bullets' }, question.explain.map((text) => h('li', null, rich(text)))));
}

export function selfReviewView(question, onDone) {
  const boxes = question.rubric.map((text) => {
    const input = h('input', { type: 'checkbox' });
    return { input, el: h('label', { class: 'rubric' }, input, h('span', null, rich(text))) };
  });
  const button = h('button', { class: 'btn primary', type: 'button', onclick: () => {
    boxes.forEach(({ input }) => { input.disabled = true; });
    button.remove();
    onDone(boxes.filter(({ input }) => input.checked).length);
  } }, icon('check'), 'سجّل مراجعتي');
  return h('section', { class: 'self-review' }, h('h3', null, icon('person'), 'مراجعة ذاتية'),
    h('p', null, 'لم يُشغَّل كودك، فالحكم لك. قارن مع الحل وضع علامة على ما تحقق فعلاً في إجابتك.'), boxes.map((b) => b.el), button);
}
