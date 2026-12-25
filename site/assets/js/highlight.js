// ملوّن صياغة Python صغير. يعيد قائمة أسطر، وكل سطر قائمة [نوع، نص].

const KEYWORDS = new Set('False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield'.split(' '));
const BUILTINS = new Set('abs all any bool dict enumerate float frozenset getattr globals hasattr hash id input int isinstance issubclass iter len list map max min next object print property range repr reversed round set setattr sorted staticmethod classmethod str sum super tuple type vars zip NotImplemented Exception BaseException ValueError TypeError KeyError IndexError AttributeError LookupError RuntimeError NotImplementedError NameError'.split(' '));

const STRING_START = /([rRbBuUfF]{0,2})("""|'''|"|')/y;
const NUMBER = /(?:0[xXbBoO][\da-fA-F_]+|(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?)/y;
const NAME = /[\p{L}_][\p{L}\p{N}_]*/yu;
const OPERATOR = /(?:->|:=|\*\*=?|\/\/=?|[<>=!]=|<<|>>|[-+*/%&|^~<>=@])/y;

function matchAt(regex, code, position) {
  regex.lastIndex = position;
  return regex.exec(code);
}

function readString(code, start, prefix, quote) {
  const raw = /r/i.test(prefix);
  let i = start + prefix.length + quote.length;
  while (i < code.length) {
    if (code[i] === '\\') { i += 2; continue; }
    if (quote.length === 1 && code[i] === '\n') return i;       // نص غير مغلق أثناء الكتابة
    if (code.startsWith(quote, i)) return i + quote.length;
    i += 1;
  }
  return raw ? code.length : Math.min(i, code.length);
}

function pushFString(text, push) {
  let i = 0; let buffer = '';
  const flush = () => { if (buffer) push('str', buffer); buffer = ''; };
  while (i < text.length) {
    if (text.startsWith('{{', i) || text.startsWith('}}', i)) { buffer += text.slice(i, i + 2); i += 2; continue; }
    if (text[i] !== '{') { buffer += text[i]; i += 1; continue; }
    let depth = 0; let end = i; let format = -1;
    for (; end < text.length; end += 1) {
      const c = text[end];
      if ('([{'.includes(c)) depth += 1;
      else if (')]}'.includes(c)) { depth -= 1; if (depth === 0) break; }
      else if ((c === ':' || (c === '!' && text[end + 1] !== '=')) && depth === 1 && format < 0) format = end;
    }
    if (end >= text.length) { buffer += text.slice(i); break; }
    flush();
    push('op', '{');
    tokenize(text.slice(i + 1, format < 0 ? end : format)).forEach(([kind, value]) => push(kind, value));
    if (format >= 0) push('num', text.slice(format, end));
    push('op', '}');
    i = end + 1;
  }
  flush();
}

export function tokenize(code) {
  const tokens = [];
  const push = (kind, text) => { if (text) tokens.push([kind, text]); };
  let i = 0; let previous = '';
  while (i < code.length) {
    const c = code[i];
    if (c === '#') {
      let end = code.indexOf('\n', i); if (end < 0) end = code.length;
      push('com', code.slice(i, end)); i = end; continue;
    }
    let m = matchAt(STRING_START, code, i);
    if (m) {
      const end = readString(code, i, m[1], m[2]);
      const text = code.slice(i, end);
      if (/f/i.test(m[1])) pushFString(text, push); else push('str', text);
      i = end; previous = ''; continue;
    }
    m = matchAt(NAME, code, i);
    if (m) {
      const word = m[0];
      let kind = '';
      if (previous === 'def' || previous === 'class') kind = previous === 'def' ? 'fn' : 'cls';
      else if (KEYWORDS.has(word)) kind = 'kw';
      else if (word === 'self' || word === 'cls') kind = 'self';
      else if (code[i - 1] !== '.' && BUILTINS.has(word)) kind = 'bi';
      else if (/^[A-Z][A-Z\d_]+$/.test(word)) kind = 'const';
      else if (/^[A-Z]/.test(word)) kind = 'cls';
      else if (code[i + word.length] === '(') kind = 'call';
      push(kind, word); previous = word; i += word.length; continue;
    }
    m = matchAt(NUMBER, code, i);
    if (m && m[0]) { push('num', m[0]); i += m[0].length; previous = ''; continue; }
    if (c === '@' && /(^|\n)[ \t]*$/.test(code.slice(Math.max(0, i - 80), i))) {
      const end = /^@[\w.]+/.exec(code.slice(i, i + 80));
      if (end) { push('dec', end[0]); i += end[0].length; continue; }
    }
    m = matchAt(OPERATOR, code, i);
    if (m) { push('op', m[0]); i += m[0].length; previous = ''; continue; }
    push('', c); if (!/\s/.test(c)) previous = ''; i += 1;
  }
  return tokens;
}

export function highlightLines(code) {
  const lines = [[]];
  for (const [kind, text] of tokenize(code)) {
    text.split('\n').forEach((part, index) => {
      if (index) lines.push([]);
      if (part) lines[lines.length - 1].push([kind, part]);
    });
  }
  return lines;
}

export function paint(target, code) {
  const fragment = document.createDocumentFragment();
  highlightLines(code).forEach((tokens, index) => {
    if (index) fragment.append('\n');
    for (const [kind, text] of tokens) {
      if (!kind) { fragment.append(text); continue; }
      const span = document.createElement('span');
      span.className = `t-${kind}`; span.textContent = text;
      fragment.append(span);
    }
  });
  target.replaceChildren(fragment);
}
