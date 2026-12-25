// يعمل داخل Web Worker معزول: لا وصول إلى الصفحة، ويمكن إيقافه فوراً عند حلقة لا نهائية.
/* global loadPyodide */
const send = self.postMessage.bind(self);
let handle = null;

self.onmessage = async ({ data }) => {
  if (data.type === 'init') {
    try {
      handle = await boot(data.source, data.harnessUrl);
      send({ type: 'ready' });
    } catch (error) {
      send({ type: 'failed', message: String(error && error.message ? error.message : error) });
    }
    return;
  }
  if (data.type === 'request') {
    send({ type: 'started', id: data.id });
    try {
      send({ type: 'result', id: data.id, result: JSON.parse(handle(data.payload)) });
    } catch (error) {
      // انهيار المفسّر نفسه (مثل تجاوز عمق المكدس): نبلغ الصفحة كي تنشئ عاملاً جديداً
      send({ type: 'crashed', id: data.id, message: String(error && error.message ? error.message : error) });
    }
  }
};

async function boot(source, harnessUrl) {
  const harness = await (await fetch(harnessUrl)).text();
  importScripts(`${source}pyodide.js`);
  const pyodide = await loadPyodide({ indexURL: source });
  pyodide.runPython(harness);
  const entry = pyodide.globals.get('handle');
  lockDown(pyodide);
  return entry;
}

// كود الطالب لا يحتاج الشبكة ولا JavaScript. نغلقهما كي لا يستطيع كودٌ منسوخ من مكان ما
// إرسال أي شيء أو تزوير نتيجة التصحيح.
function lockDown(pyodide) {
  pyodide.runPython(`
import sys as _sys
for _name in [n for n in _sys.modules if n.split(".")[0] in ("js", "pyodide_js", "pyodide", "_pyodide", "_pyodide_core")]:
    _sys.modules[_name] = None
for _name in ("js", "pyodide_js", "pyodide", "_pyodide", "_pyodide_core"):
    _sys.modules[_name] = None
_sys.meta_path[:] = [f for f in _sys.meta_path if "JsFinder" not in type(f).__name__]
del _sys, _name
`);
  for (const name of ['fetch', 'XMLHttpRequest', 'WebSocket', 'EventSource', 'importScripts', 'postMessage', 'indexedDB', 'caches']) {
    try { Object.defineProperty(self, name, { value: undefined, configurable: false, writable: false }); } catch { /* غير قابل للتعديل */ }
  }
}
