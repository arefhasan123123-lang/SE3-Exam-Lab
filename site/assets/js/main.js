import { h, icon, toast } from './dom.js';
import { loadCourse, loadQuestions } from './data.js';
import { load, update, onExternalChange, storageProblem } from './store.js';
import { lockRunner } from './runner.js';
import { submitExam } from './exam-core.js';
import { home, lectureHub } from './views/home.js';
import { study } from './views/study.js';
import { practiceHub, mistakesPage, questionList, questionPage } from './views/practice.js';
import { mcqHome, mcqTrain, mcqTest } from './views/mcq.js';
import { examSetup, examRun, examLock } from './views/exam.js';
import { examResult } from './views/result.js';
import { progress } from './views/progress.js';

const main = document.getElementById('main');
let cleanup = null;
let renderId = 0;

// المسار -> الصفحة. إضافة محاضرة لا تحتاج أي مسار جديد.
const ROUTES = [
  [/^\/?$/, () => home()],
  [/^\/practice$/, (ctx) => practiceHub(ctx)],
  [/^\/mistakes$/, (ctx) => mistakesPage(ctx)],
  [/^\/bank$/, (ctx) => mcqHome(ctx)],
  [/^\/bank\/train(?:\/([\w-]+))?$/, (ctx, id) => mcqTrain({ ...ctx, id })],
  [/^\/bank\/wrong$/, (ctx) => mcqTrain({ ...ctx, wrongOnly: true })],
  [/^\/exams$/, (ctx) => examSetup(ctx)],
  [/^\/progress$/, (ctx) => progress(ctx)],
  [/^\/result\/(\w+)$/, (ctx, id) => examResult({ ...ctx, id })],
  [/^\/l\/(\d+)$/, withLecture((ctx) => lectureHub(ctx))],
  [/^\/l\/(\d+)\/study(?:\/([\w-]+))?$/, withLecture((ctx, id) => study({ ...ctx, id }))],
  [/^\/l\/(\d+)\/(output|write|bugs)$/, withLecture((ctx, path) => questionList({ ...ctx, type: typeOf(path) }))],
  [/^\/l\/(\d+)\/(output|write|bugs)\/([\w-]+)$/, withLecture((ctx, path, id) => questionPage({ ...ctx, type: typeOf(path), id }))],
  [/^\/l\/(\d+)\/mcq$/, withLecture((ctx) => mcqHome(ctx))],
  [/^\/l\/(\d+)\/mcq\/train(?:\/([\w-]+))?$/, withLecture((ctx, id) => mcqTrain({ ...ctx, id }))],
  [/^\/l\/(\d+)\/mcq\/wrong$/, withLecture((ctx) => mcqTrain({ ...ctx, wrongOnly: true }))],
  [/^\/l\/(\d+)\/mcq\/test$/, withLecture((ctx) => mcqTest(ctx))],
  [/^\/l\/(\d+)\/exam$/, withLecture((ctx) => examSetup(ctx))],
];
const typeOf = (path) => (path === 'bugs' ? 'bug' : path);

function withLecture(view) {
  return (ctx, number, ...rest) => {
    const lecture = ctx.course.lecture(number);
    return lecture ? view({ ...ctx, lecture }, ...rest) : undefined;
  };
}

// replace: تحويل تلقائي لا يترك أثراً في سجل المتصفح، كي لا يعيد زر الرجوع الطالب إلى التحويل نفسه
function navigate(hash, replace = false) {
  if (location.hash === hash) render();
  else if (replace) { history.replaceState(null, '', hash); render(); } else location.hash = hash;
}

