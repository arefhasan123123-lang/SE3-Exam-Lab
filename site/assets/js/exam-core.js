// منطق الامتحان دون واجهة: التوليد، التسليم، التصحيح، التحليل.

import { TYPES } from './data.js';
import { load, update, recordAttempt } from './store.js';
import { gradeOutput, gradeLocation, scoreTests, sameCode, roundMark, BUG_LOCATION_SHARE } from './grade.js';
import { gradeCode } from './runner.js';

export const PRESETS = {
  full: { name: 'كامل', minutes: 90, counts: { output: 4, write: 2, bug: 3, mcq: 10 } },
  quick: { name: 'سريع', minutes: 30, counts: { output: 2, write: 1, bug: 1, mcq: 5 } },
};
export const DEFAULT_MARKS = { output: 8, write: 14, bug: 10, mcq: 1 };
export const TYPE_ORDER = ['output', 'write', 'bug', 'mcq'];

const pickRandom = (list) => list[Math.floor(Math.random() * list.length)];

// يفضّل: أسئلة لم تظهر حديثاً، ومواضيع لم تُغطَّ بعد، ثم العشوائية.
function choose(pool, count, recent, covered) {
  const rest = [...pool];
  const chosen = [];
  while (chosen.length < count && rest.length) {
    let best = 0;
    let bestScore = -Infinity;
    rest.forEach((question, i) => {
      const fresh = question.topics.filter((t) => !covered.has(t)).length;
      const score = Math.random() * 2 + Math.min(fresh, 2) - (recent.get(question.id) || 0) * 3;
      if (score > bestScore) { bestScore = score; best = i; }
    });
    const [question] = rest.splice(best, 1);
    question.topics.forEach((t) => covered.add(t));
    chosen.push(question);
  }
  return chosen;
}

export function generateExam(lecture, { counts, marks, minutes }) {
  const history = load().exams.filter((e) => e.lecture === lecture.number).slice(-8);
  const recent = new Map();
  const usedVariants = new Map();
  history.forEach((exam, i) => exam.items.forEach((item) => {
    recent.set(item.id, (recent.get(item.id) || 0) + (i + 1) / history.length);
    if (item.type === 'output') usedVariants.set(item.id, item.variant);
  }));
  const covered = new Set();
  const items = TYPE_ORDER.flatMap((type) => {
    const picked = choose(lecture[TYPES[type].key], counts[type], recent, covered);
    if (type === 'mcq') picked.sort((a, b) => a.number - b.number);
    else picked.sort((a, b) => a.level - b.level);
    return picked.map((question) => {
      const item = { type, id: question.id, max: marks[type] };
      if (type === 'output') {
        const others = question.variants.map((_, i) => i).filter((i) => i !== usedVariants.get(question.id));
        item.variant = pickRandom(others.length ? others : [0]);
      }
      return item;
    });
  });
  const now = Date.now();
  return { id: `e${now.toString(36)}`, lecture: lecture.number, startedAt: now, endsAt: now + minutes * 60000, minutes, items, answers: {}, flags: [], current: 0 };
}

export const isAnswered = (item, answer, question) => {
  if (!answer) return false;
  if (item.type === 'output') return Boolean(answer.text?.trim());
  if (item.type === 'mcq') return answer.choice !== undefined;
  const changed = answer.code !== undefined && !sameCode(answer.code, item.type === 'bug' ? question.buggy : question.starter);
  return changed || Boolean(answer.lines?.length);
};

// يحوّل الامتحان الجاري إلى نتيجة. يُصحَّح الخرج والأتمتة فوراً، والكود لاحقاً عبر gradePending.
export function submitExam(lecture, { auto = false } = {}) {
  const exam = load().exam;
  if (!exam) return null;
  const items = exam.items.map((item, i) => {
    const question = lecture.byId[item.id];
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
  const result = { id: exam.id, lecture: exam.lecture, startedAt: exam.startedAt, submittedAt, minutes: exam.minutes, auto, items, final: null };
  const stored = update((state) => {
    if (!state.exam || state.exam.id !== exam.id) return false;   // سُلّم من تبويب آخر
    state.exam = null;
    state.exams.push(result);
    return true;
  });
  if (!stored) return exam.id;
  items.forEach((item) => { if (item.status === 'auto') log(lecture, item); });
  finalize(exam.id);
  return exam.id;
}

function log(lecture, item) {
  recordAttempt({ lecture: lecture.number, question: lecture.byId[item.id], ok: item.score === item.max, src: 'exam', self: item.status === 'self', score: [item.score, item.max] });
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
export async function gradePending(lecture, examId, onProgress) {
  const count = findExam(examId).items.length;
  for (let index = 0; index < count; index += 1) {
    const item = findExam(examId)?.items[index];
    if (!item || item.status !== 'pending') continue;
    const question = lecture.byId[item.id];
    const isBug = item.type === 'bug';
    const located = isBug && gradeLocation(item.answer.lines || [], question);
    const starter = isBug ? question.buggy : question.starter;
    let fraction = 0;
    let detail = { located };
    if (item.answer.code !== undefined && !sameCode(item.answer.code, starter)) {
      const outcome = await gradeCode(item.answer.code, question, lecture.preludeOf(question));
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
    log(lecture, { ...item, ...patch });
    onProgress?.(index);
  }
  finalize(examId);
  return true;
}

export function selfGrade(lecture, examId, index, met, count) {
  const item = findExam(examId).items[index];
  if (item.status !== 'pending') return;
  const patch = { status: 'self', score: roundMark((met / count) * item.max), detail: { met, count } };
  setItem(examId, index, patch);
  log(lecture, { ...item, ...patch });
  finalize(examId);
}

export function topicBreakdown(lecture, exam) {
  const byTopic = {};
  exam.items.filter((i) => i.status !== 'pending').forEach((item) => lecture.byId[item.id].topics.forEach((key) => {
    const slot = (byTopic[key] ||= { key, ...lecture.topics[key], score: 0, max: 0 });
    slot.score += item.score;
    slot.max += item.max;
  }));
  return Object.values(byTopic).map((t) => ({ ...t, rate: t.score / t.max })).sort((a, b) => a.rate - b.rate);
}
