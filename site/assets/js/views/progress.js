import { h, icon, confirmDialog, toast, plural, NOUN } from '../dom.js';
import { TYPES, questionHref, loadCourse, loadLecture } from '../data.js';
import { load, lectureStats, topicStats, bestExam, exportText, importText, resetAll, MIN_EVIDENCE, storageProblem } from '../store.js';
import { examHistory, formatDate } from './exam.js';
import { meter, lectureName } from './home.js';

const VERDICTS = { strong: ['good', 'قوي'], mid: ['part', 'متوسط'], weak: ['bad', 'يحتاج مراجعة'], unknown: ['', 'لا بيانات كافية'] };
const SOURCES = { practice: 'تدريب', test: 'اختبار أتمتة', exam: 'امتحان' };

export async function progress({ rerender }) {
  const course = await loadCourse();
  const lectures = await Promise.all(course.lectures.filter((l) => l.available).map((l) => loadLecture(l.number)));
  const state = load();
  const best = bestExam(state);
  const all = lectures.map((lecture) => ({ lecture, stats: lectureStats(state, lecture), topics: topicStats(state, lecture) }));
  const sum = (pick) => all.reduce((total, item) => total + pick(item.stats), 0);
  const graded = sum((s) => s.graded);
  const right = sum((s) => s.right);
  const read = sum((s) => s.read);
  const sections = sum((s) => s.sections);
  const self = sum((s) => s.selfOnly);

  return {
    title: 'تقدمي',
    el: h('div', null,
      h('h1', null, 'لوحة التقدم'),
      storageProblem.message && h('p', { class: 'storage-note' }, storageProblem.message),
      h('div', { class: 'resume' }, h('div', null, h('h2', null, state.last ? 'آخر موضع' : 'لم تبدأ بعد'), h('p', null, state.last ? `${state.last.label}، ${formatDate(state.last.at)}` : 'ابدأ بقسم الدراسة، وسيُحفظ موضعك تلقائياً.')),
        h('a', { class: 'btn primary', href: state.last?.hash || '#/l/1' }, icon('play'), state.last ? 'استكمل الدراسة' : 'ابدأ الآن')),
      h('dl', { class: 'stats' },
        stat('دراسة المحاضرة', `${Math.round((read / sections) * 100)}%`, `${read} من ${sections} في الأقسام`),
        stat('التمارين المحلولة', `${sum((s) => s.solved)}`, `من ${sum((s) => s.total)}${self ? `، و ${self} بمراجعة ذاتية` : ''}`),
        stat('الإجابات الصحيحة', graded ? `${Math.round((right / graded) * 100)}%` : 'لا يوجد', graded ? `${right} من ${plural(graded, NOUN.attempt)} مصححة آلياً` : 'تظهر بعد أول إجابة'),
        stat('أفضل امتحان', best ? `${best.final.percent}%` : 'لا يوجد', best ? `${formatDate(best.submittedAt)}${best.final.selfMarks ? '، جزء منه مراجعة ذاتية' : ''}` : 'تظهر بعد أول امتحان')),
      all.map(({ lecture, stats, topics }) => h('section', { class: 'panel' },
        h('h2', null, `نقاط القوة والضعف: ${lectureName(lecture.number)}`),
        h('p', { class: 'note' }, `من آخر 12 إجابة مصححة آلياً في كل موضوع. يحتاج الحكم إلى ${MIN_EVIDENCE} إجابات على الأقل.`),
        h('ul', { class: 'topic-bars' }, [...topics].sort((a, b) => rank(a) - rank(b)).map((t) => {
          const [tone, label] = VERDICTS[t.verdict];
          return h('li', null, h('a', { class: 'topic-name', href: `#/l/${lecture.number}/study/${t.section}` }, t.name),
            meter(Math.round((t.rate || 0) * 100), t.tries ? `${t.name} ${Math.round(t.rate * 100)}%` : `${t.name} دون إجابات`),
            h('span', { class: 'topic-value' }, t.tries ? `${t.right} من ${t.tries}` : '0'), h('span', { class: `question-state ${tone}` }, label));
        })),
        h('h3', null, 'حسب نوع السؤال'),
        h('ul', { class: 'topic-bars' }, Object.entries(TYPES).map(([type, info]) => {
          const t = stats.byType[type];
          return h('li', null, h('a', { class: 'topic-name', href: `#/l/${lecture.number}/${info.path}` }, info.name), meter(Math.round((t.done / t.total) * 100), `${info.name}: ${t.done} من ${t.total}`), h('span', { class: 'topic-value' }, `${t.done} من ${t.total}`));
        })))),
      h('section', null, h('h2', null, 'الامتحانات'), state.exams.length ? examHistory([...state.exams].reverse()) : h('p', { class: 'empty' }, 'لم تسلّم أي امتحان بعد. ', h('a', { href: '#/l/1/exam' }, 'أنشئ امتحاناً'))),
      h('section', null, h('h2', null, 'سجل المحاولات'), attemptLog(state, lectures)),
      backup(rerender)),
  };
}

