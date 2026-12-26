// منطق الامتحان دون واجهة: التوليد، التسليم، التصحيح، التحليل.

import { TYPES, TYPE_ORDER, preludeCode } from './data.js';
import { load, update, recordAttempt } from './store.js';
import { gradeOutput, gradeLocation, scoreTests, sameCode, roundMark, BUG_LOCATION_SHARE } from './grade.js';
import { gradeCode } from './runner.js';

// أنواع جاهزة. «مخصص» يبدأ من آخر اختيار ويترك الأعداد للطالب.
export const KINDS = {
  full: { name: 'كامل', minutes: 90, counts: { output: 4, write: 2, bug: 3, mcq: 10 } },
  quick: { name: 'سريع', minutes: 30, counts: { output: 2, write: 1, bug: 1, mcq: 5 } },
  code: { name: 'أكواد فقط', minutes: 75, counts: { output: 4, write: 2, bug: 3, mcq: 0 } },
  mcq: { name: 'أتمتة فقط', minutes: 25, counts: { output: 0, write: 0, bug: 0, mcq: 20 } },
};
export const DEFAULT_MARKS = { output: 8, write: 14, bug: 10, mcq: 1 };
const MINUTES_EACH = { output: 5, write: 12, bug: 7, mcq: 1.2 };
const CAP = { output: 20, write: 12, bug: 20, mcq: 100 };

export const suggestMinutes = (counts) => Math.min(240, Math.max(5, Math.ceil(TYPE_ORDER.reduce((sum, type) => sum + counts[type] * MINUTES_EACH[type], 0) / 5) * 5));

// الأسئلة المتاحة لنوع ضمن المحاضرات المختارة.
// الأتمتة رسمية دائماً. المحاضرة 8 لا أسئلة رسمية لها، فتُستخدم أسئلتها التدريبية عند اختيارها وحدها فقط.
export function poolOf(course, lectures, type) {
  const all = lectures.flatMap((number) => course.lecture(number)[TYPES[type].key]);
  if (type !== 'mcq') return all;
  const official = all.filter((question) => question.official);
  return official.length ? official : all;
}
export const limitOf = (course, lectures, type) => Math.min(CAP[type], poolOf(course, lectures, type).length);

const pickRandom = (list) => list[Math.floor(Math.random() * list.length)];
const LEVEL_SHARE = { 1: 0.3, 2: 0.45, 3: 0.25 };

// يوازن بين المحاضرات والمستويات والمواضيع، ويتجنب ما ظهر حديثاً، ثم العشوائية.
// كل سؤال يُسحب من المجموعة عند اختياره، فلا يتكرر داخل الامتحان.
function choose(pool, count, { recent, covered, perLecture }) {
  const rest = [...pool];
  const chosen = [];
  const levels = { 1: 0, 2: 0, 3: 0 };
  const inType = new Map();
  while (chosen.length < count && rest.length) {
    let best = 0;
    let bestScore = -Infinity;
    rest.forEach((question, i) => {
      const freshTopics = question.topics.filter((topic) => !covered.has(`${question.lecture}:${topic}`)).length;
      const levelGap = question.level ? Math.max(-1.5, Math.min(1.5, LEVEL_SHARE[question.level] * count - levels[question.level])) : 0;
      const score = Math.random() * 2 + Math.min(freshTopics, 2) + levelGap * 1.4
        - (recent.get(question.id) || 0) * 3
        - (inType.get(question.lecture) || 0) * 4
        - (perLecture.get(question.lecture) || 0) * 0.8;
      if (score > bestScore) { bestScore = score; best = i; }
    });
    const [question] = rest.splice(best, 1);
    question.topics.forEach((topic) => covered.add(`${question.lecture}:${topic}`));
    if (question.level) levels[question.level] += 1;
    inType.set(question.lecture, (inType.get(question.lecture) || 0) + 1);
    perLecture.set(question.lecture, (perLecture.get(question.lecture) || 0) + 1);
    chosen.push(question);
  }
  return chosen;
}

