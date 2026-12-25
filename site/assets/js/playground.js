import { h, icon } from './dom.js';
import { createEditor } from './editor.js';
import { outputView } from './codeview.js';
import { runCode, warmUp } from './runner.js';
import { statusLine, describeFailure, errorView } from './runtime-ui.js';

// نافذة تجربة حرة داخل الدرس. لا علاقة لها بالعلامات.
export function openPlayground({ code, prelude = '' }) {
  warmUp();
  const editor = createEditor({ value: code, label: 'كود التجربة' });
  const result = h('div', { 'aria-live': 'polite' });
  const status = statusLine();
  const run = h('button', { class: 'btn primary', type: 'button', onclick: async () => {
    run.disabled = true;
    result.replaceChildren(h('p', { class: 'muted' }, 'يجري التنفيذ...'));
    const outcome = await runCode(editor.value, prelude);
    run.disabled = false;
    if (outcome.status !== 'ok') { result.replaceChildren(describeFailure(outcome)); return; }
    const { stdout, error } = outcome.data;
    result.replaceChildren(outputView(stdout.replace(/\n$/, '')), error ? errorView(error, 'توقف البرنامج باستثناء') : '');
  } }, icon('play'), 'شغّل');
  const dialog = h('dialog', { class: 'dialog wide', 'aria-label': 'تجربة الكود' },
    h('div', { class: 'dialog-top' }, h('h2', null, 'عدّل وجرّب'), h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'إغلاق', onclick: () => dialog.close() }, icon('x'))),
    prelude && h('p', { class: 'muted' }, 'أصناف المحاضرة محمّلة مسبقاً ويمكنك استخدامها مباشرة.'),
    editor.el, h('div', { class: 'row' }, run, status.el), result);
  const close = () => dialog.close();
  dialog.addEventListener('close', () => { status.stop(); window.removeEventListener('hashchange', close); dialog.remove(); });
  window.addEventListener('hashchange', close);
  document.body.append(dialog);
  dialog.showModal();
  editor.value = code;   // إعادة القياس بعد ظهور النافذة
}