async function resolve(path, ctx) {
  let { exam } = load();
  if (exam && exam.items.some((item) => !ctx.course.byId.has(item.id))) {
    update((state) => { state.exam = null; });
    toast('تغيّر محتوى المقرر فأُلغي الامتحان الجاري', 'bad');
    exam = null;
  }
  if (exam && Date.now() >= exam.endsAt) {
    // انتهى الوقت والصفحة مغلقة: نسلّم ما حُفظ ونعرض النتيجة أياً كانت الصفحة المطلوبة
    const id = submitExam(await loadQuestions(exam.items.map((item) => item.id)), { auto: true });
    toast('انتهى وقت الامتحان، وسُلّمت إجاباتك المحفوظة');
    navigate(`#/result/${id}`, true);
    return null;
  }
  lockRunner(Boolean(exam));
  if (exam) return path === '/exam' ? examRun(ctx) : examLock(ctx);
  if (path === '/exam') { navigate('#/exams', true); return null; }
  for (const [pattern, view] of ROUTES) {
    const match = pattern.exec(path);
    if (match) return view(ctx, ...match.slice(1));
  }
  return undefined;
}

// ---------------------------------------------------------------- موضع التمرير
// الرجوع من سؤال إلى القائمة يعيد الطالب إلى مكانه فيها. الصفحات الجديدة تبدأ من الأعلى.
history.scrollRestoration = 'manual';
const scrolls = new Map();
let entryKey = null;
function trackEntry() {
  if (entryKey) scrolls.set(entryKey, window.scrollY);
  const known = history.state?.key;
  entryKey = known || `${Date.now()}-${Math.random()}`;
  if (!known) history.replaceState({ key: entryKey }, '');
  return known ? scrolls.get(known) ?? history.state.y ?? 0 : 0;
}
window.addEventListener('pagehide', () => history.replaceState({ key: entryKey, y: window.scrollY }, ''));

async function render() {
  renderId += 1;
  const id = renderId;
  const path = safeDecode(location.hash.slice(1)) || '/';
  const scrollTo = trackEntry();
  // التنظيف أولاً: يحفظ المسودات قبل أن تقرأ الصفحة الجديدة التخزين
  cleanup?.();
  cleanup = null;
  let page;
  const waiting = setTimeout(() => document.body.classList.add('loading'), 150);
  try {
    const course = await loadCourse();
    page = await resolve(path, { course, current: currentLecture(path), navigate, rerender: render });
  } catch (error) {
    console.error(error);
    page = { title: 'تعذر التحميل', el: h('section', { class: 'lock' }, h('h1', null, 'تعذر تحميل المحتوى'), h('p', null, 'تحقق من الاتصال ثم أعد المحاولة. تقدمك محفوظ.'), h('button', { class: 'btn primary', type: 'button', onclick: render }, icon('reset'), 'أعد المحاولة')) };
  }
  clearTimeout(waiting);
  if (id !== renderId) { page?.cleanup?.(); return; }   // انتقل المستخدم أثناء التحميل
  if (page === null) return;
  const found = Boolean(page);
  page ||= { title: 'صفحة غير موجودة', el: h('section', { class: 'lock' }, h('h1', null, 'هذه الصفحة غير موجودة'), h('p', null, 'ربما تغيّر الرابط، أو أن المحاضرة غير متاحة بعد.'), h('a', { class: 'btn primary', href: '#/' }, icon('home'), 'الصفحة الرئيسية')) };
  cleanup = page.cleanup;
  document.title = path === '/' ? 'SE3 Exam Lab' : `${page.title} | SE3 Exam Lab`;
  document.body.classList.remove('loading');
  document.body.classList.toggle('in-exam', Boolean(load().exam));
  document.body.classList.toggle('focus-mode', Boolean(page.focus));      // الشريط السفلي يصبح للسؤال السابق والتالي
  page.el.classList.add('page');
  main.replaceChildren(page.el);
  paintNav(found ? path : '');              // رابط خاطئ لا يغيّر وجهة أزرار التنقل
  window.scrollTo(0, scrollTo);
  if (id > 1) main.focus({ preventScroll: true });
}

function safeDecode(text) {
  try { return decodeURIComponent(text); } catch { return 'broken'; }
}

