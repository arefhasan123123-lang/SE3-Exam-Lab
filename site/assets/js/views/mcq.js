import { h, icon, rich, callout, confirmDialog, toast } from '../dom.js';
import { codeView } from '../codeview.js';
import { load, update, lectureState, recordAttempt, setLast, wrongMcq } from '../store.js';
import { lectureName } from './home.js';

export const LETTERS = ['أ', 'ب', 'ج', 'د'];

// خيارات سؤال أتمتة. chosen: الاختيار الحالي. revealed: إظهار الصحيح والخطأ.
// instant: أزرار بدل radio، لأن أسهم لوحة المفاتيح تغيّر radio فوراً وستُحتسب كإجابة.
export function mcqOptions(question, { chosen = null, revealed = false, instant = false, onChoose, name = question.id } = {}) {
  if (instant) {
    return h('div', { class: 'mcq-options' }, question.options.map((option, index) => h('button', { class: 'mcq-option', type: 'button', onclick: () => onChoose(index) },
      h('span', { class: 'letter' }, LETTERS[index]), h('span', { class: 'mcq-text' }, rich(option)))));
  }
  return h('div', { class: 'mcq-options', role: 'radiogroup', 'aria-label': 'الخيارات' }, question.options.map((option, index) => {
    const tone = revealed ? (index === question.answer ? ' good' : index === chosen ? ' bad' : '') : '';
    const input = h('input', { type: 'radio', name, value: String(index), checked: index === chosen, disabled: revealed, onchange: () => onChoose?.(index) });
    return h('label', { class: `mcq-option${tone}` }, input, h('span', { class: 'letter' }, LETTERS[index]), h('span', { class: 'mcq-text' }, rich(option)),
      revealed && index === question.answer && h('span', { class: 'mcq-tag' }, icon('check'), 'الصحيحة'),
      revealed && index === chosen && index !== question.answer && h('span', { class: 'mcq-tag' }, icon('x'), 'إجابتك'));
  }));
}

export function mcqStem(question) {
  return [h('p', { class: 'mcq-stem' }, rich(question.text)), question.code && codeView(question.code, { copy: false })];
}

export function mcqExplanation(question, chosen) {
  return h('div', { class: 'mcq-explain' },
    h('p', null, h('strong', null, 'تعليل المفتاح الرسمي: '), rich(question.keyReason)),
    h('p', null, h('strong', null, 'شرح إضافي: '), rich(question.explain)),
    chosen !== null && chosen !== question.answer && h('p', null, h('strong', null, `لماذا ليست ${LETTERS[chosen]}؟ `), rich(question.whyNot[chosen])),
    h('details', null, h('summary', null, 'لماذا بقية الخيارات خاطئة؟'), h('ul', { class: 'bullets' }, question.options.map((option, i) => i !== question.answer
      && h('li', null, h('strong', null, `${LETTERS[i]}) `), rich(option), ': ', rich(question.whyNot[i]))))),
    question.note && callout('note', 'ملاحظة على كود السؤال', rich(question.note)));
}

