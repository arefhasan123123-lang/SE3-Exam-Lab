import { h, icon, rich, plural, NOUN } from '../dom.js';
import { codeView } from '../codeview.js';
import { loadCourse, loadLecture } from '../data.js';
import { load, lectureStats, lectureState } from '../store.js';

const ORDINALS = ['', 'الأولى', 'الثانية', 'الثالثة', 'الرابعة', 'الخامسة', 'السادسة', 'السابعة', 'الثامنة'];
export const lectureName = (number) => `المحاضرة ${ORDINALS[number] || number}`;

export async function home() {
  const course = await loadCourse();
  const state = load();
  const available = course.lectures.filter((l) => l.available);
  const lectures = Object.fromEntries(await Promise.all(available.map(async (meta) => [meta.number, await loadLecture(meta.number)])));

  return {
    title: 'المقرر',
    el: h('div', { class: 'home' },
      h('section', { class: 'hero' },
        h('div', { class: 'hero-text' },
          h('h1', null, 'تدرّب على الورقة قبل أن تصل إليك'),
          h('p', { class: 'lead' }, `${course.title}، ${course.audience}. شرح مبني على محاضرتك، وأسئلة من الأنواع الأربعة التي حددها الدكتور للامتحان العملي.`),
          h('div', { class: 'row' }, resumeButton(state), h('a', { class: 'btn ghost', href: `#/l/${available[0].number}/exam` }, icon('exam'), 'جرّب امتحاناً'))),
        teaser(course.teaser)),
      h('section', { 'aria-labelledby': 'lectures-title' },
        h('h2', { id: 'lectures-title' }, 'محاضرات المقرر'),
        h('ol', { class: 'lecture-grid' }, course.lectures.map((meta) => lectureCard(meta, lectures[meta.number], state))))),
  };
}

function resumeButton(state) {
  if (!state.last) return h('a', { class: 'btn primary', href: '#/l/1' }, icon('book'), 'ابدأ المحاضرة الأولى');
  return h('a', { class: 'btn primary', href: state.last.hash }, icon('play'), `تابع: ${state.last.label}`);
}

function teaser(data) {
  const reply = h('p', { class: 'teaser-reply', role: 'status' });
  const buttons = data.options.map((option, index) => h('button', {
    class: 'teaser-option', type: 'button', dir: 'ltr',
    onclick: () => {
      const ok = index === data.answer;
      buttons.forEach((button, i) => { button.className = `teaser-option${i === index ? (ok ? ' good' : ' bad') : ''}`; });
      reply.className = `teaser-reply ${ok ? 'good' : 'bad'}`;
      reply.replaceChildren(rich(data.feedback[index]));
    },
  }, option));
  return h('div', { class: 'teaser' },
    h('h2', { class: 'teaser-title' }, data.question),
    codeView(data.code, { copy: false }),
    h('div', { class: 'teaser-options' }, buttons),
    reply);
}

function lectureCard(meta, lecture, state) {
  const name = lectureName(meta.number);
  if (!meta.available) {
    return h('li', { class: 'lecture-card soon' },
      h('div', { class: 'lecture-number', 'aria-hidden': 'true' }, String(meta.number)),
      h('div', { class: 'lecture-main' }, h('h3', null, name), meta.title && h('p', null, meta.title)),
      h('span', { class: 'chip' }, icon('lock'), 'قريباً'));
  }
  const stats = lectureStats(state, lecture);
  const share = Math.round((stats.read / stats.sections) * 100);
  return h('li', { class: 'lecture-card open' },
    h('div', { class: 'lecture-number', 'aria-hidden': 'true' }, String(meta.number)),
    h('div', { class: 'lecture-main' },
      h('h3', null, h('a', { href: `#/l/${meta.number}` }, `${name}: ${meta.title}`)),
      h('p', null, meta.summary),
      h('div', { class: 'meter-row' },
        meter(share, `تقدم الدراسة ${share}%`),
        h('span', null, `الدراسة ${stats.read} من ${stats.sections}`),
        h('span', null, `التمارين ${stats.solved} من ${stats.total}`))),
    h('a', { class: 'btn primary', href: `#/l/${meta.number}`, 'aria-label': `افتح ${name}` }, 'افتح', icon('next')));
}

export function meter(percent, label, tone = '') {
  return h('div', { class: `meter ${tone}`, role: 'img', 'aria-label': label }, h('span', { style: `inline-size:${percent}%` }));
}

export async function lectureHub({ lecture }) {
  const state = load();
  const stats = lectureStats(state, lecture);
  const slot = lectureState(state, lecture.number);
  const nextSection = lecture.study.find((s) => !slot.study[s.id]?.done) || lecture.study[0];
  const base = `#/l/${lecture.number}`;
  const share = Math.round((stats.read / stats.sections) * 100);
  const minutes = lecture.study.reduce((sum, s) => sum + s.minutes, 0);
  const tile = (type, title, text, path, name) => {
    const t = stats.byType[type];
    return h('a', { class: 'hub-tile', href: `${base}/${path}` },
      h('span', { class: 'hub-icon' }, icon(name)),
      h('h3', null, title), h('p', null, text),
      h('span', { class: 'hub-count' }, `${t.done} من ${t.total}`, t.self ? ` (و ${t.self} بمراجعة ذاتية)` : ''),
      meter(Math.round((t.done / t.total) * 100), `${t.done} من ${t.total}`));
  };
  return {
    title: lectureName(lecture.number),
    el: h('div', null,
      h('p', { class: 'crumbs' }, h('a', { href: '#/' }, 'المقرر'), ` / ${lectureName(lecture.number)}`),
      h('h1', null, lecture.title),
      h('p', { class: 'lead' }, lecture.summary),
      h('section', { class: 'hub-study' },
        h('div', { class: 'hub-study-main' },
          h('h2', null, 'الدراسة'),
          h('p', null, `${plural(stats.sections, NOUN.section)}، نحو ${plural(minutes, NOUN.minute)}. أتممت ${stats.read} من ${stats.sections}.`),
          meter(share, `تقدم الدراسة ${share}%`),
          h('a', { class: 'btn primary', href: `${base}/study/${nextSection.id}` }, icon('book'), stats.read ? `تابع: ${nextSection.title}` : 'ابدأ الدراسة')),
        h('ol', { class: 'hub-sections' }, lecture.study.map((s) => h('li', { class: slot.study[s.id]?.done ? 'done' : '' }, h('a', { href: `${base}/study/${s.id}` }, s.title))))),
      h('h2', null, 'التدريب حسب نوع السؤال'),
      h('div', { class: 'hub-grid' },
        tile('output', 'استنتاج الخرج', 'اقرأ الكود واكتب ما يطبعه، ثم قارن سطراً بسطر.', 'output', 'terminal'),
        tile('write', 'كتابة وتعديل الأكواد', 'أضف دالة أو عدّل سلوكاً، والاختبارات تحكم على النتيجة.', 'write', 'pencil'),
        tile('bug', 'تصحيح الأخطاء', 'حدد السطر الخاطئ ثم أصلح الكود.', 'bugs', 'bug'),
        tile('mcq', 'الأتمتة', 'أسئلة الدكتور العشرة كما وردت في البنك الرسمي.', 'mcq', 'list')),
      h('section', { class: 'hub-exam' },
        h('div', null, h('h2', null, 'محاكاة الامتحان الورقي'), h('p', null, 'مؤقت، وعلامات موزعة، ودون تشغيل كود أو حلول حتى التسليم.')),
        h('a', { class: 'btn primary', href: `${base}/exam` }, icon('exam'), 'أنشئ امتحاناً'))),
  };
}
