import { h, icon, callout, plural, NOUN } from '../dom.js';
import { codeView } from '../codeview.js';
import { TYPES, loadQuestions } from '../data.js';
import { totals, topicBreakdown, typeBreakdown, gradePending, selfGrade, findExam, examTitle, examLectures } from '../exam-core.js';
import { statusLine, testReport, describeFailure } from '../runtime-ui.js';
import { outputResult, solutionView, selfReviewView } from './practice.js';
import { mcqStem, mcqOptions, mcqExplanation, mcqSource } from './mcq.js';
import { crumbs, formatDate, meter } from '../ui.js';

const STATUS = { auto: ['auto', 'تصحيح آلي'], self: ['self', 'مراجعة ذاتية'], pending: ['', 'بانتظار التصحيح'] };
const WEAK = 0.6;
const num = (value) => (Number.isInteger(value) ? String(value) : value.toFixed(1));
const FILTERS = { all: ['الكل', () => true], wrong: ['ما خسرت فيه علامات', (item) => item.status !== 'pending' && item.score < item.max] };

export async function examResult({ course, id }) {
  const exam = findExam(id);
  if (!exam) return undefined;
  const questions = await loadQuestions(exam.items.map((item) => item.id));
  const status = statusLine();
  const head = h('div');
  const topics = h('div', { class: 'result-columns' });
  const list = h('div', { class: 'review-list' });
  let grading = false;
  let unavailable = false;
  let alive = true;
  let filter = 'all';

  const chips = Object.entries(FILTERS).map(([key, [label]]) => h('button', { class: 'filter', type: 'button', dataset: { key }, onclick: () => { filter = key; paint(); } }, label, ' ', h('span')));

  function paint() {
    const current = findExam(id);
    if (!current || !alive) return;
    const sum = totals(current);
    const waiting = current.items.filter((i) => i.status === 'pending').length;
    const spent = Math.max(1, Math.round((current.submittedAt - current.startedAt) / 60000));
    const part = (name, label, value) => h('div', null, h('dt', null, icon(name), label), h('dd', null, value));
    head.replaceChildren(
      h('section', { class: 'score' },
        h('div', { class: 'score-main', role: 'status' },
          h('strong', { class: current.final ? '' : 'wait' }, current.final ? `${current.final.percent}%` : 'غير نهائية'),
          h('span', null, current.final ? `${num(sum.auto.score + sum.self.score)} من ${sum.max}` : `بانتظار التصحيح: ${plural(waiting, NOUN.question)}`)),
        h('dl', { class: 'score-parts' },
          part('check', 'تصحيح آلي', `${num(sum.auto.score)} من ${sum.auto.max}`),
          sum.self.max > 0 && part('person', 'مراجعة ذاتية، تقديرك أنت', `${num(sum.self.score)} من ${sum.self.max}`),
          sum.pending.max > 0 && part('clock', 'لم يُصحَّح بعد', plural(sum.pending.max, NOUN.mark)),
          part('exam', 'الوقت المستخدم', `${spent} من ${plural(current.minutes, NOUN.minute)}`))),
      waiting ? h('div', { class: 'grading' },
        grading && h('p', null, 'يجري تشغيل الاختبارات على كودك. يمكنك مراجعة بقية الأسئلة الآن.'),
        unavailable && callout('note', 'تعذر تشغيل Python', 'لم يُحمَّل المفسّر، فلم نضع أي علامة لأسئلة الكود. أعد المحاولة، أو افتح كل سؤال منها وقيّم إجابتك بنفسك.'),
        h('div', { class: 'row' }, unavailable && h('button', { class: 'btn primary', type: 'button', onclick: grade }, icon('reset'), 'أعد محاولة التصحيح'), status.el)) : '');
    paintTopics(current);
    chips.forEach((chip) => {
      const { key } = chip.dataset;
      chip.setAttribute('aria-pressed', String(key === filter));
      chip.lastChild.textContent = String(current.items.filter(FILTERS[key][1]).length);
    });
    rows.forEach((row) => { const item = current.items[row.index]; row.hidden = !FILTERS[filter][1](item); row.refresh(item); });
  }

  function paintTopics(current) {
    const bars = (rows, name, link) => h('ul', { class: 'topic-bars' }, rows.map((row) => {
      const percent = Math.round((row.score / row.max) * 100);
      return h('li', null, link ? h('a', { class: 'topic-name', href: link(row) }, name(row)) : h('span', { class: 'topic-name' }, name(row)), h('span', { class: 'topic-value' }, `${num(row.score)} من ${row.max}`), meter(percent, `${name(row)} ${percent}%`));
    }));
    const byTopic = topicBreakdown(course, current);
    const byType = typeBreakdown(current);
    const weak = byTopic.filter((t) => t.rate < WEAK);
    // قد يغطي الامتحان الشامل عشرات المواضيع، فنعرض الأضعف أولاً ونطوي البقية
    const open = byTopic.slice(0, 6);
    const rest = byTopic.slice(6);
    const several = examLectures(current).length > 1;
    const topicName = (t) => (several ? `${t.name} (م${t.lecture})` : t.name);
    const link = (t) => `#/l/${t.lecture}/study/${t.section}`;
    const wasOpen = topics.querySelector('.more')?.open;
    topics.replaceChildren(
      byType.length > 0 && h('section', { class: 'panel' }, h('h2', null, 'حسب نوع السؤال'), bars(byType, (row) => TYPES[row.type].name)) || '',
      byTopic.length > 0 && h('section', { class: 'panel' }, h('h2', null, 'حسب الموضوع'), bars(open, topicName, link),
        rest.length > 0 && h('details', { class: 'more', open: wasOpen }, h('summary', null, `بقية المواضيع (${rest.length})`), bars(rest, topicName, link)),
        h('p', { class: 'note' }, `${weak.length ? 'اضغط اسم الموضوع لفتح شرحه. ' : `لا موضوع تحت ${WEAK * 100}% في هذا الامتحان. `}السؤال الذي يغطي موضوعين يُحسب في كليهما.`)) || '');
  }

  function itemRow(item, index) {
    const question = questions.get(item.id);
    const dot = h('span', null, String(index + 1));
    const badge = h('span');
    const mark = h('span', { class: 'marks' });
    const body = h('div', { class: 'review-body' });
    const row = h('details', { class: 'review' },
      h('summary', null, dot, h('span', { class: 'question-name' }, h('strong', null, question.title), h('small', null, `${TYPES[item.type].name}، المحاضرة ${question.lecture}`)), h('span', { class: 'review-meta' }, mark, badge)), body);
    let shown = null;
    const fill = (current) => {
      const key = `${current.status}:${unavailable}`;
      if (!row.open || shown === key) return;
      shown = key;
      body.replaceChildren(...review(question, current, index).filter(Boolean));
    };
    row.index = index;
    row.refresh = (current) => {
      const [tone, label] = STATUS[current.status];
      const pending = current.status === 'pending';
      badge.className = `chip ${tone}`;
      badge.textContent = label;
      mark.textContent = `${pending ? '؟' : num(current.score)} من ${current.max}`;
      dot.className = `status-dot ${pending ? '' : current.score === current.max ? 'good' : current.score > 0 ? 'part' : 'bad'}`;
      fill(current);
    };
    row.addEventListener('toggle', () => fill(findExam(id).items[index]));
    return row;
  }

  function review(question, item, index) {
    const { answer } = item;
    if (item.type === 'output') {
      const variant = question.variants[item.variant] || question.variants[0];
      const view = codeView(variant.code, { copy: false });
      return [view, outputResult(question, variant, answer.text || '', view)];
    }
    if (item.type === 'mcq') {
      const chosen = answer.choice ?? null;
      return [h('div', { class: 'mcq-head' }, mcqSource(question)), ...mcqStem(question), mcqOptions(question, { chosen, revealed: true, name: `r-${index}` }), mcqExplanation(question, chosen)];
    }
    const d = item.detail || {};
    const picked = answer.lines?.length ? answer.lines.join('، ') : null;
    return [
      d.blank && h('p', null, 'تركت هذا السؤال دون إجابة.'),
      item.type === 'bug' && !d.blank && h('p', null, h('strong', null, 'السطر الذي اخترته: '), picked || 'لم تختر سطراً', item.status === 'auto' && picked ? (d.located ? ' (صحيح)' : ' (ليس موضع الخطأ)') : ''),
      answer.code !== undefined && !d.noFix && !d.blank && codeView(answer.code, { title: 'إجابتك' }),
      d.noFix && h('p', null, 'لم تكتب إصلاحاً للكود.'),
      d.results && d.results.length === question.tests.length && testReport(question.tests, d.results, d.error),
      d.stopped && describeFailure({ status: d.stopped }),
      answer.why && h('div', { class: 'why-answer' }, h('p', null, h('strong', null, 'تفسيرك: '), answer.why), h('p', { class: 'note' }, 'قارنه بالتفسير أدناه. لا يدخل في العلامة.')),
      item.status === 'self' && h('p', null, `في تقييمك تحقق ${d.met} من ${d.count} بنود.`),
      solutionView(question),
      item.status === 'pending' && unavailable && selfReviewView(question, (met) => { selfGrade(questions, id, index, met, question.rubric.length); paint(); }),
    ];
  }

  async function grade() {
    grading = true;
    unavailable = false;
    paint();
    const done = await gradePending(questions, id, paint);
    grading = false;
    unavailable = !done;
    paint();
  }

  // سؤال حُذف من المقرر بعد تسليم الامتحان لا يوقف عرض بقية النتيجة
  const rows = exam.items.map((item, index) => (questions.has(item.id) ? itemRow(item, index) : null)).filter(Boolean);
  list.append(...rows);
  paint();
  if (exam.items.some((i) => i.status === 'pending')) grade();

  const [only] = examLectures(exam);
  const again = examLectures(exam).length === 1 ? `#/l/${only}/exam` : '#/exams';
  return {
    title: 'نتيجة الامتحان',
    cleanup: () => { alive = false; status.stop(); },
    el: h('div', { class: 'result-page' },
      crumbs(['الامتحانات', '#/exams'], 'النتيجة'),
      h('h1', null, 'نتيجة الامتحان'),
      h('p', { class: 'muted' }, `${examTitle(exam, course.open.length)}. ${formatDate(exam.submittedAt)}${exam.auto ? '، سُلّم تلقائياً عند انتهاء الوقت' : ''}`),
      head, topics,
      h('h2', null, 'مراجعة الأسئلة'), h('div', { class: 'filters', role: 'group', 'aria-label': 'تصفية الأسئلة' }, chips), list,
      h('div', { class: 'row stretch' }, h('a', { class: 'btn primary', href: again }, icon('shuffle'), 'امتحان جديد'), h('a', { class: 'btn ghost', href: '#/mistakes' }, icon('reset'), 'راجع أخطاءك'))),
  };
}