export async function mcqHome({ lecture, navigate }) {
  const state = load();
  const slot = lectureState(state, lecture.number);
  const base = `#/l/${lecture.number}/mcq`;
  const wrong = wrongMcq(state, lecture);
  const solved = lecture.mcq.filter((q) => slot.q[q.id]?.solved).length;
  const test = slot.mcqTest;
  setLast(base, 'أسئلة الأتمتة');
  return {
    title: 'الأتمتة',
    el: h('div', null,
      h('p', { class: 'crumbs' }, h('a', { href: `#/l/${lecture.number}` }, lectureName(lecture.number)), ' / الأتمتة'),
      h('h1', null, 'أسئلة الأتمتة'),
      h('p', { class: 'lead' }, `أسئلة الجلسة الأولى العشرة من بنك الدكتور، بنصوصها وترتيب خياراتها الأصلي. أجبت صحيحاً عن ${solved} من ${lecture.mcq.length}.`),
      h('div', { class: 'mode-grid' },
        mode('تدريب', 'تصحيح فوري وتفسير بعد كل إجابة.', h('a', { class: 'btn primary', href: `${base}/train` }, icon('play'), 'ابدأ التدريب')),
        mode('اختبار', 'تجيب عن الأسئلة كلها، ولا تظهر أي نتيجة حتى التسليم.', h('button', { class: 'btn primary', type: 'button', onclick: () => {
          if (!test) update((s) => { lectureState(s, lecture.number).mcqTest = { answers: {}, startedAt: Date.now() }; });
          navigate(`${base}/test`);
        } }, icon('exam'), test ? `أكمل الاختبار (${Object.keys(test.answers).length} من ${lecture.mcq.length})` : 'ابدأ الاختبار')),
        mode('إعادة الأخطاء', wrong.length ? `${wrong.length === 1 ? 'سؤال واحد' : `عدد الأسئلة: ${wrong.length}`} كانت آخر إجابة لك عنها خاطئة.` : 'لا توجد أسئلة خاطئة حالياً. الأسئلة التي تخطئ فيها ستظهر هنا.',
          wrong.length ? h('a', { class: 'btn primary', href: `${base}/wrong` }, icon('reset'), 'أعد الأخطاء') : h('span', { class: 'chip' }, 'لا شيء للإعادة')))),
  };
}

const mode = (title, text, action) => h('section', { class: 'mode' }, h('h2', null, title), h('p', null, text), action);

export async function mcqTrain({ lecture, wrongOnly = false }) {
  const base = `#/l/${lecture.number}/mcq`;
  let questions = wrongOnly ? wrongMcq(load(), lecture) : lecture.mcq;
  const host = h('div');
  let position = 0;
  let right = 0;
  if (!wrongOnly) setLast(`${base}/train`, 'تدريب الأتمتة');

  function show() {
    if (position >= questions.length) {
      host.replaceChildren(h('section', { class: 'finish' },
        h('h2', null, questions.length ? `أجبت صحيحاً عن ${right} من ${questions.length}` : 'لا توجد أسئلة خاطئة لإعادتها'),
        h('div', { class: 'row' }, wrongMcq(load(), lecture).length > 0 && h('button', { class: 'btn primary', type: 'button', onclick: restartWrong }, icon('reset'), 'أعد ما أخطأت فيه'), h('a', { class: 'btn ghost', href: base }, 'رجوع إلى الأتمتة'))));
      return;
    }
    const question = questions[position];
    const area = h('div');
    const after = h('div', { 'aria-live': 'polite' });
    area.append(mcqOptions(question, { instant: true, onChoose: (index) => {
      const ok = index === question.answer;
      right += ok ? 1 : 0;
      recordAttempt({ lecture: lecture.number, question, ok, src: 'practice' });
      area.replaceChildren(mcqOptions(question, { chosen: index, revealed: true }));
      const next = h('button', { class: 'btn primary', type: 'button', onclick: () => { position += 1; show(); window.scrollTo(0, 0); } }, position + 1 < questions.length ? 'السؤال التالي' : 'إنهاء', icon('next'));
      after.replaceChildren(h('div', { class: `verdict ${ok ? 'good' : 'bad'}` }, icon(ok ? 'check' : 'x'), ok ? 'إجابة صحيحة' : `الإجابة الصحيحة: ${LETTERS[question.answer]}`), mcqExplanation(question, index), h('div', { class: 'row' }, next));
      next.focus({ preventScroll: true });
    } }));
    host.replaceChildren(h('section', { class: 'mcq-card' },
      h('div', { class: 'mcq-head' }, h('span', null, `السؤال ${question.number} في البنك`), h('span', null, `${position + 1} من ${questions.length}`)),
      mcqStem(question), area, after));
  }
  function restartWrong() { questions = wrongMcq(load(), lecture); position = 0; right = 0; show(); }
  show();
  return { title: wrongOnly ? 'إعادة الأخطاء' : 'تدريب الأتمتة', el: h('div', null, crumbs(lecture, wrongOnly ? 'إعادة الأخطاء' : 'تدريب'), h('h1', null, wrongOnly ? 'إعادة الأسئلة الخاطئة' : 'تدريب الأتمتة'), host) };
}

