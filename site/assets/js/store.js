// حفظ التقدم في LocalStorage.
// كل تعديل: قراءة أحدث نسخة من التخزين ثم التعديل ثم الكتابة، كي لا يمحو تبويبٌ عملَ تبويب آخر.
//
// شكل البيانات v:1 ثابت منذ النسخة الأولى للموقع. أي حقل جديد يُضاف ولا يغيّر معنى حقل قديم،
// ومعرّفات الأسئلة والأقسام لا تتغير، فيبقى تقدم الطلاب السابقين كما هو.

import { TYPES, TYPE_ORDER } from './data.js';

const KEY = 'se3lab.v1';
const LOG_LIMIT = 2500;
const EXAM_LIMIT = 40;
const listeners = new Set();

let memory = null;       // بديل عند تعذر LocalStorage (تصفح خاص أو مساحة ممتلئة)
let writable = true;
export const storageProblem = { message: null };

const fresh = () => ({ v: 1, last: null, lectures: {}, log: [], exam: null, exams: [], places: {} });

function normalize(raw) {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw) || raw.v !== 1) return null;
  const state = { ...fresh(), ...raw };
  if (!Array.isArray(state.log)) state.log = [];
  if (!Array.isArray(state.exams)) state.exams = [];
  if (!state.lectures || typeof state.lectures !== 'object') state.lectures = {};
  if (!state.places || typeof state.places !== 'object') state.places = {};
  if (state.exam && (!Array.isArray(state.exam.items) || !Number.isFinite(state.exam.endsAt))) state.exam = null;
  return state;
}

export function load() {
  if (!writable) return memory;
  let text;
  try {
    text = localStorage.getItem(KEY);
  } catch {
    return useMemory('المتصفح يمنع التخزين، فلن يُحفظ تقدمك بعد إغلاق الصفحة.');
  }
  if (!text) return fresh();
  try {
    const state = normalize(JSON.parse(text));
    if (state) return state;
  } catch { /* نص تالف، يُعالج أدناه */ }
  try { localStorage.setItem(`${KEY}.damaged`, text); localStorage.removeItem(KEY); } catch { /* لا شيء إضافي */ }
  storageProblem.message = 'كانت بيانات التقدم المحفوظة تالفة، فبدأنا من جديد واحتفظنا بنسخة منها.';
  return fresh();
}

function useMemory(message) {
  writable = false;
  memory ||= fresh();
  storageProblem.message = message;
  return memory;
}

export function update(change) {
  const state = load();
  const result = change(state);
  if (state.log.length > LOG_LIMIT) state.log.splice(0, state.log.length - LOG_LIMIT);
  if (state.exams.length > EXAM_LIMIT) state.exams.splice(0, state.exams.length - EXAM_LIMIT);
  if (writable) {
    try {
      localStorage.setItem(KEY, JSON.stringify(state));
    } catch {
      memory = state;
      useMemory('مساحة التخزين في المتصفح ممتلئة، فلن يُحفظ التقدم الجديد بعد إغلاق الصفحة.');
    }
  }
  listeners.forEach((listener) => listener(state));
  return result;
}

