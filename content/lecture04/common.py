"""كود الجلسة 4 كما في ملفات الدكتور المرافقة (session04.zip)."""

from pathlib import Path

from ..helpers import merge_modules

HERE = Path(__file__).parent / "source"
NONE = ("_",)

SNIPPETS = {
    "families": {"title": "abstract_factory.py — عائلتا الأشكال", "code": merge_modules(HERE, ["abstract_factory.py"], NONE)},
    "prototype": {"title": "prototype.py — النموذج والسجل", "code": merge_modules(HERE, ["prototype.py"], NONE)},
}
