import { h, icon, rich, callout, levelBadge, toast, LEVELS } from '../dom.js';
import { codeView, preludeView } from '../codeview.js';
import { createEditor } from '../editor.js';
import { TYPES, questionHref } from '../data.js';
import { load, lectureState, recordAttempt, saveDraft, setLast } from '../store.js';
import { gradeOutput, scoreTests, gradeLocation, sameCode } from '../grade.js';
import { gradeCode, warmUp } from '../runner.js';
import { statusLine, describeFailure, testReport } from '../runtime-ui.js';
import { lectureName } from './home.js';

const INTRO = {
  output: 'اكتب ما يطبعه الكود سطراً بسطر كما ستفعل على الورق. التصحيح يقارن إجابتك بالخرج الحقيقي المأخوذ من Python.',
  write: 'اكتب الحل ثم شغّل الاختبارات. يُحكم على سلوك الكود وليس على شكله، فأي حل يحقق المطلوب مقبول.',
  bug: 'حدد سطر الخطأ أولاً، ثم أصلح الكود.',
};
export const RAISES_NOTE = 'هذا البرنامج يتوقف باستثناء غير معالج. اكتب كل ما طُبع قبله، ثم اسم نوع الاستثناء وحده في السطر الأخير.';

function statusOf(entry) {
  if (!entry) return ['', 'لم تُجرَّب'];
  if (entry.solved) return ['good', 'محلول'];
  if (entry.solvedSelf) return ['self', 'محلول بمراجعة ذاتية'];
  return entry.last === false ? ['bad', 'تحتاج إعادة'] : ['', 'جُرّبت'];
}

export async function questionList({ lecture, type }) {
  const info = TYPES[type];
  const slot = lectureState(load(), lecture.number);
  const questions = lecture[info.key];
  const next = questions.find((q) => !slot.q[q.id]?.solved);
  return {
    title: info.name,
    el: h('div', null,
      h('p', { class: 'crumbs' }, h('a', { href: `#/l/${lecture.number}` }, lectureName(lecture.number)), ` / ${info.name}`),
      h('h1', null, info.name), h('p', { class: 'lead' }, INTRO[type]),
      next && h('p', null, h('a', { class: 'btn primary', href: questionHref(lecture, next) }, icon('play'), `ابدأ بـ «${next.title}»`)),
      [1, 2, 3].map((level) => {
        const group = questions.filter((q) => q.level === level);
        return group.length > 0 && h('section', null, h('h2', null, `المستوى ${LEVELS[level]}`), h('ul', { class: 'question-list' }, group.map((q) => {
          const [tone, label] = statusOf(slot.q[q.id]);
          return h('li', null, h('a', { href: questionHref(lecture, q) },
            h('span', { class: `status-dot ${tone}` }, tone === 'good' ? icon('check') : String(q.position + 1)),
            h('span', { class: 'question-name' }, q.title, h('small', null, q.kind || q.category || q.topics.map((t) => lecture.topics[t].name).join('، '))),
            h('span', { class: `question-state ${tone}` }, label)));
        })));
      })),
  };
}

export async function questionPage({ lecture, type, id }) {
  const question = lecture.byId[id];
  if (!question || question.type !== type) return undefined;
  setLast(questionHref(lecture, question), question.title);
  const list = lecture[TYPES[type].key];
  const listHref = `#/l/${lecture.number}/${TYPES[type].path}`;
  const previous = list[question.position - 1];
  const next = list[question.position + 1];
  const cleanups = [];
  const body = (type === 'output' ? outputBody : codeBody)(lecture, question, (fn) => cleanups.push(fn));
  return {
    title: question.title,
    cleanup: () => cleanups.forEach((fn) => fn()),
    el: h('article', { class: 'question-page' },
      h('p', { class: 'crumbs' }, h('a', { href: `#/l/${lecture.number}` }, lectureName(lecture.number)), ' / ', h('a', { href: listHref }, TYPES[type].name), ` / ${question.position + 1} من ${list.length}`),
      h('h1', null, question.title),
      h('div', { class: 'meta-row' }, levelBadge(question.level),
        (question.kind || question.category) && h('span', { class: 'chip' }, question.kind || question.category),
        question.topics.map((t) => h('a', { class: 'chip link-chip', href: `#/l/${lecture.number}/study/${lecture.topics[t].section}`, title: 'افتح الشرح' }, icon('book'), lecture.topics[t].name))),
      body,
      h('nav', { class: 'pager', 'aria-label': 'التنقل بين الأسئلة' },
        previous ? h('a', { class: 'btn ghost', href: questionHref(lecture, previous) }, icon('prev'), 'السابق') : h('span'),
        next ? h('a', { class: 'btn ghost', href: questionHref(lecture, next) }, 'التالي', icon('next')) : h('a', { class: 'btn ghost', href: listHref }, 'كل الأسئلة', icon('list')))),
  };
}

