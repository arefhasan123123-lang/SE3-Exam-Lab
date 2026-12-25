import { h, icon, callout, plural, NOUN } from '../dom.js';
import { codeView } from '../codeview.js';
import { TYPES } from '../data.js';
import { totals, topicBreakdown, gradePending, selfGrade, findExam } from '../exam-core.js';
import { statusLine, testReport, describeFailure } from '../runtime-ui.js';
import { outputResult, solutionView, selfReviewView } from './practice.js';
import { mcqStem, mcqOptions, mcqExplanation } from './mcq.js';
import { formatDate } from './exam.js';
import { meter } from './home.js';

const STATUS = { auto: ['auto', 'تصحيح آلي'], self: ['self', 'مراجعة ذاتية'], pending: ['', 'بانتظار التصحيح'] };
const WEAK = 0.6;
const num = (value) => (Number.isInteger(value) ? String(value) : value.toFixed(1));

export async function examResult({ lecture, id }) {
  if (!findExam(id)) return undefined;
  const status = statusLine();
  const head = h('div');
  const topics = h('div');
  const list = h('div', { class: 'review-list' });
  let grading = false;
  let unavailable = false;
  let alive = true;

  function paint() {
    const exam = findExam(id);
    if (!exam || !alive) return;
    const sum = totals(exam);
    const waiting = exam.items.filter((i) => i.status === 'pending').length;
    const spent = Math.max(1, Math.round((exam.submittedAt - exam.startedAt) / 60000));
    const part = (name, label, value) => h('div', null, h('dt', null, icon(name), label), h('dd', null, value));
    head.replaceChildren(
      h('section', { class: 'score' },
        h('div', { class: 'score-main', role: 'status' },
          h('strong', { class: exam.final ? '' : 'wait' }, exam.final ? `${exam.final.percent}%` : 'غير نهائية'),
          h('span', null, exam.final ? `${num(sum.auto.score + sum.self.score)} من ${sum.max}` : `بانتظار التصحيح: ${plural(waiting, NOUN.question)}`)),
        h('dl', { class: 'score-parts' },
          part('check', 'تصحيح آلي موثوق', `${num(sum.auto.score)} من ${sum.auto.max}`),
          sum.self.max > 0 && part('person', 'مراجعة ذاتية (تقديرك أنت)', `${num(sum.self.score)} من ${sum.self.max}`),
          sum.pending.max > 0 && part('clock', 'لم يُصحَّح بعد', plural(sum.pending.max, NOUN.mark)),
          part('exam', 'الوقت المستخدم', `${plural(spent, NOUN.minute)} من ${exam.minutes}`))),
      waiting ? h('div', { class: 'grading' },
        grading && h('p', null, 'يجري تشغيل الاختبارات على كودك. يمكنك مراجعة بقية الأسئلة الآن.'),
        unavailable && callout('note', 'تعذر تشغيل Python', 'لم يُحمَّل المفسّر، فلم نضع أي علامة لأسئلة الكود. أعد المحاولة، أو افتح كل سؤال منها وقيّم إجابتك بنفسك.'),
        h('div', { class: 'row' }, unavailable && h('button', { class: 'btn primary', type: 'button', onclick: grade }, icon('reset'), 'أعد محاولة التصحيح'), status.el)) : '');
    paintTopics(exam);
    [...list.children].forEach((row, i) => row.refresh(exam.items[i]));
  }

  function paintTopics(exam) {
    const rows = topicBreakdown(lecture, exam);
    const weak = rows.filter((t) => t.rate < WEAK);
    topics.replaceChildren(h('section', { class: 'panel' }, h('h2', null, 'النتيجة حسب الموضوع'),
      h('ul', { class: 'topic-bars' }, rows.map((t) => {
        const percent = Math.round(t.rate * 100);
        return h('li', null, h('span', { class: 'topic-name' }, t.name), meter(percent, `${t.name} ${percent}%`), h('span', { class: 'topic-value' }, `${num(t.score)} من ${t.max}`));
      })),
      h('p', { class: 'note' }, 'السؤال الذي يغطي موضوعين يُحسب في كليهما.'),
      weak.length > 0
        ? h('div', null, h('h3', null, 'راجع هذه الأقسام أولاً'), h('ul', { class: 'review-links' }, weak.slice(0, 4).map((t) => h('li', null,
          h('a', { href: `#/l/${lecture.number}/study/${t.section}` }, icon('book'), lecture.study.find((s) => s.id === t.section).title)))))
        : h('p', null, `لا يوجد موضوع تحت ${WEAK * 100}% في هذا الامتحان.`)));
  }

  function itemRow(item, index) {
    const question = lecture.byId[item.id];
    const dot = h('span', null, String(index + 1));
    const badge = h('span');
    const mark = h('span', { class: 'marks' });
    const body = h('div', { class: 'review-body' });
    const row = h('details', { class: 'review' },
      h('summary', null, dot, h('span', { class: 'question-name' }, question.title, h('small', null, TYPES[item.type].name)), badge, mark), body);
    let shown = null;
    const fill = (current) => {
      const key = `${current.status}:${unavailable}`;
      if (!row.open || shown === key) return;
      shown = key;
      body.replaceChildren(...review(question, current, index).filter(Boolean));
    };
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
      const variant = question.variants[item.variant];
      const view = codeView(variant.code, { copy: false });
      return [view, outputResult(question, variant, answer.text || '', view)];
    }
    if (item.type === 'mcq') {
      const chosen = answer.choice ?? null;
      return [...mcqStem(question), mcqOptions(question, { chosen, revealed: true, name: `r-${index}` }), mcqExplanation(question, chosen)];
    }
    const d = item.detail || {};
    const picked = answer.lines?.length ? answer.lines.join('، ') : null;
    return [
      d.blank && h('p', null, 'تركت هذا السؤال دون إجابة.'),
      item.type === 'bug' && !d.blank && h('p', null, h('strong', null, 'السطر الذي اخترته: '), picked || 'لم تختر سطراً', item.status === 'auto' && picked ? (d.located ? ' (صحيح)' : ' (ليس موضع الخطأ)') : ''),
      answer.code !== undefined && !d.noFix && !d.blank && codeView(answer.code, { title: 'إجابتك' }),
      d.noFix && h('p', null, 'لم تكتب إصلاحاً للكود.'),
      d.results && testReport(question.tests, d.results, d.error),
      d.stopped && describeFailure({ status: d.stopped }),
      answer.why && h('div', { class: 'why-answer' }, h('p', null, h('strong', null, 'تفسيرك: '), answer.why), h('p', { class: 'note' }, 'قارنه بالتفسير أدناه. لا يدخل في العلامة.')),
      item.status === 'self' && h('p', null, `في تقييمك تحقق ${d.met} من ${d.count} بنود.`),
      solutionView(question),
      item.status === 'pending' && unavailable && selfReviewView(question, (met) => { selfGrade(lecture, id, index, met, question.rubric.length); paint(); }),
    ];
  }

  async function grade() {
    grading = true;
    unavailable = false;
    paint();
    const done = await gradePending(lecture, id, paint);
    grading = false;
    unavailable = !done;
    paint();
  }

  const exam = findExam(id);
  list.append(...exam.items.map(itemRow));
  paint();
  if (exam.items.some((i) => i.status === 'pending')) grade();

  return {
    title: 'نتيجة الامتحان',
    cleanup: () => { alive = false; status.stop(); },
    el: h('div', null,
      h('p', { class: 'crumbs' }, h('a', { href: `#/l/${lecture.number}/exam` }, 'الامتحان'), ' / النتيجة'),
      h('h1', null, 'نتيجة الامتحان'),
      h('p', { class: 'muted' }, `${formatDate(exam.submittedAt)}${exam.auto ? '، سُلّم تلقائياً عند انتهاء الوقت' : ''}`),
      head, topics,
      h('h2', null, 'مراجعة الأسئلة'), h('p', { class: 'muted' }, 'افتح أي سؤال لترى إجابتك والحل والتفسير.'), list,
      h('div', { class: 'row' }, h('a', { class: 'btn primary', href: `#/l/${lecture.number}/exam` }, icon('shuffle'), 'امتحان جديد'), h('a', { class: 'btn ghost', href: '#/progress' }, icon('chart'), 'لوحة التقدم'))),
  };
}
