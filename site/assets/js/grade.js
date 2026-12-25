// قواعد التصحيح. كل دالة هنا حتمية: المدخل نفسه يعطي العلامة نفسها.

// لوحات مفاتيح الهواتف قد تكتب أرقاماً عربية أو علامات تنصيص منحنية، فنوحّدها.
export function normalizeOutput(text) {
  return text
    .replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x660))
    .replace(/[۰-۹]/g, (d) => String(d.charCodeAt(0) - 0x6f0))
    .replace(/[‘’‚]/g, "'").replace(/[“”„]/g, '"').replace(/[‐‑–−]/g, '-').replace(/٫/g, '.')
    .replace(/[\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g, '')
    .replace(/\r\n?/g, '\n').split('\n').map((line) => line.replace(/\s+$/, '')).join('\n').replace(/\n+$/, '').replace(/^\n+/, '');
}

const squash = (line) => line.replace(/\s+/g, '');

// على الورق لا يُحاسب الطالب على مسافة زائدة، لكن 16 و 16.0 مختلفان، و true ليست True.
export function gradeOutput(answer, expected) {
  const given = normalizeOutput(answer).split('\n');
  const wanted = expected.split('\n');
  const blank = normalizeOutput(answer) === '';
  const rows = [];
  const count = Math.max(blank ? 0 : given.length, wanted.length);
  for (let i = 0; i < count; i += 1) {
    const mine = blank ? undefined : given[i];
    const right = wanted[i];
    const ok = mine !== undefined && right !== undefined && squash(mine) === squash(right);
    rows.push({ mine, right, ok, hint: ok ? (mine.trim() !== right.trim() ? 'انتبه إلى المسافات' : '') : hintFor(mine, right) });
  }
  const correct = rows.filter((row) => row.ok).length;
  return { ok: correct === count, blank, rows, fraction: correct / count };
}

function hintFor(mine, right) {
  if (right === undefined) return 'سطر زائد لا يطبعه الكود';
  if (mine === undefined) return 'سطر ناقص';
  if (squash(mine).toLowerCase() === squash(right).toLowerCase()) return 'الفرق في حالة الأحرف';
  const numbers = (text) => text.match(/-?\d+(?:\.\d+)?/g)?.map(Number).join('|');
  if (/\d/.test(right) && numbers(mine) === numbers(right) && mine.replace(/[\d.]/g, '') === right.replace(/[\d.]/g, '')) return 'القيمة صحيحة لكن شكل العدد مختلف';
  return '';
}

// علامة الكود: نسبة الاختبارات الجديدة الناجحة.
// guard = اختبار ينجح فيه الكود الأولي أصلاً: لا يمنح علامة، وكسره يخصم حصة اختبار.
// gate  = شرط أساسي: فشله يعني أن بقية النتائج بلا معنى.
export function scoreTests(tests, results) {
  const core = tests.filter((t) => !t.guard).length;
  let earned = 0; let broken = 0; let gated = false;
  tests.forEach((test, i) => {
    const { ok } = results[i];
    if (test.gate && !ok) gated = true;
    else if (test.guard) broken += ok ? 0 : 1;
    else earned += ok ? 1 : 0;
  });
  const allPassed = results.length > 0 && results.every((r) => r.ok);
  return { ok: allPassed, fraction: gated ? 0 : Math.max(0, earned - broken) / core };
}

export const BUG_LOCATION_SHARE = 0.3;

export function gradeLocation(picked, question) {
  return picked.some((line) => question.acceptLines.includes(line));
}

export const roundMark = (value) => Math.round(value * 2) / 2;   // أقرب نصف علامة

export const sameCode = (a, b) => a.replace(/\s+$/gm, '').trim() === b.replace(/\s+$/gm, '').trim();
