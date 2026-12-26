"""مطابقة الأسئلة الرسمية المئة مع ملف بنك الدكتور.

    python tools/check_bank.py software-engineering-3-mcq-bank.pdf

يحتاج الأمر pdftotext، والملف الأصلي غير مرفوع إلى المستودع. لذلك يعمل هذا الفحص محلياً فقط، لا في GitHub Actions.

لكل سؤال يفحص:
  * وجوده مرة واحدة، في المحاضرة الصحيحة، وبأربعة خيارات،
  * ترتيب الخيارات أ ب ج د حيث يسمح النص المستخرج بذلك،
  * حرف الجواب مقابل جدول المفتاح في نهاية الملف،
  * كل مقطع عربي ولاتيني من نص السؤال وخياراته: هل هو موجود في نص الملف؟
  * كل سطر من الكود المرافق.
النص المستخرج من PDF عربي يحوي فراغات زائدة وعلامات اتجاه، لذلك تُحذف الفراغات قبل المقارنة.
"""

from __future__ import annotations

import importlib
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

SESSIONS = {1: range(1, 11), 2: range(11, 21), 3: range(21, 37), 4: range(37, 53), 5: range(53, 69), 6: range(69, 85), 7: range(85, 101)}
LETTERS = {"أ": 0, "ب": 1, "ج": 2, "د": 3}
ARABIC = re.compile(r"[ء-ي]+(?:\s+[ء-ي]+)*")
OPTION = {letter: re.compile(rf"(?<![ء-ي]){letter}\s*[()](?=\s|$|[ء-يA-Za-z0-9(])|[()]\s*{letter}(?=\s*$|\s{{2,}})") for letter in LETTERS}
LATIN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?")


def clean(text: str) -> str:
    """يحذف علامات الاتجاه والتشكيل ويوحّد أشكال الحروف."""
    text = unicodedata.normalize("NFKC", text)
    return "".join(ch for ch in text if unicodedata.category(ch) not in ("Cf", "Mn") and ch != "ـ")


def squash(text: str) -> str:
    return re.sub(r"\s+", "", text)


def read_pdf(path: str) -> str:
    if path.endswith(".txt"):
        return Path(path).read_text(encoding="utf-8")
    result = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", path, "-"], capture_output=True, check=True)
    return result.stdout.decode("utf-8")


def split_questions(body: str) -> dict[int, str]:
    """يقطع النص عند أرقام الأسئلة المتتالية.

    اتجاه السطر يغيّر مكان النقطة: قد تسبق الرقم أو تليه، وقد يقع الرقم وسط سطر فيه كود.
    لذلك يُختار لكل رقم أول سطر مناسب بعد أربعة خيارات السؤال السابق.
    """
    lines = body.splitlines()
    starts: dict[int, int] = {}
    row = 0
    for number in range(1, 101):
        pattern = re.compile(rf"(?<![\d.\-])\.\s*{number}(?![\d.\-])|(?<![\d.\-]){number}\s*\.(?![\d\-])")
        found = next((index for index in range(row, len(lines)) if pattern.search(lines[index])), None)
        if found is None:
            continue
        starts[number] = found
        # تخطّي خيارات هذا السؤال: لا يبدأ التالي قبل ظهور الحرف د
        row = next((index for index in range(found + 1, len(lines)) if OPTION["د"].search(lines[index])), found) + 1
    blocks = {}
    order = sorted(starts)
    for place, number in enumerate(order):
        begin = starts[number]
        # السؤال الطويل قد يبدأ قبل السطر الذي وقع فيه رقمه
        previous = starts[order[place - 1]] if place else 0
        options_end = max((index for index in range(previous, begin) if OPTION["د"].search(lines[index]) or OPTION["ج"].search(lines[index])), default=previous)
        end = starts[order[place + 1]] if place + 1 < len(order) else len(lines)
        blocks[number] = "\n".join(lines[min(begin, options_end + 1):end])
    return blocks


def option_order(block: str, options: list[str]) -> list[list[int]]:
    """يعيد لكل خيار مواضعه الممكنة في الملف. القائمة الفارغة تعني أن السطر المكسور منع العزل."""
    pieces: dict[str, list[str]] = {letter: [] for letter in LETTERS}
    for line in block.splitlines():
        marks = sorted((match.start(), match.end(), letter, match.group()) for letter, pattern in OPTION.items() for match in pattern.finditer(line))
        for place, (begin, end, letter, mark) in enumerate(marks):
            if mark.strip()[0] == letter:  # الحرف ثم القوس: النص بعده
                stop = marks[place + 1][0] if place + 1 < len(marks) else len(line)
                pieces[letter].append(line[end:stop])
            else:  # القوس ثم الحرف: النص قبله
                begin_text = marks[place - 1][1] if place else 0
                pieces[letter].append(line[begin_text:begin])
    result = []
    for option in options:
        words = [squash(word) for word in re.findall(r"[ء-ي]+|[A-Za-z0-9]+", clean(option))]
        places = [LETTERS[letter] for letter, texts in pieces.items() if any(all(word in squash(text) for word in words) for text in texts)]
        result.append(places)
    return result


