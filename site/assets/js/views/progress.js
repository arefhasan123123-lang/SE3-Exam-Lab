import { h, icon, confirmDialog, toast, plural, NOUN } from '../dom.js';
import { TYPES, TYPE_ORDER, questionHref } from '../data.js';
import { load, courseStats, topicStats, bestExam, mistakes, percentOf, exportText, importText, resetAll, MIN_EVIDENCE, storageProblem } from '../store.js';
import { examTitle } from '../exam-core.js';
import { examHistory } from './exam.js';
import { suggestionList } from './home.js';
import { meter, lectureName, lecturePicker, linkRow, formatDate } from '../ui.js';

const VERDICTS = { strong: ['good', 'قوي'], mid: ['part', 'متوسط'], weak: ['bad', 'يحتاج مراجعة'], unknown: ['', 'لا بيانات كافية'] };
const SOURCES = { practice: 'تدريب', test: 'اختبار أتمتة', exam: 'امتحان' };

export async function progress({ course, current, rerender }) {
  const state = load();
  const stats = courseStats(state, course);
  const best = bestExam(state);
  const wrong = mistakes(state, course);
  const tips = suggestionList(state, course);
  const done = stats.solved + stats.selfOnly;

  return {
    title: 'تقدمي',
    el: h('div', { class: 'progress' },
      h('h1', null, 'تقدمي'),
      storageProblem.message && h('p', { class: 'storage-note' }, storageProblem.message),
      h('section', { class: 'overall' },
        h('div', { class: 'overall-main' }, h('strong', null, `${stats.percent}%`), h('span', null, 'من المقرر كله')),
        meter(stats.percent, `تقدم المقرر ${stats.percent}%`),
        h('a', { class: 'btn primary', href: state.last?.hash || '#/l/1' }, icon('play'), h('span', { class: 'clip' }, state.last ? `تابع: ${state.last.label}` : 'ابدأ المحاضرة الأولى'))),
      h('dl', { class: 'stats' },
        stat('أقسام الدراسة', String(stats.read), `من ${stats.sections}`),
        stat('التمارين المحلولة', String(done), `من ${stats.total}${stats.selfOnly ? `، منها ${stats.selfOnly} بمراجعة ذاتية` : ''}`),
        stat('الإجابات الصحيحة', stats.graded ? `${Math.round((stats.right / stats.graded) * 100)}%` : 'لا يوجد', stats.graded ? `${stats.right} من ${plural(stats.graded, NOUN.attempt)}` : 'تظهر بعد أول إجابة'),
        stat('أفضل امتحان', best ? `${best.final.percent}%` : 'لا يوجد', best ? `${examTitle(best, course.open.length)}${best.final.selfMarks ? '، جزء منه مراجعة ذاتية' : ''}` : 'يظهر بعد أول امتحان')),

      h('div', { class: 'progress-columns' },
        h('section', null, h('h2', null, 'ماذا تراجع الآن؟'),
          h('div', { class: 'link-rows' }, tips.length ? tips : h('p', { class: 'muted' }, 'أكمل قسماً أو حل تمريناً، وستظهر هنا اقتراحات مبنية على نتائجك.'),
            wrong.length === 0 && stats.graded > 0 && h('p', { class: 'note' }, 'لا أخطاء بانتظار المراجعة.'))),
        h('section', null, h('h2', null, 'حسب نوع السؤال'),
          h('ul', { class: 'topic-bars' }, TYPE_ORDER.map((type) => {
            const t = stats.byType[type];
            const solved = t.done + t.self;
            return h('li', null, h('span', { class: 'topic-name' }, icon(TYPES[type].icon), TYPES[type].name), h('span', { class: 'topic-value' }, `${solved} من ${t.total}`),
              meter(percentOf(solved, t.total), `${TYPES[type].name}: ${solved} من ${t.total}`),
              h('small', null, t.tries ? `دقة إجاباتك ${Math.round((t.right / t.tries) * 100)}%، ${t.right} من ${plural(t.tries, NOUN.attempt)}` : 'لم تجرّب هذا النوع بعد'));
          })))),

      h('section', null, h('h2', null, 'المحاضرات'),
        h('div', { class: 'link-rows two' }, stats.lectures.map(({ lecture, stats: s }) => linkRow({
          href: `#/l/${lecture.number}`, name: 'book', title: `${lecture.number}. ${lecture.title}`,
          note: `${s.read}/${s.sections} أقسام، ${s.solved + s.selfOnly}/${s.total} تمرين`, value: `${s.percent}%`, percent: s.percent,
        })))),
      strengths(state, course, Number(current)),
      h('section', null, h('h2', null, 'سجل الامتحانات'), state.exams.length ? expandable([...state.exams].reverse(), 6, (list) => examHistory(list, course)) : h('p', { class: 'empty' }, 'لم تسلّم أي امتحان بعد. ', h('a', { href: '#/exams' }, 'أنشئ امتحاناً'))),
      h('section', null, h('h2', null, 'سجل المحاولات'), attemptLog(state, course)),
      backup(rerender)),
  };
}

