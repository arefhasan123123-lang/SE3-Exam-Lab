// حفظ التقدم في LocalStorage.
// كل تعديل: قراءة أحدث نسخة من التخزين ثم التعديل ثم الكتابة، كي لا يمحو تبويبٌ عملَ تبويب آخر.

const KEY = 'se3lab.v1';
const LOG_LIMIT = 800;
const EXAM_LIMIT = 30;
const listeners = new Set();

let memory = null;       // بديل عند تعذر LocalStorage (تصفح خاص أو مساحة ممتلئة)
let writable = true;
export const storageProblem = { message: null };

const fresh = () => ({ v: 1, last: null, lectures: {}, log: [], exam: null, exams: [] });

function normalize(raw) {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw) || raw.v !== 1) return null;
  const state = { ...fresh(), ...raw };
  if (!Array.isArray(state.log)) state.log = [];
  if (!Array.isArray(state.exams)) state.exams = [];
  if (!state.lectures || typeof state.lectures !== 'object') state.lectures = {};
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

export function setLast(hash, label) {
  update((state) => { state.last = { hash, label, at: Date.now() }; });
}

export function saveDraft(number, id, value) {
  update((state) => {
    const { drafts } = lectureState(state, number);
    if (value === null) delete drafts[id]; else drafts[id] = value;
  });
}

// self=true: تقييم ذاتي. يُسجَّل لكنه لا يدخل في نسبة الإجابات الصحيحة ولا في نقاط القوة.
export function recordAttempt({ lecture, question, ok, src, self = false, score }) {
  update((state) => {
    const slot = lectureState(state, lecture);
    const entry = (slot.q[question.id] ||= { tries: 0, solved: false, solvedSelf: false });
    entry.tries += 1;
    entry.at = Date.now();
    if (self) entry.solvedSelf ||= ok;
    else { entry.last = ok; entry.solved ||= ok; }
    state.log.push({ t: entry.at, l: lecture, id: question.id, type: question.type, topics: question.topics, ok, src, ...(self && { self }), ...(score !== undefined && { score }) });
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

export function lectureStats(state, lecture) {
  const slot = lectureState(state, lecture.number);
  const sections = lecture.study.length;
  const read = lecture.study.filter((s) => slot.study[s.id]?.done).length;
  const byType = {};
  let solved = 0; let selfOnly = 0; let total = 0;
  for (const [type, key] of [['output', 'outputs'], ['write', 'writing'], ['bug', 'bugs'], ['mcq', 'mcq']]) {
    const done = lecture[key].filter((q) => slot.q[q.id]?.solved).length;
    const self = lecture[key].filter((q) => !slot.q[q.id]?.solved && slot.q[q.id]?.solvedSelf).length;
    byType[type] = { done, self, total: lecture[key].length };
    solved += done; selfOnly += self; total += lecture[key].length;
  }
  const graded = state.log.filter((a) => a.l === lecture.number && !a.self);
  const right = graded.filter((a) => a.ok).length;
  return { sections, read, byType, solved, selfOnly, total, graded: graded.length, right, accuracy: graded.length ? right / graded.length : null };
}

// آخر 12 محاولة لكل موضوع، كي تعكس النتيجة المستوى الحالي وليس البدايات.
export function topicStats(state, lecture) {
  return Object.entries(lecture.topics).map(([key, topic]) => {
    const recent = state.log.filter((a) => a.l === lecture.number && !a.self && a.topics.includes(key)).slice(-12);
    const right = recent.filter((a) => a.ok).length;
    const rate = recent.length ? right / recent.length : null;
    const verdict = recent.length < MIN_EVIDENCE ? 'unknown' : rate >= 0.75 ? 'strong' : rate < 0.5 ? 'weak' : 'mid';
    return { key, ...topic, tries: recent.length, right, rate, verdict };
  });
}

export const wrongMcq = (state, lecture) => lecture.mcq.filter((q) => lectureState(state, lecture.number).q[q.id]?.last === false);

export function bestExam(state) {
  return state.exams.filter((e) => e.final).reduce((best, e) => (!best || e.final.percent > best.final.percent ? e : best), null);
}