// ---------------------------------------------------------------- الترويسة والتنقل
const NAV = [
  [() => '#/', 'الرئيسية', 'home', (p) => p === '/' || /^\/l\/\d+$/.test(p)],
  [(n) => `#/l/${n}/study`, 'الدراسة', 'book', (p) => /\/study/.test(p)],
  [() => '#/practice', 'التدريب', 'pencil', (p) => /^\/(practice|mistakes|bank)/.test(p) || /^\/l\/\d+\/(output|write|bugs|mcq)/.test(p)],
  [() => '#/exams', 'الامتحان', 'exam', (p) => /exam|result/.test(p)],
  [() => '#/progress', 'تقدمي', 'chart', (p) => p === '/progress'],
];

// رابط الدراسة يتبع المحاضرة المفتوحة، أو آخر محاضرة زارها الطالب.
function currentLecture(path) {
  const inPath = /^\/l\/([1-8])(?:\/|$)/.exec(path) || /^#\/l\/([1-8])(?:\/|$)/.exec(load().last?.hash || '');
  return inPath ? inPath[1] : '1';
}

function paintNav(path) {
  document.querySelectorAll('[data-nav]').forEach((link) => {
    const [href, , , isActive] = NAV[Number(link.dataset.nav)];
    link.setAttribute('href', href(currentLecture(path)));
    const active = isActive(path);
    if (active) link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current');
  });
}

function buildChrome() {
  const links = () => NAV.map(([href, label, name], i) => h('a', { href: href('1'), dataset: { nav: i } }, icon(name), h('span', null, label)));
  const root = document.documentElement;
  const toggle = h('button', { class: 'icon-btn', type: 'button', onclick: () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('se3lab.theme', root.dataset.theme); } catch { /* يبقى الاختيار لهذه الجلسة */ }
    paintToggle();
  } });
  function paintToggle() {
    const dark = root.dataset.theme === 'dark';
    toggle.replaceChildren(icon(dark ? 'sun' : 'moon'));
    const label = dark ? 'الوضع النهاري' : 'الوضع الليلي';
    toggle.setAttribute('aria-label', label);
    toggle.title = label;
    document.querySelector('meta[name="theme-color"]').content = dark ? '#0c1424' : '#f4f7fb';
  }
  paintToggle();
  document.getElementById('header').append(h('div', { class: 'header-inner' },
    h('a', { class: 'brand', href: '#/', 'aria-label': 'SE3 Exam Lab، الصفحة الرئيسية', dir: 'ltr' }, h('span', { class: 'brand-mark', 'aria-hidden': 'true' }, 'SE', h('sup', null, '3')), h('span', { class: 'brand-name' }, 'Exam Lab')),
    h('nav', { class: 'top-nav', 'aria-label': 'التنقل الرئيسي' }, links()), toggle));
  document.getElementById('tabbar').append(...links());
}

function loadFonts() {
  // بعد أول رسم، كي لا يؤخر الخط ظهور المحتوى. عند تعذره تُستخدم خطوط النظام.
  const link = h('link', { rel: 'stylesheet', href: 'https://fonts.googleapis.com/css2?family=Alexandria:wght@500;600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap' });
  document.head.append(link);
}

buildChrome();
// رابط التجاوز لا يمكنه تغيير العنوان لأن الموجّه يعتمد عليه
document.querySelector('.skip').addEventListener('click', (event) => { event.preventDefault(); main.focus(); });
window.addEventListener('hashchange', render);
// لوحة مفاتيح الهاتف تأكل نصف الشاشة: نخفي الشريط السفلي أثناء الكتابة
const isTyping = (el) => el?.matches?.('textarea, input[type="number"]');
document.addEventListener('focusin', (event) => document.body.classList.toggle('typing', Boolean(isTyping(event.target))));
document.addEventListener('focusout', () => document.body.classList.remove('typing'));
onExternalChange((state) => {
  // بدأ امتحان أو انتهى في تبويب آخر: نطبّق القفل هنا أيضاً
  if (Boolean(state.exam) !== document.body.classList.contains('in-exam')) render();
});
document.addEventListener('visibilitychange', () => {
  const { exam } = load();
  if (!document.hidden && exam && Date.now() >= exam.endsAt && location.hash !== '#/exam') render();
});
await render();
loadFonts();
if (storageProblem.message) toast(storageProblem.message, 'bad');
