import { h, icon, rich, callout, confirmDialog, toast, openSheet, plural, NOUN } from '../dom.js';
import { codeView } from '../codeview.js';
import { loadBank, loadQuestions, questionHref } from '../data.js';
import { load, update, lectureState, recordAttempt, setLast, savePlace, entryOf } from '../store.js';
import { lectureName, crumbs, lectureCrumb, lecturePicker, linkRow, dock } from '../ui.js';
import { reviewStep } from '../review-queue.js';
import { DEFAULT_MARKS, generateExam } from '../exam-core.js';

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
      revealed && index === question.answer && h('span', { class: 'mcq-tag' }, icon('check'), h('span', null, 'الصحيحة')),
      revealed && index === chosen && index !== question.answer && h('span', { class: 'mcq-tag' }, icon('x'), h('span', null, 'إجابتك')));
  }));
}

export function mcqStem(question) {
  return [h('p', { class: 'mcq-stem' }, rich(question.text)), question.code && codeView(question.code, { copy: false })];
}

// الأسئلة التدريبية موسومة دائماً كي لا يظنها الطالب من بنك الدكتور
export const mcqSource = (question) => (question.official
  ? h('span', { class: 'chip auto' }, `البنك الرسمي، السؤال ${question.number}`)
  : h('span', { class: 'chip training' }, 'تدريبي، ليس من بنك الدكتور'));

export function mcqExplanation(question, chosen) {
  return h('div', { class: 'mcq-explain' },
    question.keyReason && h('p', null, h('strong', null, 'تعليل المفتاح الرسمي: '), rich(question.keyReason)),
    h('p', null, h('strong', null, question.keyReason ? 'شرح إضافي: ' : 'الشرح: '), rich(question.explain)),
    chosen !== null && chosen !== question.answer && h('p', null, h('strong', null, `لماذا ليست ${LETTERS[chosen]}؟ `), rich(question.whyNot[chosen])),
    question.note && callout('note', 'ملاحظة على السؤال', rich(question.note)),
    h('details', { class: 'more' }, h('summary', null, 'لماذا بقية الخيارات خاطئة؟'), h('ul', { class: 'bullets' }, question.options.map((option, i) => i !== question.answer
      && h('li', null, h('strong', null, `${LETTERS[i]}) `), rich(option), ': ', rich(question.whyNot[i]))))));
}

// ---------------------------------------------------------------- مجموعات الأسئلة
// المجموعة إما محاضرة واحدة أو البنك الرسمي كله. لكل منهما الصفحات نفسها.
function setOf(course, lecture) {
  if (!lecture) return { key: 'bank', base: '#/bank', title: 'بنك الأتمتة الرسمي', questions: course.official, trail: [['التدريب', '#/practice'], ['بنك الأتمتة', '#/bank']] };
  return { key: `l${lecture.number}`, base: `#/l/${lecture.number}/mcq`, title: `أتمتة ${lectureName(lecture.number)}`, questions: lecture.mcq, trail: [lectureCrumb(lecture), ['الأتمتة', `#/l/${lecture.number}/mcq`]] };
}
const wrongIn = (questions) => { const state = load(); return questions.filter((q) => entryOf(state, q)?.last === false); };

