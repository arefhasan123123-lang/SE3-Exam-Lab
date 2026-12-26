"""كود الجلسة 6 كما في ملفات الدكتور المرافقة (session06.zip).

الملف الأصلي واحد يضم مثالين منفصلين، فقسمناه عند عنواني المثالين كي لا يقرأ الطالب ما لا يحتاجه السؤال.
"""

import re
from pathlib import Path

from ..helpers import merge_modules

whole = merge_modules(Path(__file__).parent / "source", ["decorator.py"], ("_",))
header, notifiers, sources = re.split(r"# -{75}\n# Example [^\n]*\n# -{75}\n", whole)

SNIPPETS = {
    "notifier": {"title": "decorator.py — المرسل وأغلفة القنوات", "code": header.replace("import base64\nimport zlib\n", "") + notifiers.rstrip("\n") + "\n"},
    "source": {"title": "decorator.py — مصدر البيانات والضغط والتشفير", "code": header + sources.rstrip("\n") + "\n"},
}
