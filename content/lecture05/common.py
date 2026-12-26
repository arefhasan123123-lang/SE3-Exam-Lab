"""كود الجلسة 5 كما في ملفات الدكتور المرافقة (session05.zip)."""

from pathlib import Path

from ..helpers import merge_modules

HERE = Path(__file__).parent / "source"
NONE = ("_",)

SNIPPETS = {
    "proxy": {"title": "proxy.py — الوكلاء والكائنات الحقيقية", "code": merge_modules(HERE, ["proxy.py"], NONE)},
    "composite": {"title": "composite.py — شجرة الملفات", "code": merge_modules(HERE, ["composite.py"], NONE)},
}