export async function mcqHome({ course, lecture, navigate }) {
  const set = setOf(course, lecture);
  const state = load();
  const total = set.questions.length;
  const solved = set.questions.filter((q) => entryOf(state, q)?.solved).length;
  const wrong = wrongIn(set.questions);
  const place = set.questions.find((q) => q.id === state.places[set.key]);
  const test = lecture && lectureState(state, lecture.number).mcqTest;
  const training = lecture && !lecture.mcq.some((q) => q.official);
  if (lecture) setLast(set.base, set.title);

  const rows = [
    linkRow({ href: `${set.base}/train`, name: 'play', title: place ? `تابع التدريب من السؤال ${set.questions.indexOf(place) + 1}` : 'تدريب', note: 'تصحيح فوري وتفسير بعد كل إجابة' }),
    lecture
      ? linkRow({ name: 'exam', title: test ? `أكمل الاختبار (${Object.keys(test.answers).length} من ${total})` : 'اختبار دون مؤقت', note: 'تجيب عن الأسئلة كلها، ثم تظهر النتيجة عند التسليم', onclick: () => {
        if (!test) update((s) => { lectureState(s, lecture.number).mcqTest = { answers: {}, startedAt: Date.now() }; });
        navigate(`${set.base}/test`);
      } })
      : linkRow({ name: 'exam', title: 'اختبار البنك كاملاً', note: '100 سؤال في 120 دقيقة، والإجابات والوقت محفوظان إذا أغلقت الصفحة', onclick: async () => {
        if (!(await confirmDialog({ title: 'تبدأ اختبار البنك الآن؟', body: 'الأسئلة المئة في 120 دقيقة. يُغلق الشرح والتدريب حتى التسليم، ولا يتوقف المؤقت إذا أغلقت الصفحة.', confirm: 'ابدأ' }))) return;
        const lectures = [...new Set(course.official.map((q) => q.lecture))];
        update((s) => { s.exam ||= generateExam(course, { kind: 'bank', lectures, minutes: 120, marks: DEFAULT_MARKS, counts: { output: 0, write: 0, bug: 0, mcq: course.official.length } }); });
        navigate('#/exam');
      } }),
    wrong.length
      ? linkRow({ href: `${set.base}/wrong`, name: 'reset', tone: 'bad', title: 'إعادة الأسئلة الخاطئة', note: 'آخر إجابة لك عنها كانت خاطئة', value: String(wrong.length) })
      : h('p', { class: 'note' }, 'لا توجد أسئلة خاطئة للإعادة حالياً.'),
  ];
  return {
    title: 'الأتمتة',
    el: h('div', null,
      crumbs(...set.trail.slice(0, 1), lecture ? 'الأتمتة' : 'بنك الأتمتة'),
      h('h1', null, set.title),
      h('p', { class: 'lead' }, training
        ? `${plural(total, NOUN.question)} للتدريب من إعداد المنصة، لأن بنك الدكتور لا يغطي هذه المحاضرة. أجبت صحيحاً عن ${solved}.`
        : `${plural(total, NOUN.question)} من بنك الدكتور، بنصوصها وترتيب خياراتها الأصلي. أجبت صحيحاً عن ${solved}.`),
      lecture && lecturePicker(course, { selected: () => [lecture.number], onPick: (n) => navigate(`#/l/${n}/mcq`) }),
      h('div', { class: 'link-rows' }, rows),
      h('h2', null, 'كل الأسئلة'),
      questionMap(set.questions, { href: (q) => `${set.base}/train/${q.id}` }),
      lecture && !training && h('p', null, h('a', { href: '#/bank' }, 'افتح البنك الرسمي كاملاً، 100 سؤال'))),
  };
}

// خريطة أرقام ملونة حسب آخر إجابة. في البنك الكامل تُقسَّم حسب المحاضرة.
function questionMap(questions, { href, onPick, current }) {
  const state = load();
  const groups = new Map();
  questions.forEach((q) => groups.set(q.lecture, [...(groups.get(q.lecture) || []), q]));
  const cell = (q) => {
    const entry = entryOf(state, q);
    const tone = entry?.last === false ? 'bad' : entry?.solved ? 'good' : '';
    const text = String(q.number || q.position + 1);
    const props = { class: `map-cell ${tone}`, 'aria-label': `السؤال ${text}${tone === 'good' ? '، صحيح' : tone === 'bad' ? '، خاطئ' : '، لم يُجب'}`, 'aria-current': q.id === current ? 'true' : null };
    return h('li', null, href ? h('a', { ...props, href: href(q) }, text) : h('button', { ...props, type: 'button', onclick: () => onPick(q) }, text));
  };
  return h('div', { class: 'question-map' },
    [...groups].map(([number, group]) => [groups.size > 1 && h('h3', null, `المحاضرة ${number}`), h('ol', null, group.map(cell))]),
    h('p', { class: 'legend' }, h('span', { class: 'good' }, 'صحيح'), h('span', { class: 'bad' }, 'خاطئ'), h('span', null, 'لم يُجب')));
}

