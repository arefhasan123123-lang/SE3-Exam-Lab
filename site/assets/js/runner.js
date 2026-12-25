// واجهة تشغيل Python: تحميل كسول، طلب واحد في كل مرة، ومهلة تنفيذ توقف العامل.

import { PYODIDE_SOURCES, RUN_LIMIT_MS } from './config.js';

const listeners = new Set();
let worker = null;
let status = 'idle';        // idle | loading | ready | failed
let failure = '';
let waiters = [];
let pending = null;         // { id, resolve, timer }
let queue = Promise.resolve();
let counter = 0;
let locked = false;         // أثناء الامتحان يُمنع التشغيل
let sourceIndex = 0;        // المصدر الذي نجح أو الذي نجرّبه الآن

function setStatus(next, message = '') {
  status = next; failure = message;
  listeners.forEach((listener) => listener({ status, failure }));
  if (next === 'ready' || next === 'failed') { waiters.forEach((resolve) => resolve(next === 'ready')); waiters = []; }
}

export const runtimeStatus = () => ({ status, failure });
export function onStatus(listener) { listeners.add(listener); listener({ status, failure }); return () => listeners.delete(listener); }
export function lockRunner(value) { locked = value; }

function spawn() {
  worker?.terminate();
  setStatus('loading');
  worker = new Worker(new URL('./pyworker.js', import.meta.url));
  worker.onmessage = ({ data }) => {
    if (data.type === 'ready') setStatus('ready');
    else if (data.type === 'failed') bootFailed(data.message);
    else if (pending && data.id === pending.id) {
      if (data.type === 'started') {
        pending.timer = setTimeout(() => { finish({ status: 'timeout' }); spawn(); }, RUN_LIMIT_MS);
      } else if (data.type === 'result') finish({ status: 'ok', data: data.result });
      else if (data.type === 'crashed') { finish({ status: 'crashed', message: data.message }); spawn(); }
    }
  };
  worker.onerror = (event) => {
    event.preventDefault?.();
    if (status === 'loading') bootFailed(event.message || 'worker error');
    else { finish({ status: 'crashed', message: event.message }); spawn(); }
  };
  worker.postMessage({ type: 'init', source: new URL(PYODIDE_SOURCES[sourceIndex], document.baseURI).href, harnessUrl: new URL('../py/harness.py', import.meta.url).href });
}

// كل مصدر يبدأ في عامل نظيف: محاولة فاشلة تترك حالة جزئية تُفسد المحاولة التالية.
function bootFailed(message) {
  if (sourceIndex + 1 < PYODIDE_SOURCES.length) { sourceIndex += 1; spawn(); return; }
  sourceIndex = 0;
  dispose();
  setStatus('failed', message);
}

function dispose() { worker?.terminate(); worker = null; }

function finish(outcome) {
  if (!pending) return;
  clearTimeout(pending.timer);
  const { resolve } = pending;
  pending = null;
  resolve(outcome);
}

export function warmUp() {
  if (!locked && (status === 'idle' || status === 'failed')) spawn();
}

function whenReady() {
  if (status === 'ready') return Promise.resolve(true);
  const promise = new Promise((resolve) => waiters.push(resolve));
  if (status !== 'loading') spawn();
  return promise;
}

// النتيجة: {status:'ok',data} | {status:'timeout'} | {status:'crashed'} | {status:'unavailable'}
export function execute(request) {
  if (locked) return Promise.resolve({ status: 'unavailable', message: 'التشغيل متوقف أثناء الامتحان' });
  const job = queue.then(async () => {
    if (!(await whenReady())) return { status: 'unavailable', message: failure };
    return new Promise((resolve) => {
      counter += 1;
      pending = { id: counter, resolve, timer: null };
      worker.postMessage({ type: 'request', id: counter, payload: JSON.stringify(request) });
    });
  });
  queue = job.catch(() => {});
  return job;
}

export const runCode = (code, prelude = '') => execute({ kind: 'run', code, prelude });
export const gradeCode = (code, question, prelude = '') => execute({ kind: 'grade', code, prelude, tests: question.tests.map(({ name, code: test }) => ({ name, code: test })) });