// التوليد يعتمد على الفهرس الخفيف وحده، فلا يحتاج تحميل بنوك الأسئلة.
export function generateExam(course, { kind, lectures, counts, marks, minutes }) {
  const history = load().exams.slice(-8);
  const recent = new Map();
  const usedVariants = new Map();
  history.forEach((exam, i) => exam.items.forEach((item) => {
    recent.set(item.id, (recent.get(item.id) || 0) + (i + 1) / history.length);
    if (item.type === 'output') usedVariants.set(item.id, item.variant);
  }));
  const context = { recent, covered: new Set(), perLecture: new Map() };
  const items = TYPE_ORDER.flatMap((type) => {
    const picked = choose(poolOf(course, lectures, type), counts[type], context);
    picked.sort((a, b) => (type === 'mcq' ? a.lecture - b.lecture || a.position - b.position : a.level - b.level));
    return picked.map((question) => {
      const item = { type, id: question.id, max: marks[type] };
      if (type === 'output') {
        const others = Array.from({ length: question.variants || 1 }, (_, i) => i).filter((i) => i !== usedVariants.get(question.id));
        item.variant = pickRandom(others.length ? others : [0]);
      }
      return item;
    });
  });
  const now = Date.now();
  return { id: `e${now.toString(36)}`, kind, lectures, lecture: lectures.length === 1 ? lectures[0] : null, startedAt: now, endsAt: now + minutes * 60000, minutes, items, answers: {}, flags: [], current: 0 };
}

// امتحانات النسخة الأولى تحمل lecture فقط، دون kind أو lectures
export const examLectures = (exam) => exam.lectures || (exam.lecture ? [exam.lecture] : []);
export function examTitle(exam, total) {
  const lectures = examLectures(exam);
  const scope = lectures.length === 1 ? `المحاضرة ${lectures[0]}` : lectures.length === total ? 'كل المحاضرات' : `المحاضرات ${lectures.join('، ')}`;
  return `${exam.kind && KINDS[exam.kind] ? `امتحان ${KINDS[exam.kind].name}` : exam.kind === 'bank' ? 'اختبار البنك' : exam.kind ? 'امتحان مخصص' : 'امتحان'}، ${scope}`;
}

export const isAnswered = (item, answer, question) => {
  if (!answer) return false;
  if (item.type === 'output') return Boolean(answer.text?.trim());
  if (item.type === 'mcq') return answer.choice !== undefined;
  const changed = answer.code !== undefined && !sameCode(answer.code, item.type === 'bug' ? question.buggy : question.starter);
  return changed || Boolean(answer.lines?.length);
};

// يحوّل الامتحان الجاري إلى نتيجة. يُصحَّح الخرج والأتمتة فوراً، والكود لاحقاً عبر gradePending.
// questions: Map من المعرّف إلى السؤال الكامل.
export function submitExam(questions, { auto = false } = {}) {
  const exam = load().exam;
  if (!exam) return null;
  const items = exam.items.map((item, i) => {
    const question = questions.get(item.id);
    const answer = exam.answers[i] || {};
    const base = { ...item, answer };
    if (item.type === 'output') {
      const graded = gradeOutput(answer.text || '', question.variants[item.variant].expected);
      return { ...base, status: 'auto', score: roundMark(graded.fraction * item.max) };
    }
    if (item.type === 'mcq') return { ...base, status: 'auto', score: answer.choice === question.answer ? item.max : 0 };
    if (!isAnswered(item, answer, question)) return { ...base, status: 'auto', score: 0, detail: { blank: true } };
    return { ...base, status: 'pending', score: null };
  });
  const submittedAt = Math.min(Date.now(), exam.endsAt);
  const { id, kind, lecture, lectures, startedAt, minutes } = exam;
  const result = { id, kind, lecture, lectures, startedAt, submittedAt, minutes, auto, items, final: null };
  const stored = update((state) => {
    if (!state.exam || state.exam.id !== id) return false;   // سُلّم من تبويب آخر
    state.exam = null;
    state.exams.push(result);
    return true;
  });
  if (!stored) return id;
  items.forEach((item) => { if (item.status === 'auto') log(questions, item); });
  finalize(id);
  return id;
}

function log(questions, item) {
  recordAttempt({ question: questions.get(item.id), ok: item.score === item.max, src: 'exam', self: item.status === 'self', score: [item.score, item.max] });
}