const crumbs = (lecture, last) => h('p', { class: 'crumbs' }, h('a', { href: `#/l/${lecture.number}` }, lectureName(lecture.number)), ' / ', h('a', { href: `#/l/${lecture.number}/mcq` }, 'الأتمتة'), ` / ${last}`);

export async function mcqTest({ lecture, navigate }) {
  const base = `#/l/${lecture.number}/mcq`;
  const test = lectureState(load(), lecture.number).mcqTest;
  if (!test) { navigate(base); return null; }
  setLast(`${base}/test`, 'اختبار الأتمتة');
  const answers = { ...test.answers };
  const host = h('div');
  const count = h('span', { class: 'chip', role: 'status' });
  const paintCount = () => { count.textContent = `أجبت عن ${Object.keys(answers).length} من ${lecture.mcq.length}`; };

  function paper() {
    paintCount();
    host.replaceChildren(h('div', { class: 'row' }, count),
      ...lecture.mcq.map((question) => h('section', { class: 'mcq-card' }, h('div', { class: 'mcq-head' }, h('span', null, `السؤال ${question.number}`)), mcqStem(question),
        mcqOptions(question, { chosen: answers[question.id] ?? null, onChoose: (index) => {
          answers[question.id] = index;
          update((s) => { const slot = lectureState(s, lecture.number); if (slot.mcqTest) slot.mcqTest.answers[question.id] = index; });
          paintCount();
        } }))),
      h('div', { class: 'row' }, h('button', { class: 'btn primary', type: 'button', onclick: submit }, icon('check'), 'سلّم الاختبار')));
  }

  async function submit() {
    const missing = lecture.mcq.filter((q) => answers[q.id] === undefined).length;
    if (missing && !(await confirmDialog({ title: 'توجد أسئلة دون إجابة', body: `بقي ${missing} من ${lecture.mcq.length} دون إجابة، وستُحسب خاطئة.`, confirm: 'سلّم الآن' }))) return;
    if (!lectureState(load(), lecture.number).mcqTest) { toast('سُلّم هذا الاختبار من تبويب آخر', 'bad'); navigate(base); return; }
    update((s) => { delete lectureState(s, lecture.number).mcqTest; });
    lecture.mcq.forEach((question) => recordAttempt({ lecture: lecture.number, question, ok: answers[question.id] === question.answer, src: 'test' }));
    const right = lecture.mcq.filter((q) => answers[q.id] === q.answer).length;
    host.replaceChildren(
      h('section', { class: 'finish' }, h('h2', null, `النتيجة: ${right} من ${lecture.mcq.length}`),
        h('div', { class: 'row' }, right < lecture.mcq.length && h('a', { class: 'btn primary', href: `${base}/wrong` }, icon('reset'), 'أعد ما أخطأت فيه'), h('a', { class: 'btn ghost', href: base }, 'رجوع إلى الأتمتة'))),
      ...lecture.mcq.map((question) => {
        const chosen = answers[question.id] ?? null;
        const ok = chosen === question.answer;
        return h('section', { class: 'mcq-card' }, h('div', { class: 'mcq-head' }, h('span', null, `السؤال ${question.number}`), h('span', { class: `question-state ${ok ? 'good' : 'bad'}` }, ok ? 'صحيحة' : chosen === null ? 'دون إجابة' : 'خاطئة')),
          mcqStem(question), mcqOptions(question, { chosen, revealed: true }), mcqExplanation(question, chosen));
      }));
    window.scrollTo(0, 0);
  }
  paper();
  return { title: 'اختبار الأتمتة', el: h('div', null, crumbs(lecture, 'اختبار'), h('h1', null, 'اختبار الأتمتة'), host) };
}
