"""كود الجلسة 3 كما في ملفات الدكتور المرافقة (session03.zip)."""

from pathlib import Path

from ..helpers import merge_modules

HERE = Path(__file__).parent / "source"
NONE = ("_",)

SNIPPETS = {
    "config": {"title": "singleton.py — ConfigManager", "code": merge_modules(HERE, ["singleton.py"], NONE)},
    "notify": {"title": "factory_method.py — الإشعارات والمنشئات", "code": merge_modules(HERE, ["factory_method.py"], NONE)},
    "shapes3": {"title": "shape_factory.py — الأشكال والمصنع البسيط", "code": merge_modules(HERE, ["shape_factory.py"], NONE)},
}
