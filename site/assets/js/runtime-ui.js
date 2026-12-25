import { h, icon, callout } from './dom.js';
import { onStatus, warmUp } from './runner.js';
import { RUN_LIMIT_MS } from './config.js';

// سطر يوضح حالة محرك Python. يظهر العدّاد لأن التحميل الأول قد يطول على اتصال بطيء.
export function statusLine() {
  const el = h('span', { class: 'runtime' });
  let timer = null;
  const off = onStatus(({ status }) => {
    clearInterval(timer);
    el.className = `runtime ${status}`;
    if (status === 'loading') {
      const start = Date.now();
      const tick = () => { el.textContent = `يجري تجهيز Python، يُحمَّل مرة واحدة ثم يُحفظ في المتصفح (${Math.round((Date.now() - start) / 1000)} ث)`; };
      tick();
      timer = setInterval(tick, 1000);
    } else if (status === 'ready') el.textContent = 'Python جاهز';
    else if (status === 'failed') el.replaceChildren('تعذر تحميل Python. ', h('button', { class: 'link', type: 'button', onclick: warmUp }, 'أعد المحاولة'));
    else el.textContent = '';
  });
  return { el, stop() { off(); clearInterval(timer); } };
}

export function describeFailure(outcome) {
  if (outcome.status === 'timeout') return callout('trap', 'توقف التنفيذ بعد انتهاء المهلة', `لم ينتهِ الكود خلال ${RUN_LIMIT_MS / 1000} ثوانٍ. ابحث عن حلقة لا يتغير شرطها.`);
  if (outcome.status === 'crashed') return callout('trap', 'توقف مفسّر Python', 'غالباً بسبب استدعاء دالة لنفسها دون نهاية. أعدنا تشغيل المفسّر ويمكنك المحاولة من جديد.');
  return callout('note', 'لا يمكن تشغيل Python الآن', 'تعذر تحميل المفسّر من الإنترنت. إجابتك محفوظة. استخدم المراجعة الذاتية، أو أعد المحاولة عند توفر الاتصال.');
}

export function errorView(error, title = 'الكود لم يعمل') {
  return h('div', { class: 'output error' }, h('div', { class: 'output-title' }, title),
    h('pre', { dir: 'ltr' }, h('bdi', null, `${error.type}: ${error.message}`), error.line ? `\n(line ${error.line})` : ''));
}

export function testReport(tests, results, error) {
  const passed = results.filter((r) => r.ok).length;
  return h('section', { class: 'tests' },
    h('h3', null, `الاختبارات الناجحة: ${passed} من ${results.length}`),
    error && errorView(error),
    h('ul', null, tests.map((test, i) => h('li', { class: results[i].ok ? 'good' : 'bad' }, icon(results[i].ok ? 'check' : 'x'),
      h('div', null, h('span', null, test.name), !results[i].ok && results[i].message && !error && h('p', { class: 'test-message', dir: 'auto' }, results[i].message))))));
}