def key_letters(key: str) -> dict[int, str]:
    """يقرأ جدول المفتاح: رقم الجلسة والحرف ورقم السؤال في السطر نفسه، بأي ترتيب.

    الحرف كلمة من حرف واحد عند طرف السطر، أو ملتصقة برقم الجلسة بعد حذف علامات الاتجاه.
    """
    found: dict[int, str] = {}
    lines = [line.strip() for line in key.splitlines()]
    position = 0
    for session, numbers in SESSIONS.items():
        for expected in numbers:
            for index in range(position, len(lines)):
                line = lines[index]
                edges = {f"{expected} {session}", f"{session} {expected}"}
                digits = re.findall(r"(?<![\d.\-,])\d+(?![\d.\-,])", line)
                near_edge = {" ".join(digits[:2]), " ".join(digits[-2:]), " ".join([*digits[:1], *digits[-1:]])}
                letter = re.match(r"(?:\d+\s*){0,2}([أبجد])(?=\s)", line) or re.search(r"\s([أبجد])\s*(?:\d+\s*){0,2}$", line)
                if letter and edges & near_edge:
                    found[expected] = letter.group(1)
                    position = index + 1
                    break
    return found


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    text = clean(read_pdf(sys.argv[1]))
    # صفحة المفتاح تبدأ بسطر ليس فيه إلا «مفتاح الإجابات»
    lines = text.splitlines(keepends=True)
    row = max(index for index, line in enumerate(lines) if squash(line) == "مفتاحالإجابات")
    split = sum(len(line) for line in lines[:row])
    body, key = text[:split], text[split:]
    blocks, letters = split_questions(body), key_letters(key)
    whole = squash(body)
    problems, checked = [], dict(arabic=0, latin=0, code=0, answers=0, order=0)
    seen: dict[int, int] = {}

    for lecture, numbers in SESSIONS.items():
        items = importlib.import_module(f"content.lecture{lecture:02d}").LECTURE["mcq"]
        official = [item for item in items if item.get("official", True)]
        if [item["number"] for item in official] != list(numbers):
            problems.append(f"المحاضرة {lecture}: أرقام الأسئلة لا تطابق {numbers}")
        for item in official:
            number = item["number"]
            seen[number] = seen.get(number, 0) + 1
            if len(item["options"]) != 4:
                problems.append(f"{number}: عدد الخيارات {len(item['options'])}")
            if number not in blocks:
                problems.append(f"{number}: لم يُعزل نص السؤال آلياً")
            block = squash(blocks.get(number, "")) or whole
            for index, places in enumerate(option_order(blocks.get(number, ""), item["options"])):
                if places and index not in places:
                    problems.append(f"{number}: ترتيب الخيار {index + 1} مختلف: {item['options'][index]}")
                checked["order"] += bool(places)
            if number in letters:
                checked["answers"] += 1
                if LETTERS[letters[number]] != item["answer"]:
                    problems.append(f"{number}: الجواب {item['answer']} والمفتاح {letters[number]}")
            else:
                problems.append(f"{number}: لم يُقرأ حرف المفتاح آلياً")
            written = clean(" ⁞ ".join([item["text"], *item["options"]]))
            for segment in ARABIC.findall(written):
                checked["arabic"] += 1
                if squash(segment) not in block:
                    # السطر المكسور يفصل المقطع: تُفحص كلماته منفردة
                    missing = [word for word in segment.split() if squash(word) not in block]
                    if missing:
                        problems.append(f"{number}: نص غير موجود في الملف: {' '.join(missing)}")
            for token in LATIN.findall(written):
                checked["latin"] += 1
                # الشرطات السفلية الطرفية تنفصل عن الاسم عند استخراج النص
                if token.strip("_") not in block:
                    problems.append(f"{number}: رمز غير موجود في الملف: {token}")
            for line in (item.get("code") or "").splitlines():
                tokens = LATIN.findall(clean(line))
                if tokens:
                    checked["code"] += 1
                    missing = [token for token in tokens if token not in block]
                    if missing:
                        problems.append(f"{number}: سطر كود مختلف: {line.strip()} ← {missing}")
    if sorted(seen) != list(range(1, 101)) or any(count != 1 for count in seen.values()):
        problems.append("الأسئلة ليست من 1 إلى 100 مرة واحدة لكل منها")

    print(f"الأسئلة {len(seen)}، الأجوبة المقارنة {checked['answers']}، مقاطع عربية {checked['arabic']}، رموز {checked['latin']}، أسطر كود {checked['code']}، خيارات تأكد ترتيبها {checked['order']} من {4 * len(seen)}")
    for problem in problems:
        print("  ✗", problem)
    print("مطابقة كاملة" if not problems else f"{len(problems)} ملاحظة")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
