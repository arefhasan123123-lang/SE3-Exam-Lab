"""كود الجلسة 7 كما في ملفات الدكتور المرافقة (session07.zip)، مقسوماً عند عنواني المثالين."""

import re
from pathlib import Path

from ..helpers import merge_modules

whole = merge_modules(Path(__file__).parent / "source", ["state.py"], ("_",))
header, document, player = re.split(r"# -{75}\n# Example [^\n]*\n# -{75}\n", whole)

SNIPPETS = {
    "document": {"title": "state.py — المستند وحالاته", "code": header + document.rstrip("\n") + "\n"},
    "player": {"title": "state.py — مشغّل الصوت وحالاته", "code": header.replace("ABC, abstractmethod", "ABC") + player.rstrip("\n") + "\n"},
}
