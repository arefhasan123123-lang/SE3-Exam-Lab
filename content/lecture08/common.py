"""كود المشروع الختامي FoodExpress كما في ملفات الدكتور المرافقة (session08.zip).

المشروع موزع على تسعة ملفات تستورد بعضها. نجمعها في مقاطع بحسب ما يحتاجه السؤال، ولا نحذف إلا سطور الاستيراد المحلية.
"""

from pathlib import Path

from ..helpers import merge_modules

HERE = Path(__file__).parent / "source"
LOCAL = ("config", "domain", "states", "pricing", "payments", "notifications", "templates", "repository", "service")
CYCLE_NOTE = "        # Local import avoids a module-level cycle: states.py imports domain.\n"


def merged(*names):
    return merge_modules(HERE, [f"{name}.py" for name in names], LOCAL).replace(CYCLE_NOTE, "")


ITEMS = merged("domain").split("\n\nclass OrderStatus(Enum):")[0].rstrip("\n") + "\n"
ITEMS = ITEMS.replace("from dataclasses import dataclass, field\nfrom enum import Enum\nfrom typing import Any, Protocol", "from dataclasses import dataclass\nfrom typing import Protocol")

SNIPPETS = {
    "items": {"title": "domain.py — العناصر والوجبات", "code": ITEMS},
    "order": {"title": "domain + states — الطلب وحالاته", "code": merged("domain", "states")},
    "pricing": {"title": "pricing.py — أغلفة التسعير", "code": merged("pricing")},
    "payments": {"title": "payments.py — المصنع والوكيل", "code": merged("payments")},
    "notifications": {"title": "notifications.py — قنوات الإشعار", "code": merged("notifications")},
    "templates": {"title": "domain + templates — القوالب والسجل", "code": ITEMS + "\n\n" + merged("templates").replace("from __future__ import annotations\n", "").strip("\n") + "\n"},
    "app": {"title": "المشروع كاملاً: تسعة ملفات مدمجة", "code": merged(*LOCAL)},
}
