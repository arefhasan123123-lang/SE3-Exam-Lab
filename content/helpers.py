"""أدوات مشتركة لكتابة محتوى المحاضرات. لا تحوي محتوى دراسياً."""

import re
from pathlib import Path


def p(text): return dict(type="p", text=text)
def h(text): return dict(type="h", text=text)
def bullets(*items): return dict(type="list", items=list(items))
def callout(kind, text, title=None): return dict(type="callout", kind=kind, text=text, title=title)
def table(head, *rows): return dict(type="table", head=list(head), rows=[list(r) for r in rows])
def practice(*ids): return dict(type="practice", ids=list(ids))
def analogy(title, text, *pairs): return dict(type="analogy", title=title, text=text, pairs=[list(x) for x in pairs])


def code(title, source_code, *, prelude="", note=None, source=None, fails=False):
    return dict(type="code", title=title, code=source_code, prelude=prelude, note=note, source=source, fails=fails)


def trace(title, source_code, *steps):
    """كل خطوة: (العلامة، رقم المرور على السطر، [تعابير تُراقَب]، الشرح)."""
    return dict(type="trace", title=title, code=source_code,
                steps=[dict(at=at, hit=hit, watch=watch, text=text) for at, hit, watch, text in steps])


def whatif(title, *items):
    """كل بند: (التغيير، الكود، الشرح) أو (التغيير، الكود، الشرح، prelude)."""
    return dict(type="whatif", title=title,
                items=[dict(change=i[0], code=i[1], text=i[2], prelude=i[3] if len(i) > 3 else "") for i in items])


def erratum(title, page, text, original, corrected, why, *, prelude="", note=False):
    return dict(type="erratum", title=title, page=page, text=text, original=original, corrected=corrected,
                why=why, prelude=prelude, kind="note" if note else None)


def check(question, options, answer, feedback):
    return dict(type="check", question=question, options=options, answer=answer, feedback=feedback)


def section(id, title, minutes, topics, goal, *blocks):
    return dict(id=id, title=title, minutes=minutes, topics=topics, goal=goal, blocks=list(blocks))


def step(at, text, prints=()):
    return dict(at=at.split() if isinstance(at, str) else list(at), text=text, prints=prints if isinstance(prints, str) else list(prints))


def t(name, source_code, gate=False):
    return dict(name=name, code=source_code, gate=gate)


def merge_modules(folder, names, local):
    """يدمج ملفات كود الدكتور في موديول واحد: يحذف استيراد الوحدات المحلية وقسم __main__ فقط."""
    parts = ["from __future__ import annotations\n"]
    local_import = re.compile(rf"^[ \t]*from (?:{'|'.join(local)}) import (?:\([^)]*\)|[^\n]*)\n", re.M)
    for name in names:
        text = (Path(folder) / name).read_text(encoding="utf-8")
        text = text.split('\nif __name__ == "__main__":')[0]
        text = re.sub(r"^from __future__[^\n]*\n", "", text, flags=re.M)
        text = local_import.sub("", text)
        text = re.sub(r'\A"""Session.*?"""\n', "", text, flags=re.S)
        parts.append(text.strip("\n") + "\n")
    return re.sub(r"\n{4,}", "\n\n\n", "\n\n".join(parts))