export const findExam = (id) => load().exams.find((e) => e.id === id);

function setItem(examId, index, patch) {
  update((state) => {
    const exam = state.exams.find((e) => e.id === examId);
    if (exam) Object.assign(exam.items[index], patch);
  });
}

// لا تُحسب نتيجة نهائية ما دام سؤال واحد بانتظار التصحيح.
function finalize(examId) {
  update((state) => {
    const exam = state.exams.find((e) => e.id === examId);
    if (!exam || exam.items.some((i) => i.status === 'pending')) return;
    const total = totals(exam);
    exam.final = { percent: Math.round(((total.auto.score + total.self.score) / total.max) * 100), selfMarks: total.self.max };
  });
}

export function totals(exam) {
  const sum = (status) => exam.items.filter((i) => i.status === status)
    .reduce((acc, i) => ({ score: acc.score + (i.score || 0), max: acc.max + i.max }), { score: 0, max: 0 });
  return { auto: sum('auto'), self: sum('self'), pending: sum('pending'), max: exam.items.reduce((s, i) => s + i.max, 0) };
}

// تصحيح أسئلة الكود بتشغيل الاختبارات فعلياً. تعيد false إذا تعذر تشغيل Python.
export async function gradePending(questions, examId, onProgress) {
  const count = findExam(examId).items.length;
  for (let index = 0; index < count; index += 1) {
    const item = findExam(examId)?.items[index];
    if (!item || item.status !== 'pending') continue;
    const question = questions.get(item.id);
    const isBug = item.type === 'bug';
    const located = isBug && gradeLocation(item.answer.lines || [], question);
    const starter = isBug ? question.buggy : question.starter;
    let fraction = 0;
    let detail = { located };
    if (item.answer.code !== undefined && !sameCode(item.answer.code, starter)) {
      const outcome = await gradeCode(item.answer.code, question, preludeCode(question));
      if (outcome.status === 'unavailable') return false;
      if (outcome.status === 'ok') {
        fraction = scoreTests(question.tests, outcome.data.results).fraction;
        detail = { ...detail, results: outcome.data.results.map(({ ok, message }) => ({ ok, message })), error: outcome.data.error };
      } else detail = { ...detail, stopped: outcome.status };
    } else detail = { ...detail, noFix: true };
    if (findExam(examId)?.items[index].status !== 'pending') continue;   // قُيّم أثناء الانتظار (ذاتياً أو من تبويب آخر)
    const share = isBug ? (located ? BUG_LOCATION_SHARE : 0) + (1 - BUG_LOCATION_SHARE) * fraction : fraction;
    const patch = { status: 'auto', score: roundMark(share * item.max), detail };
    setItem(examId, index, patch);
    log(questions, { ...item, ...patch });
    onProgress?.(index);
  }
  finalize(examId);
  return true;
}

export function selfGrade(questions, examId, index, met, count) {
  const item = findExam(examId).items[index];
  if (item.status !== 'pending') return;
  const patch = { status: 'self', score: roundMark((met / count) * item.max), detail: { met, count } };
  setItem(examId, index, patch);
  log(questions, { ...item, ...patch });
  finalize(examId);
}

export function topicBreakdown(course, exam) {
  const byTopic = new Map();
  for (const item of exam.items) {
    const question = course.byId.get(item.id);
    if (item.status === 'pending' || !question) continue;
    const lecture = course.lecture(question.lecture);
    for (const key of question.topics) {
      const name = `${lecture.number}:${key}`;
      if (!byTopic.has(name)) byTopic.set(name, { ...lecture.topics[key], lecture: lecture.number, score: 0, max: 0 });
      const slot = byTopic.get(name);
      slot.score += item.score;
      slot.max += item.max;
    }
  }
  return [...byTopic.values()].map((topic) => ({ ...topic, rate: topic.score / topic.max })).sort((a, b) => a.rate - b.rate);
}

export function typeBreakdown(exam) {
  return TYPE_ORDER.map((type) => {
    const items = exam.items.filter((item) => item.type === type && item.status !== 'pending');
    return { type, count: items.length, score: items.reduce((sum, item) => sum + item.score, 0), max: items.reduce((sum, item) => sum + item.max, 0) };
  }).filter((row) => row.count);
}