export function subscribe(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function onExternalChange(listener) {
  window.addEventListener('storage', (event) => { if (event.key === KEY || event.key === null) listener(load()); });
}

// ---------------------------------------------------------------- مساعدات
export function lectureState(state, number) {
  const slot = (state.lectures[number] ||= {});
  slot.study ||= {};
  slot.q ||= {};
  slot.drafts ||= {};
  return slot;
}

const entryOf = (state, question) => state.lectures[question.lecture]?.q?.[question.id];
export { entryOf };

export function setLast(hash, label) {
  update((state) => { state.last = { hash, label, at: Date.now() }; });
}

// موضع التوقف في تدريب الأتمتة: لكل مجموعة (محاضرة أو البنك كله) آخر سؤال مفتوح
export function savePlace(key, id) {
  update((state) => { state.places[key] = id; });
}

export function saveDraft(number, id, value) {
  update((state) => {
    const { drafts } = lectureState(state, number);
    if (value === null) delete drafts[id]; else drafts[id] = value;
  });
}

// self=true: تقييم ذاتي. يُسجَّل لكنه لا يدخل في نسبة الإجابات الصحيحة ولا في نقاط القوة.
export function recordAttempt({ question, ok, src, self = false, score }) {
  update((state) => {
    const slot = lectureState(state, question.lecture);
    const entry = (slot.q[question.id] ||= { tries: 0, solved: false, solvedSelf: false });
    entry.tries += 1;
    entry.at = Date.now();
    if (self) entry.solvedSelf ||= ok;
    else { entry.last = ok; entry.solved ||= ok; }
    state.log.push({ t: entry.at, l: question.lecture, id: question.id, type: question.type, topics: question.topics, ok, src, ...(self && { self }), ...(score !== undefined && { score }) });
  });
}

export function markSection(number, id, done) {
  update((state) => {
    const slot = (lectureState(state, number).study[id] ||= {});
    slot.done = done;
    slot.at = Date.now();
  });
}

export function exportText() {
  return JSON.stringify({ app: 'SE3 Exam Lab', exportedAt: new Date().toISOString(), state: load() }, null, 1);
}

export function importText(text) {
  const parsed = JSON.parse(text);
  const state = normalize(parsed.state);
  if (parsed.app !== 'SE3 Exam Lab' || !state) throw new Error('الملف ليس نسخة احتياطية من SE3 Exam Lab');
  update((current) => { Object.keys(current).forEach((k) => delete current[k]); Object.assign(current, state); });
}

export function resetAll() {
  update((current) => { Object.keys(current).forEach((k) => delete current[k]); Object.assign(current, fresh()); });
}

// ---------------------------------------------------------------- إحصاءات
export const MIN_EVIDENCE = 3;

// 0% تعني لا شيء و100% تعني كل شيء. ما بينهما لا يُقرَّب إلى أي منهما.
export const percentOf = (part, whole) => (!whole || !part ? 0 : part >= whole ? 100 : Math.min(99, Math.max(1, Math.round((part / whole) * 100))));

// التقدم = الأقسام المكتملة + التمارين المحلولة، من مجموعهما. المراجعة الذاتية تُحسب إنجازاً لا علامة.
export function lectureStats(state, lecture) {
  const slot = lectureState(state, lecture.number);
  const sections = lecture.sections.length;
  const read = lecture.sections.filter((section) => slot.study[section.id]?.done).length;
  const byType = {};
  let solved = 0; let selfOnly = 0; let total = 0;
  for (const type of TYPE_ORDER) {
    const questions = lecture[TYPES[type].key];
    const done = questions.filter((q) => slot.q[q.id]?.solved).length;
    const self = questions.filter((q) => !slot.q[q.id]?.solved && slot.q[q.id]?.solvedSelf).length;
    byType[type] = { done, self, total: questions.length, tries: 0, right: 0 };
    solved += done; selfOnly += self; total += questions.length;
  }
  let graded = 0; let right = 0;
  for (const attempt of state.log) {
    if (attempt.l !== lecture.number || attempt.self || !byType[attempt.type]) continue;
    graded += 1; byType[attempt.type].tries += 1;
    if (attempt.ok) { right += 1; byType[attempt.type].right += 1; }
  }
  const finished = read + solved + selfOnly;
  const whole = sections + total;
  return { sections, read, byType, solved, selfOnly, total, graded, right, finished, whole, percent: percentOf(finished, whole) };
}

export function courseStats(state, course) {
  const lectures = course.open.map((lecture) => ({ lecture, stats: lectureStats(state, lecture) }));
  const sum = (pick) => lectures.reduce((total, { stats }) => total + pick(stats), 0);
  const byType = Object.fromEntries(TYPE_ORDER.map((type) => [type, Object.fromEntries(['done', 'self', 'total', 'tries', 'right'].map((field) => [field, sum((s) => s.byType[type][field])]))]));
  const totals = Object.fromEntries(['sections', 'read', 'solved', 'selfOnly', 'total', 'graded', 'right', 'finished', 'whole'].map((field) => [field, sum((s) => s[field])]));
  return { lectures, byType, ...totals, percent: percentOf(totals.finished, totals.whole) };
}

// آخر 12 محاولة لكل موضوع، كي تعكس النتيجة المستوى الحالي وليس البدايات.
export function topicStats(state, lecture) {
  const log = state.log.filter((a) => a.l === lecture.number && !a.self && Array.isArray(a.topics));
  return Object.entries(lecture.topics).map(([key, topic]) => {
    const recent = log.filter((a) => a.topics.includes(key)).slice(-12);
    const right = recent.filter((a) => a.ok).length;
    const rate = recent.length ? right / recent.length : null;
    const verdict = recent.length < MIN_EVIDENCE ? 'unknown' : rate >= 0.75 ? 'strong' : rate < 0.5 ? 'weak' : 'mid';
    return { key, lecture: lecture.number, ...topic, tries: recent.length, right, rate, verdict };
  });
}

export const weakTopics = (state, course) => course.open.flatMap((lecture) => topicStats(state, lecture))
  .filter((topic) => topic.verdict === 'weak').sort((a, b) => a.rate - b.rate);

// سؤال في «الأخطاء» = آخر إجابة مصححة آلياً عنه خاطئة. يخرج من القائمة عند أول إجابة صحيحة.
export function mistakes(state, course) {
  return [...course.byId.values()].filter((question) => entryOf(state, question)?.last === false)
    .sort((a, b) => (entryOf(state, b).at || 0) - (entryOf(state, a).at || 0));
}

const finals = (state) => state.exams.filter((exam) => exam.final);
export const bestExam = (state) => finals(state).reduce((best, exam) => (!best || exam.final.percent > best.final.percent ? exam : best), null);

// ماذا أراجع الآن؟ كل اقتراح مبني على بيانات الطالب، ويذكر سببه.
export function suggestions(state, course, plural) {
  const list = [];
  for (const topic of weakTopics(state, course).slice(0, 2)) {
    list.push({ icon: 'book', title: topic.name, why: `موضوع ضعيف: ${topic.right} من آخر ${topic.tries} إجابات صحيحة`, href: `#/l/${topic.lecture}/study/${topic.section}` });
  }
  const wrong = mistakes(state, course);
  if (wrong.length) list.push({ icon: 'reset', title: 'أعد حل أخطائك', why: `بقي للتصحيح: ${plural(wrong.length)}`, href: '#/mistakes' });

  const { lectures } = courseStats(state, course);
  const started = lectures.filter(({ stats }) => stats.finished > 0 || stats.graded > 0);
  const reading = started.find(({ stats }) => stats.read > 0 && stats.read < stats.sections);
  if (reading) {
    const slot = lectureState(state, reading.lecture.number);
    const next = reading.lecture.sections.find((section) => !slot.study[section.id]?.done);
    list.push({ icon: 'book', title: next.title, why: `القسم التالي في المحاضرة ${reading.lecture.number}`, href: `#/l/${reading.lecture.number}/study/${next.id}` });
  }
  const idle = started.flatMap(({ lecture, stats }) => TYPE_ORDER.map((type) => ({ lecture, type, stat: stats.byType[type], read: stats.read })))
    .find(({ stat, read }) => read >= 2 && !stat.done && !stat.self && !stat.tries);
  if (idle) list.push({ icon: TYPES[idle.type].icon, title: `${TYPES[idle.type].name}، المحاضرة ${idle.lecture.number}`, why: 'درست المحاضرة ولم تجرّب هذا النوع بعد', href: `#/l/${idle.lecture.number}/${TYPES[idle.type].path}` });
  const nextLecture = lectures.find(({ stats }) => !stats.finished && !stats.graded);
  if (nextLecture && started.length) list.push({ icon: 'play', title: `ابدأ المحاضرة ${nextLecture.lecture.number}`, why: nextLecture.lecture.title, href: `#/l/${nextLecture.lecture.number}` });
  if (!state.exams.length && started.length) list.push({ icon: 'exam', title: 'جرّب امتحاناً سريعاً', why: 'لم تسلّم أي امتحان بعد', href: '#/exams' });
  return list.slice(0, 4);
}