const rank = (t) => ({ weak: 0, mid: 1, strong: 2, unknown: 3 }[t.verdict]);
const stat = (label, value, note) => h('div', { class: 'stat' }, h('dt', null, label), h('dd', null, value), h('p', null, note));

function attemptLog(state, lectures) {
  if (!state.log.length) return h('p', { class: 'empty' }, 'لا توجد محاولات بعد. كل إجابة تسلّمها ستظهر هنا.');
  const byNumber = Object.fromEntries(lectures.map((l) => [l.number, l]));
  const entries = [...state.log].reverse().filter((a) => byNumber[a.l]?.byId[a.id]);
  const body = h('tbody');
  let count = 0;
  const more = h('button', { class: 'btn ghost', type: 'button', onclick: show }, 'اعرض المزيد');
  function show() {
    entries.slice(count, count + 15).forEach((a) => {
      const lecture = byNumber[a.l];
      const question = lecture.byId[a.id];
      const partial = a.score && !a.ok && a.score[0] > 0;
      body.append(h('tr', null, h('td', null, formatDate(a.t)),
        h('td', null, h('a', { href: a.type === 'mcq' ? `#/l/${a.l}/mcq` : questionHref(lecture, question) }, question.title), h('small', null, ` ${TYPES[a.type].name}`)),
        h('td', null, SOURCES[a.src] || a.src),
        h('td', null, h('span', { class: `question-state ${a.self ? 'self' : a.ok ? 'good' : partial ? 'part' : 'bad'}` },
          a.self ? 'مراجعة ذاتية' : a.ok ? 'صحيحة' : partial ? 'جزئية' : 'خاطئة', a.score ? ` (${a.score[0]} من ${a.score[1]})` : ''))));
    });
    count += 15;
    more.hidden = count >= entries.length;
  }
  show();
  return h('div', null, h('div', { class: 'table-wrap', tabindex: '0', role: 'region', 'aria-label': 'سجل المحاولات' }, h('table', { class: 'log' },
    h('thead', null, h('tr', null, ['الوقت', 'السؤال', 'المصدر', 'النتيجة'].map((t) => h('th', { scope: 'col' }, t)))), body)), more);
}

function backup(rerender) {
  const file = h('input', { type: 'file', accept: 'application/json,.json', hidden: true });
  file.addEventListener('change', async () => {
    const [chosen] = file.files;
    file.value = '';
    if (!chosen) return;
    const text = await chosen.text();
    if (!(await confirmDialog({ title: 'استعادة النسخة؟', body: 'يحل محتوى الملف محل التقدم الحالي في هذا المتصفح.', confirm: 'استعد النسخة', danger: true }))) return;
    try { importText(text); toast('استُعيد التقدم', 'good'); rerender(); } catch (error) { toast(error instanceof SyntaxError ? 'الملف ليس بصيغة JSON صحيحة' : error.message, 'bad'); }
  });
  return h('section', { class: 'panel' }, h('h2', null, 'بياناتك'),
    h('p', null, 'التقدم محفوظ في هذا المتصفح فقط. حذف بيانات المتصفح يحذفه، فاحتفظ بنسخة إذا كنت ستغيّر الجهاز.'),
    h('div', { class: 'row' },
      h('button', { class: 'btn ghost', type: 'button', onclick: () => {
        const url = URL.createObjectURL(new Blob([exportText()], { type: 'application/json' }));
        const link = h('a', { href: url, download: 'se3-exam-lab-progress.json' });
        link.click();
        setTimeout(() => URL.revokeObjectURL(url), 2000);
      } }, icon('download'), 'نزّل نسخة احتياطية'),
      h('button', { class: 'btn ghost', type: 'button', onclick: () => file.click() }, icon('upload'), 'استعد نسخة'), file,
      h('button', { class: 'btn ghost danger-text', type: 'button', onclick: async () => {
        if (!(await confirmDialog({ title: 'حذف كل التقدم؟', body: 'يُحذف تقدم الدراسة والمحاولات والامتحانات والمسودات. لا يمكن التراجع.', confirm: 'احذف التقدم', danger: true }))) return;
        resetAll(); toast('حُذف التقدم'); rerender();
      } }, icon('reset'), 'احذف التقدم')));
}