// ---------------------------------------------------------------- التدريب
export async function mcqTrain({ course, lecture, id, wrongOnly = false, navigate }) {
  const set = setOf(course, lecture);
  const review = id && reviewStep(id);
  // القائمة تُثبَّت عند الدخول: السؤال الذي تصححه الآن لا يختفي من تحت يدك
  const questions = wrongOnly ? wrongIn(set.questions) : set.questions;
  if (id && !questions.some((q) => q.id === id)) return undefined;
  if (!questions.length) { navigate(set.base, true); return null; }

  const saved = load().places[set.key];
  let position = Math.max(0, questions.findIndex((q) => q.id === (id || (wrongOnly ? null : saved))));
  const answers = {};          // إجابات هذه الزيارة، كي تبقى ظاهرة عند الرجوع
  const host = h('section', { class: 'mcq-card' });
  let alive = true;
  let first = true;

  const leave = () => navigate(review ? '#/mistakes' : set.base);
  const bar = dock({
    onBack: () => (review ? navigate(questionHref(course.byId.get(review.previous))) : go(position - 1)),
    onForward: () => {
      if (review) { if (review.next) navigate(questionHref(course.byId.get(review.next))); else leave(); } else if (position + 1 < questions.length) go(position + 1); else finish();
    },
    onList: () => openSheet('الأسئلة', (close) => questionMap(questions, { current: questions[position]?.id, onPick: (q) => { close(); go(questions.indexOf(q)); } })),
  });

  async function go(target) {
    position = target;
    const entry = questions[position];
    if (!wrongOnly) { savePlace(set.key, entry.id); setLast(`${set.base}/train`, `تدريب، ${entry.title}`); }
    let question;
    try {
      question = (await loadBank(entry.lecture)).get(entry.id);
    } catch {
      host.replaceChildren(callout('note', 'تعذر تحميل السؤال', 'تحقق من الاتصال. إجاباتك السابقة محفوظة.'), h('button', { class: 'btn primary', type: 'button', onclick: () => go(target) }, icon('reset'), 'أعد المحاولة'));
      return;
    }
    if (!alive || questions[position] !== entry) return;     // انتقل الطالب أثناء التحميل
    show(question);
    const next = questions[position + 1];
    if (next) loadBank(next.lecture).catch(() => {});
  }

  function show(question) {
    const chosen = answers[question.id] ?? null;
    const revealed = chosen !== null;
    host.replaceChildren(h('div', { class: 'mcq-head' }, mcqSource(question)),
      ...mcqStem(question).filter(Boolean),
      revealed ? mcqOptions(question, { chosen, revealed: true }) : mcqOptions(question, { instant: true, onChoose: (index) => {
        answers[question.id] = index;
        recordAttempt({ question, ok: index === question.answer, src: 'practice' });
        show(question);
        host.querySelector('.verdict').scrollIntoView({ block: 'nearest' });
      } }),
      revealed ? h('div', { role: 'status' },
        h('div', { class: `verdict ${chosen === question.answer ? 'good' : 'bad'}` }, icon(chosen === question.answer ? 'check' : 'x'), chosen === question.answer ? 'إجابة صحيحة' : `الإجابة الصحيحة: ${LETTERS[question.answer]}`),
        mcqExplanation(question, chosen)) : '');
    if (!first && !revealed) window.scrollTo(0, 0);
    first = false;
    const last = review ? !review.next : position + 1 === questions.length;
    bar.paint({ position: review ? review.position : position, count: review ? review.count : questions.length, forwardLabel: last ? 'إنهاء' : 'التالي', strong: revealed, first: review ? !review.previous : position === 0 });
  }

  function finish() {
    const tried = Object.keys(answers).length;
    const right = questions.filter((q) => answers[q.id] !== undefined && entryOf(load(), q)?.last).length;
    const wrong = wrongIn(set.questions).length;
    if (!wrongOnly) savePlace(set.key, questions[0].id);
    bar.el.hidden = true;
    host.replaceChildren(h('div', { class: 'finish' }, h('h2', null, tried ? `أجبت صحيحاً عن ${right} من ${tried} في هذه الجولة` : 'وصلت إلى نهاية الأسئلة'),
      h('p', { class: 'muted' }, wrong ? `بقي ${plural(wrong, NOUN.question)} للإعادة في هذه المجموعة.` : 'لا توجد أسئلة خاطئة بانتظارك في هذه المجموعة.'),
      h('div', { class: 'row stretch' }, wrong > 0 && h('a', { class: 'btn primary', href: `${set.base}/wrong` }, icon('reset'), 'أعد ما أخطأت فيه'), h('a', { class: 'btn ghost', href: set.base }, 'صفحة الأتمتة'))));
    window.scrollTo(0, 0);
  }

  await go(position);
  const title = wrongOnly ? 'إعادة الأسئلة الخاطئة' : review ? 'مراجعة الأخطاء' : 'تدريب الأتمتة';
  return {
    title, focus: true, cleanup: () => { alive = false; },
    el: h('div', { class: 'mcq-run' }, crumbs(...(review ? [['الأخطاء', '#/mistakes']] : set.trail), wrongOnly ? 'إعادة' : 'تدريب'), h('h1', { class: 'sr' }, title), host, bar.el),
  };
}