const rank = (t) => ({ weak: 0, mid: 1, strong: 2, unknown: 3 }[t.verdict]);
const stat = (label, value, note) => h('div', { class: 'stat' }, h('dt', null, label), h('dd', null, value), h('p', null, note));

function strengths(state, course, start) {
  let number = start;
  const host = h('ul', { class: 'topic-bars' });
  function paint() {
    host.replaceChildren(...topicStats(state, course.lecture(number)).sort((a, b) => rank(a) - rank(b)).map((t) => {
      const [tone, label] = VERDICTS[t.verdict];
      const percent = Math.round((t.rate || 0) * 100);
      return h('li', null, h('a', { class: 'topic-name', href: `#/l/${number}/study/${t.section}` }, t.name), h('span', { class: `question-state ${tone}` }, label),
        meter(percent, t.tries ? `${t.name} ${percent}%` : `${t.name}، دون إجابات`), h('small', null, t.tries ? `${t.right} من آخر ${plural(t.tries, NOUN.attempt)}` : 'دون إجابات بعد'));
    }));
  }
  paint();
  return h('section', { class: 'panel' }, h('h2', null, 'نقاط القوة والضعف'),
    h('p', { class: 'note' }, `من آخر 12 إجابة مصححة آلياً في كل موضوع. يحتاج الحكم إلى ${MIN_EVIDENCE} إجابات على الأقل.`),
    lecturePicker(course, { selected: () => [number], onPick: (n) => { number = n; paint(); } }), host);
}

// قائمة طويلة تظهر على دفعات
function expandable(items, step, render) {
  const host = h('div');
  let count = 0;
  const more = h('button', { class: 'btn ghost block', type: 'button', onclick: show }, 'اعرض المزيد');
  function show() {
    host.append(render(items.slice(count, count + step)));
    count += step;
    more.hidden = count >= items.length;
  }
  show();
  return h('div', { class: 'expandable' }, host, more);
}

function attemptLog(state, course) {
  const entries = [...state.log].reverse().filter((a) => course.byId.has(a.id));
  if (!entries.length) return h('p', { class: 'empty' }, 'لا توجد محاولات بعد. كل إجابة تسلّمها ستظهر هنا.');
  return expandable(entries, 10, (list) => h('ul', { class: 'question-list compact' }, list.map((a) => {
    const question = course.byId.get(a.id);
    const partial = a.score && !a.ok && a.score[0] > 0;
    const [tone, label, name] = a.self ? ['self', 'مراجعة ذاتية', 'person'] : a.ok ? ['good', 'صحيحة', 'check'] : partial ? ['part', 'جزئية', 'target'] : ['bad', 'خاطئة', 'x'];
    return h('li', null, h('a', { href: questionHref(question) }, h('span', { class: `status-dot ${tone}` }, icon(name)),
      h('span', { class: 'question-name' }, h('strong', null, question.title), h('small', null, `المحاضرة ${question.lecture}، ${SOURCES[a.src] || a.src}، ${formatDate(a.t)}`)),
      h('span', { class: `question-state ${tone}` }, label, a.score ? ` (${a.score[0]}/${a.score[1]})` : '')));
  })));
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
    h('div', { class: 'row stretch' },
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