// ---------------------------------------------------------------- استنتاج الخرج
export function outputArea(value, onInput, lines = 4) {
  const area = h('textarea', { class: 'answer-area', dir: 'ltr', id: 'answer', rows: String(lines), spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off' });
  area.value = value;
  area.addEventListener('input', () => onInput(area.value));
  return area;
}

function outputBody(lecture, question) {
  const root = h('div');
  let variantIndex = 0;

  function show() {
    const variant = question.variants[variantIndex];
    const key = `${question.id}:${variantIndex}`;
    const view = codeView(variant.code, { title: 'ما الذي يطبعه هذا الكود؟' });
    const area = outputArea(lectureState(load(), lecture.number).drafts[key] || '', (text) => saveDraft(lecture.number, key, text || null), 6);
    const result = h('div');
    const actions = h('div', { class: 'row' },
      h('button', { class: 'btn primary', type: 'button', onclick: () => check(false) }, icon('check'), 'صحّح إجابتي'),
      h('button', { class: 'btn ghost', type: 'button', onclick: () => check(true) }, 'لا أعرف، اشرح لي'));

    function check(skipped) {
      if (skipped) area.value = '';       // «لا أعرف» ليست إجابة، حتى لو بقي نص من محاولة سابقة
      const graded = gradeOutput(area.value, variant.expected);
      if (graded.blank && !skipped) { toast('اكتب توقعك أولاً، ولو كان تخميناً', 'bad'); area.focus(); return; }
      saveDraft(lecture.number, key, null);
      recordAttempt({ lecture: lecture.number, question, ok: graded.ok, src: 'practice' });
      area.readOnly = true;
      actions.remove();
      result.replaceChildren(outputResult(question, variant, area.value, view),
        h('div', { class: 'row' },
          h('button', { class: 'btn ghost', type: 'button', onclick: show }, icon('reset'), 'أعد المحاولة'),
          question.variants.length > 1 && h('button', { class: 'btn primary', type: 'button', onclick: () => { variantIndex = (variantIndex + 1) % question.variants.length; show(); root.scrollIntoView({ block: 'start' }); } }, icon('shuffle'), 'جرّب بأرقام أخرى')));
      result.scrollIntoView({ block: 'nearest' });
    }
    root.replaceChildren(
      preludeView(lecture, question) || '', view,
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
  return h('section', { class: 'result' },
    h('div', { class: `verdict ${graded.ok ? 'good' : 'bad'}`, role: 'status' }, icon(graded.ok ? 'check' : 'x'),
      graded.ok ? 'إجابة صحيحة' : graded.blank ? 'هذا هو الخرج الصحيح' : `الأسطر الصحيحة: ${right} من ${graded.rows.length}`),
    h('div', { class: 'table-wrap' }, h('table', { class: 'compare', dir: 'ltr' },
      h('thead', null, h('tr', null, h('th', { scope: 'col' }, '#'), h('th', { scope: 'col' }, 'الخرج الصحيح'), h('th', { scope: 'col' }, 'إجابتك'), h('th', { scope: 'col' }, h('span', { class: 'sr' }, 'النتيجة')))),
      h('tbody', null, graded.rows.map((row, i) => h('tr', { class: row.ok ? 'good' : 'bad' },
        h('td', null, String(i + 1)), h('td', null, h('code', null, row.right ?? '')), h('td', null, h('code', null, row.mine ?? '')),
        h('td', { dir: 'rtl' }, icon(row.ok ? 'check' : 'x'), h('span', { class: 'sr' }, row.ok ? 'صحيح' : 'خطأ'), row.hint && h('small', null, row.hint))))))),
    h('h3', null, 'التنفيذ خطوة بخطوة'),
    h('ol', { class: 'steps' }, variant.steps.map((step) => h('li', null,
      h('button', { class: 'line-ref', type: 'button', title: 'ميّز السطر في الكود', onclick: () => { view.mark(step.lines); view.scrollIntoView({ block: 'center' }); } },
        `${step.lines.length > 1 ? 'الأسطر' : 'السطر'} ${step.lines.join('، ')}`),
      h('p', null, rich(step.text)),
      step.prints.length > 0 && h('pre', { class: 'step-out', dir: 'ltr' }, step.prints.map((i) => expected[i]).join('\n'))))),
    callout('trap', 'الفخ في هذا السؤال', rich(question.trap)));
}

// ---------------------------------------------------------------- كتابة الكود وتصحيح الأخطاء
export function questionPrompt(question, { hint = true } = {}) {
  if (question.type === 'write') {
    return h('section', { class: 'prompt' }, question.prompt.map((text) => h('p', null, rich(text))),
      h('h2', null, 'المطلوب'), h('ul', { class: 'bullets' }, question.requirements.map((text) => h('li', null, rich(text)))));
  }
  return h('section', { class: 'prompt' }, h('p', null, h('strong', null, 'السلوك المطلوب: '), rich(question.goal)),
    hint && h('details', { class: 'hint' }, h('summary', null, icon('bulb'), 'أظهر العَرَض الذي يلاحظه من يشغّل الكود'), h('p', null, rich(question.hint))));
}

export const starterOf = (question) => (question.type === 'bug' ? question.buggy : question.starter);

function codeBody(lecture, question, onCleanup) {
  const isBug = question.type === 'bug';
  const starter = starterOf(question);
  let picked = [];
  let submitted = null;
  let loggedFailure = false;
  let loggedSuccess = false;
  let saveTimer = null;

  const save = (text) => saveDraft(lecture.number, question.id, text === starter ? null : text);
  const editor = createEditor({
    value: lectureState(load(), lecture.number).drafts[question.id] ?? starter,
    label: isBug ? 'الكود بعد إصلاحك' : 'محرر الحل',
    onChange: (text) => { clearTimeout(saveTimer); saveTimer = setTimeout(save, 400, text); },
  });
  const flush = () => { clearTimeout(saveTimer); save(editor.value); };
  window.addEventListener('pagehide', flush);
  onCleanup(() => { window.removeEventListener('pagehide', flush); flush(); });
  editor.area.addEventListener('focus', warmUp, { once: true });

  const status = statusLine();
  onCleanup(status.stop);
  const report = h('div', { 'aria-live': 'polite' });
  const solution = h('div');
  const picker = isBug && codeView(question.buggy, { title: 'اختر سطر الخطأ (سطر واحد أو سطران)', copy: false, onPick: (lines) => { picked = lines; } });

  const run = h('button', { class: 'btn primary', type: 'button', onclick: grade }, icon('play'), isBug ? 'صحّح إجابتي' : 'شغّل الاختبارات');
  const reveal = h('button', { class: 'btn ghost', type: 'button', disabled: true, title: 'يتاح بعد أول محاولة', onclick: () => showSolution() }, icon('bulb'), 'الحل النموذجي');
  const self = h('button', { class: 'btn ghost', type: 'button', onclick: () => { if (attempted()) showSolution(true); } }, icon('person'), 'مراجعة ذاتية دون تشغيل');
  const reset = h('button', { class: 'btn ghost', type: 'button', onclick: () => { editor.value = starter; report.replaceChildren(); } }, icon('reset'), 'الكود الأصلي');

  function attempted() {
    if (isBug && picked.length === 0) { toast('اختر سطر الخطأ في الكود أولاً', 'bad'); picker.scrollIntoView({ block: 'center' }); return false; }
    if (sameCode(editor.value, starter)) { toast(isBug ? 'لم تعدّل الكود بعد' : 'اكتب محاولتك أولاً', 'bad'); editor.area.focus(); return false; }
    return true;
  }

  async function grade() {
    if (!attempted()) return;
    run.disabled = true;
    report.replaceChildren(h('p', { class: 'muted' }, 'يجري تشغيل الاختبارات على كودك...'));
    const code = editor.value;
    flush();
    const outcome = await gradeCode(code, question, lecture.preludeOf(question));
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
    const ok = passed && located;
    // قد يشغّل الطالب الاختبارات عشر مرات أثناء التجريب، فنسجل فشلاً واحداً ونجاحاً واحداً لكل زيارة
    const answer = `${picked}|${code}`;      // تغيير السطر المختار وحده محاولة جديدة أيضاً
    if (answer !== submitted && (ok ? !loggedSuccess : !loggedFailure && !loggedSuccess)) {
      recordAttempt({ lecture: lecture.number, question, ok, src: 'practice' });
      if (ok) loggedSuccess = true; else loggedFailure = true;
    }
    submitted = answer;
    if (ok) showSolution();
  }

  function showSolution(selfReview = false) {
    solution.replaceChildren(solutionView(question), selfReview ? selfReviewView(question, (met) => {
      recordAttempt({ lecture: lecture.number, question, ok: met === question.rubric.length, src: 'practice', self: true });
      toast('سُجّلت مراجعتك الذاتية. لا تدخل في نسبة الإجابات الصحيحة.');
    }) : '');
    if (selfReview) solution.scrollIntoView({ block: 'start' });
  }

  return h('div', null, questionPrompt(question), preludeView(lecture, question), picker,
    h('h2', { class: 'field-label' }, isBug ? 'اكتب الكود بعد الإصلاح' : 'إجابتك'), editor.el,
    h('div', { class: 'row' }, run, reveal, reset, self), h('p', null, status.el), report, solution);
}

export function solutionView(question) {
  const isBug = question.type === 'bug';
  return h('section', { class: 'solution' }, h('h2', null, isBug ? 'موضع الخطأ والتصحيح' : 'الحل النموذجي'),
    isBug ? h('div', { class: 'pair' },
      h('div', null, codeView(question.buggy, { title: `الخطأ في السطر ${question.bugLines.join(' و ')}`, lines: question.bugLines, kind: 'bad', copy: false })),
      h('div', null, codeView(question.fixed, { title: 'بعد التصحيح', lines: question.fixedLines, kind: 'good' })))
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