// ---------------------------------------------------------------- اختبار محاضرة واحدة دون مؤقت
export async function mcqTest({ lecture, navigate }) {
  const base = `#/l/${lecture.number}/mcq`;
  const test = lectureState(load(), lecture.number).mcqTest;
  if (!test) { navigate(base, true); return null; }
  setLast(`${base}/test`, `اختبار أتمتة ${lectureName(lecture.number)}`);
  const bank = await loadQuestions(lecture.mcq.map((q) => q.id));
  const questions = [...bank.values()];
  const answers = { ...test.answers };
  const host = h('div');
  const count = h('span', { class: 'chip', role: 'status' });
  const paintCount = () => { count.textContent = `أجبت عن ${Object.keys(answers).length} من ${questions.length}`; };
  const head = (question, extra) => h('div', { class: 'mcq-head' }, h('span', null, `السؤال ${question.position + 1} من ${questions.length}`), extra);

  function paper() {
    paintCount();
    host.replaceChildren(h('div', { class: 'test-count' }, count),
      ...questions.map((question) => h('section', { class: 'mcq-card' }, head(question, mcqSource(question)), mcqStem(question),
        mcqOptions(question, { chosen: answers[question.id] ?? null, onChoose: (index) => {
          answers[question.id] = index;
          update((s) => { const slot = lectureState(s, lecture.number); if (slot.mcqTest) slot.mcqTest.answers[question.id] = index; });
          paintCount();
        } }))),
      h('div', { class: 'row stretch' }, h('button', { class: 'btn primary', type: 'button', onclick: submit }, icon('check'), 'سلّم الاختبار')));
  }

  async function submit() {
    const missing = questions.filter((q) => answers[q.id] === undefined).length;
    if (missing && !(await confirmDialog({ title: 'توجد أسئلة دون إجابة', body: `بقي ${missing} من ${questions.length} دون إجابة، وستُحسب خاطئة.`, confirm: 'سلّم الآن' }))) return;
    if (!lectureState(load(), lecture.number).mcqTest) { toast('سُلّم هذا الاختبار من تبويب آخر', 'bad'); navigate(base); return; }
    update((s) => { delete lectureState(s, lecture.number).mcqTest; });
    questions.forEach((question) => recordAttempt({ question, ok: answers[question.id] === question.answer, src: 'test' }));
    const right = questions.filter((q) => answers[q.id] === q.answer).length;
    host.replaceChildren(
      h('section', { class: 'panel finish' }, h('h2', null, `النتيجة: ${right} من ${questions.length}`),
        h('div', { class: 'row stretch' }, right < questions.length && h('a', { class: 'btn primary', href: `${base}/wrong` }, icon('reset'), 'أعد ما أخطأت فيه'), h('a', { class: 'btn ghost', href: base }, 'صفحة الأتمتة'))),
      ...questions.map((question) => {
        const chosen = answers[question.id] ?? null;
        const ok = chosen === question.answer;
        return h('section', { class: 'mcq-card' }, head(question, h('span', { class: `question-state ${ok ? 'good' : 'bad'}` }, ok ? 'صحيحة' : chosen === null ? 'دون إجابة' : 'خاطئة')),
          mcqStem(question), mcqOptions(question, { chosen, revealed: true }), mcqExplanation(question, chosen));
      }));
    window.scrollTo(0, 0);
  }
  paper();
  return { title: 'اختبار الأتمتة', el: h('div', null, crumbs(lectureCrumb(lecture), ['الأتمتة', base], 'اختبار'), h('h1', null, 'اختبار الأتمتة'), host) };
}
