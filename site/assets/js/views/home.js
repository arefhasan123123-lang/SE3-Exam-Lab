import { h, icon, rich, plural, NOUN } from '../dom.js';
import { codeView } from '../codeview.js';
import { loadCourse, TYPES, TYPE_ORDER } from '../data.js';
import { load, lectureStats, lectureState, courseStats, suggestions, percentOf } from '../store.js';
import { lectureName, meter, crumbs, linkRow } from '../ui.js';

export async function home() {
  const course = await loadCourse();
  const state = load();
  const stats = courseStats(state, course);
  const returning = Boolean(state.last);
  return {
    title: 'الرئيسية',
    el: h('div', { class: 'home' },
      h('section', { class: `hero${returning ? ' returning' : ''}` },
        h('div', { class: 'hero-text' },
          h('h1', null, 'تدرّب على الورقة قبل أن تصل إليك'),
          h('p', { class: 'lead' }, returning
            ? `أنجزت ${stats.percent}% من المقرر: ${stats.read} من ${stats.sections} قسماً، و ${stats.solved + stats.selfOnly} من ${stats.total} تمريناً.`
            : `${course.title}، ${course.audience}. ثماني محاضرات، ومئة سؤال من بنك الدكتور، وتمارين كود بأنواع الامتحان العملي.`),
          returning && meter(stats.percent, `تقدم المقرر ${stats.percent}%`),
          h('div', { class: 'row stretch' },
            returning
              ? h('a', { class: 'btn primary', href: state.last.hash }, icon('play'), h('span', { class: 'clip' }, `تابع: ${state.last.label}`))
              : h('a', { class: 'btn primary', href: '#/l/1' }, icon('book'), 'ابدأ المحاضرة الأولى'),
            h('a', { class: 'btn ghost', href: '#/exams' }, icon('exam'), 'أنشئ امتحاناً'))),
        returning ? nextSteps(state, course) : teaser(course.teaser)),
      h('section', { 'aria-labelledby': 'lectures-title' },
        h('h2', { id: 'lectures-title' }, 'المحاضرات'),
        h('ol', { class: 'lecture-grid' }, stats.lectures.map((item) => lectureCard(item))))),
  };
}

export function suggestionList(state, course) {
  return suggestions(state, course, (n) => plural(n, NOUN.question)).map((item) => linkRow({ href: item.href, name: item.icon, title: item.title, note: item.why }));
}

function nextSteps(state, course) {
  const rows = suggestionList(state, course);
  return h('section', { class: 'next-steps' }, h('h2', null, 'ماذا تراجع الآن؟'), rows.length ? rows : h('p', { class: 'muted' }, 'أكمل قسماً أو حل تمريناً، وستظهر هنا اقتراحات مبنية على نتائجك.'));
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
    h('h2', null, data.question),
    codeView(data.code, { copy: false }),
    h('div', { class: 'teaser-options' }, buttons),
    reply);
}

function lectureCard({ lecture, stats }) {
  const name = lectureName(lecture.number);
  return h('li', null, h('a', { class: 'lecture-card', href: `#/l/${lecture.number}` },
    h('span', { class: 'lecture-number', 'aria-hidden': 'true' }, String(lecture.number)),
    h('span', { class: 'lecture-main' },
      h('span', { class: 'sr' }, `${name}: `),
      h('strong', null, lecture.title),
      h('span', { class: 'lecture-summary' }, lecture.summary),
      h('span', { class: 'meter-row' }, meter(stats.percent, `أنجزت ${stats.percent}% من ${name}`), h('span', { 'aria-hidden': 'true' }, `${stats.percent}%`)))));
}

export async function lectureHub({ course, lecture }) {
  const state = load();
  const stats = lectureStats(state, lecture);
  const slot = lectureState(state, lecture.number);
  const nextSection = lecture.sections.find((s) => !slot.study[s.id]?.done) || lecture.sections[0];
  const base = `#/l/${lecture.number}`;
  const minutes = lecture.sections.reduce((sum, s) => sum + s.minutes, 0);
  const official = lecture.mcq.some((q) => q.official);
  const previous = course.lecture(lecture.number - 1);
  const next = course.lecture(lecture.number + 1);
  return {
    title: lectureName(lecture.number),
    el: h('div', { class: 'hub' },
      crumbs(['الرئيسية', '#/'], lectureName(lecture.number)),
      h('h1', null, lecture.title),
      h('p', { class: 'lead' }, lecture.summary),
      h('div', { class: 'hub-columns' },
        h('section', { class: 'panel hub-study' },
          h('h2', null, 'الدراسة'),
          h('p', { class: 'muted' }, `${plural(stats.sections, NOUN.section)}، نحو ${plural(minutes, NOUN.minute)}. أتممت ${stats.read} من ${stats.sections}.`),
          meter(percentOf(stats.read, stats.sections), `أتممت ${stats.read} من ${stats.sections} أقسام`),
          h('a', { class: 'btn primary block', href: `${base}/study/${nextSection.id}` }, icon('book'), h('span', { class: 'clip' }, stats.read ? `تابع: ${nextSection.title}` : 'ابدأ الدراسة')),
          h('ol', { class: 'toc-list' }, lecture.sections.map((s) => h('li', { class: slot.study[s.id]?.done ? 'done' : '' }, h('a', { href: `${base}/study/${s.id}` }, s.title))))),
        h('div', null,
          h('section', { class: 'hub-practice' }, h('h2', null, 'التدريب'),
            typeRows(lecture, stats),
            !official && h('p', { class: 'note' }, 'لا يحوي بنك الدكتور أسئلة عن هذه المحاضرة. أسئلة الأتمتة فيها تدريبية من إعداد المنصة.')),
          h('section', { class: 'hub-exam' },
            h('h2', null, 'امتحان عن هذه المحاضرة'), h('p', null, 'مؤقت وعلامات، ودون تشغيل كود أو حلول حتى التسليم.'),
            h('a', { class: 'btn primary block', href: `${base}/exam` }, icon('exam'), 'أنشئ امتحاناً')))),
      h('nav', { class: 'pager', 'aria-label': 'المحاضرات المجاورة' },
        previous ? h('a', { class: 'btn ghost', href: `#/l/${previous.number}` }, icon('prev'), `المحاضرة ${previous.number}`) : h('span'),
        next ? h('a', { class: 'btn ghost', href: `#/l/${next.number}` }, `المحاضرة ${next.number}`, icon('next')) : h('span'))),
  };
}

export function typeRows(lecture, stats) {
  return h('div', { class: 'link-rows' }, TYPE_ORDER.map((type) => {
    const t = stats.byType[type];
    return linkRow({
      href: `#/l/${lecture.number}/${TYPES[type].path}`, name: TYPES[type].icon, title: TYPES[type].name,
      note: t.self ? `${TYPES[type].about}. منها ${t.self} بمراجعة ذاتية` : TYPES[type].about,
      value: `${t.done + t.self}/${t.total}`, percent: percentOf(t.done + t.self, t.total),
    });
  }));
}
