"""يتحقق من المحتوى الدراسي بتنفيذه فعلياً، ثم يولّد ملفات JSON التي يقرؤها الموقع.

    python tools/build.py            تحقق ثم كتابة site/data
    python tools/build.py --check    تحقق فقط، ويفشل إذا كانت ملفات site/data قديمة

لا يُكتب أي خرج أو نتيجة يدوياً في المحتوى: كل خرج يراه الطالب ناتج عن هذا الملف.
"""

from __future__ import annotations

import difflib
import hashlib
import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = SITE / "data"
sys.path[:0] = [str(ROOT), str(SITE / "assets" / "py")]
sys.dont_write_bytecode = True

import harness  # noqa: E402

MARK = re.compile(r"[ \t]*#@(\w+)[ \t]*$")
BUG_MARK = re.compile(r"[ \t]*#([!~])[ \t]*$")
PLACEHOLDER = re.compile(r"<<(\w+)>>")

problems: list[str] = []
counts = {"programs": 0, "tests": 0}


def fail(where: str, message: str) -> None:
    problems.append(f"{where}: {message}")


def run(code: str, prelude: str = "") -> dict:
    counts["programs"] += 1
    return harness.run_code(code, prelude)


def grade(code: str, tests: list, prelude: str = "") -> dict:
    counts["tests"] += len(tests)
    return harness.grade(code, tests, prelude)


def shown_output(result: dict) -> str:
    """الخرج كما يراه الطالب: الاستثناء غير المعالج يظهر في سطر أخير."""
    text = result["stdout"].rstrip("\n")
    if result["error"]:
        line = f"{result['error']['type']}: {result['error']['message']}"
        text = f"{text}\n{line}" if text else line
    return text


def strip_marks(code: str, where: str) -> tuple[str, dict[str, int]]:
    marks: dict[str, int] = {}
    lines = []
    for number, line in enumerate(code.rstrip("\n").split("\n"), 1):
        match = MARK.search(line)
        if match:
            if match[1] in marks:
                fail(where, f"العلامة @{match[1]} مكررة")
            marks[match[1]] = number
            line = line[: match.start()]
        lines.append(line)
    return "\n".join(lines), marks


def fill(text: str, values: dict, where: str) -> str:
    def replace(match):
        if match[1] not in values:
            fail(where, f"قيمة غير معرّفة <<{match[1]}>>")
            return match[0]
        return str(values[match[1]])

    return PLACEHOLDER.sub(replace, text)


def check_inline(node, where: str) -> None:
    """علامات `الكود` يجب أن تكون زوجية في كل نص يُعرض."""
    if isinstance(node, str):
        if node.count("`") % 2 or node.count("**") % 2 and "`" not in node:
            fail(where, f"علامات تنسيق غير مغلقة: {node[:60]}")
        if "<<" in node and PLACEHOLDER.search(node):
            fail(where, f"قيمة لم تُستبدل: {node[:60]}")
    elif isinstance(node, dict):
        for key, value in node.items():
            if key not in CODE_KEYS:
                check_inline(value, where)
    elif isinstance(node, list):
        for item in node:
            check_inline(item, where)


def check_comments(node, where: str) -> None:
    """تعليق يخلط العربية واللاتينية تنقلب كلماته داخل كود LTR، فنمنعه من المصدر."""
    if isinstance(node, str):
        for line in node.split("\n"):
            comment = line.partition("#")[2]
            if re.search("[\u0600-\u06ff]", comment) and re.search("[A-Za-z]", comment) and "\"" not in comment:
                fail(where, f"تعليق يخلط العربية واللاتينية: {line.strip()}")
    elif isinstance(node, dict):
        for key, value in node.items():
            if not isinstance(value, str) or key in CODE_KEYS:
                check_comments(value, where)
    elif isinstance(node, list):
        for item in node:
            if not isinstance(item, str):
                check_comments(item, where)


CODE_KEYS = {"demo", "code", "starter", "solution", "fixed", "buggy", "expected", "output", "original", "corrected", "tests", "vars", "originalOutput", "correctedOutput"}


# --------------------------------------------------------------------- outputs
def build_output(question: dict, snippets: dict) -> dict:
    where = question["id"]
    prelude = snippets[question["prelude"]]["code"] if question.get("prelude") else ""
    variants = []
    for values in question.get("variants", [{}]):
        everything = dict(values)
        if "derive" in question:
            everything.update(question["derive"](values))
        rules = question["prints_rules"](values) if "prints_rules" in question else {}
        code, marks = strip_marks(fill(question["code"], everything, where), where)
        result = run(code, prelude)
        expected = result["stdout"].rstrip("\n")
        if bool(result["error"]) != bool(question.get("raises")):
            fail(where, f"حالة الاستثناء غير متوقعة: {result['error']}")
        if result["error"]:
            expected += ("\n" if expected else "") + result["error"]["type"]
        lines = expected.split("\n")
        steps, covered = [], []
        for step in question["steps"]:
            prints = step.get("prints", [])
            prints = rules.get(prints, []) if isinstance(prints, str) else prints
            covered += prints
            missing = [name for name in step["at"] if name not in marks]
            if missing:
                fail(where, f"علامات غير موجودة {missing}")
                continue
            steps.append(dict(lines=sorted(marks[name] for name in step["at"]), prints=prints,
                              text=fill(step["text"], everything, where)))
        if rules:  # ترتيب الأسطر يختلف بين النسخ، فنرتب الخطوات حسب أول سطر تطبعه
            position = -1  # خطوة بلا أسطر مطبوعة تبقى بعد الخطوة التي سبقتها في المصدر
            for item in steps:
                position = item["order"] = min(item["prints"], default=position)
            steps.sort(key=lambda s: s.pop("order"))
        if sorted(covered) != list(range(len(lines))):
            fail(where, f"الشرح لا يغطي كل أسطر الخرج مرة واحدة: {sorted(covered)} من {len(lines)}")
        variants.append(dict(code=code, expected=expected, steps=steps))
    if len({v["expected"] for v in variants}) != len(variants):
        fail(where, "نسختان لهما الخرج نفسه")
    return dict(id=where, title=question["title"], level=question["level"], topics=question["topics"],
                prelude=question.get("prelude"), raises=bool(question.get("raises")), trap=question["trap"], variants=variants)


# --------------------------------------------------------------------- code questions
def classify_tests(where: str, tests: list, base: str, prelude: str) -> list[dict]:
    """يعلّم الاختبارات التي ينجح فيها الكود الأولي كي لا تمنح علامة مجانية."""
    report = grade(base, tests, prelude)
    out = []
    for test, result in zip(tests, report["results"]):
        out.append(dict(name=test["name"], code=test["code"], guard=result["ok"]))
        if test.get("gate"):
            out[-1]["gate"] = True
    if all(t["guard"] for t in out):
        fail(where, "الكود الأولي يجتاز كل الاختبارات")
    return out


def require_pass(where: str, label: str, code: str, tests: list, prelude: str) -> None:
    report = grade(code, tests, prelude)
    if report["error"]:
        fail(where, f"{label} لا يعمل: {report['error']}")
    for result in report["results"]:
        if not result["ok"]:
            fail(where, f"{label} يفشل في «{result['name']}»: {result['message']}")


def build_writing(question: dict, snippets: dict) -> dict:
    where = question["id"]
    prelude = snippets[question["prelude"]]["code"] if question["prelude"] else ""
    tests = classify_tests(where, question["tests"], question["starter"], prelude)
    require_pass(where, "الحل النموذجي", question["solution"], question["tests"], prelude)
    for index, code in enumerate(question.get("alternatives", []), 1):
        require_pass(where, f"الحل البديل {index}", code, question["tests"], prelude)
    if len(question.get("hints", [])) < 2:
        fail(where, "التمرين يحتاج تلميحين متدرجين على الأقل")
    keep = ("id", "title", "kind", "level", "topics", "prompt", "requirements", "hints", "explain", "rubric")
    return {**{k: question[k] for k in keep}, "prelude": question["prelude"] or None,
            "starter": question["starter"].rstrip("\n"), "solution": question["solution"].rstrip("\n"), "tests": tests}


def build_bug(question: dict, snippets: dict) -> dict:
    where = question["id"]
    prelude = snippets[question["prelude"]]["code"] if question["prelude"] else ""
    lines, primary, accepted = [], [], []
    for number, line in enumerate(question["code"].rstrip("\n").split("\n"), 1):
        match = BUG_MARK.search(line)
        if match:
            (primary if match[1] == "!" else accepted).append(number)
            line = line[: match.start()]
        lines.append(line)
    if not primary:
        fail(where, "لم يُحدَّد موضع الخطأ")
    buggy = "\n".join(lines)
    fixed = buggy + "\n"
    for old, new in question["fix"]:
        if fixed.count(old) != 1:
            fail(where, f"نص التصحيح يظهر {fixed.count(old)} مرات: {old[:50]!r}")
        fixed = fixed.replace(old, new)
    fixed = fixed.rstrip("\n")
    tests = classify_tests(where, question["tests"], buggy, prelude)
    require_pass(where, "الكود المصحح", fixed, question["tests"], prelude)
    for index, code in enumerate(question.get("alternatives", []), 1):
        require_pass(where, f"الإصلاح البديل {index}", code, question["tests"], prelude)
    changed = [n2 + 1 for tag, _, _, start, end in difflib.SequenceMatcher(None, lines, fixed.split("\n"), autojunk=False).get_opcodes()
               if tag in ("replace", "insert") for n2 in range(start, end)]
    demo = None
    if "demo" in question:
        # الكود الخاطئ يجب أن يفشل بالطريقة المعلنة، والمصحح يجب أن يعطي ناتجاً مختلفاً دون استثناء
        call = question["demo"].rstrip("\n")
        before, after = run(f"{buggy}\n\n{call}", prelude), run(f"{fixed}\n\n{call}", prelude)
        demo = dict(code=call, before=shown_output(before), after=shown_output(after))
        if question["shows"] not in demo["before"]:
            fail(where, f"العَرَض المعلن {question['shows']!r} غير موجود في: {demo['before']!r}")
        if after["error"]:
            fail(where, f"المثال يفشل بعد التصحيح: {after['error']}")
        if demo["before"] == demo["after"]:
            fail(where, "المثال لا يكشف الفرق بين الخاطئ والمصحح")
        if before["error"] and question["category"] == "أخطاء الصياغة" and "SyntaxError" not in demo["before"] and "IndentationError" not in demo["before"]:
            fail(where, "صُنّف كخطأ صياغة ولم يرفع SyntaxError")
    keep = ("id", "title", "category", "level", "topics", "goal", "explain", "rubric")
    return {**{k: question[k] for k in keep}, "hint": question.get("hint"), "demo": demo, "prelude": question["prelude"] or None, "buggy": buggy, "fixed": fixed,
            "bugLines": primary, "acceptLines": sorted(primary + accepted), "fixedLines": changed, "tests": tests}


# --------------------------------------------------------------------- mcq
def build_mcq(question: dict, snippets: dict) -> dict:
    where = question["id"]
    if len(question["options"]) != 4 or question["why_not"][question["answer"]] is not None:
        fail(where, "عدد الخيارات أو why_not غير صحيح")
    if sum(w is None for w in question["why_not"]) != 1:
        fail(where, "why_not يجب أن تشرح كل الخيارات الخاطئة")
    verified = False
    if "verify" in question:
        key = question["verify"].get("prelude")
        result = run(question["verify"]["code"], snippets[key]["code"] if key else "")
        answer = question["options"][question["answer"]].strip("`")
        expected = question["verify"].get("prints", answer)
        if result["stdout"].strip() != expected or result["error"]:
            fail(where, f"ناتج Python {shown_output(result)!r} لا يطابق {expected!r}")
        verified = True
    keep = ("id", "topics", "text", "options", "answer")
    return {**{k: question[k] for k in keep}, "code": question.get("code"), "keyReason": question.get("key_reason"),
            "explain": question["explain"], "whyNot": question["why_not"], "note": question.get("note"), "verified": verified,
            "number": question.get("number"), "page": question.get("page"), "official": question.get("official", True)}


# --------------------------------------------------------------------- study
def trace_program(code: str, wanted: list[tuple[int, int, list[str]]], where: str) -> tuple[list[dict], str]:
    """يشغّل الكود مع sys.settrace ويحسب تعابير watch لحظة الوصول إلى السطر المطلوب."""
    hits: dict[int, int] = {}
    captured: dict[tuple[int, int], dict] = {}
    order: list[tuple[int, int]] = []
    targets = {(line, hit): watch for line, hit, watch in wanted}

    def tracer(frame, event, _arg):
        if frame.f_code.co_filename != "<student>":
            return None
        if event == "line":
            line = frame.f_lineno
            hits[line] = hits.get(line, 0) + 1
            key = (line, hits[line])
            if key in targets and key not in captured:
                scope = {**frame.f_globals, **frame.f_locals}
                sys.settrace(None)
                try:
                    values = []
                    for expression in targets[key]:
                        value = eval(expression, scope)  # noqa: S307 - محتوى موثوق من المستودع
                        text = value.isoformat() if type(value).__name__ == "date" else repr(value)
                        values.append([expression, text])
                    captured[key] = dict(vars=values, output=sys.stdout.getvalue())
                    order.append(key)
                except Exception as exc:  # noqa: BLE001
                    fail(where, f"تعذر حساب {expression!r} عند السطر {line}: {exc}")
                finally:
                    sys.settrace(tracer)
        return tracer

    sys.settrace(tracer)
    try:
        result = run(code)
    finally:
        sys.settrace(None)
    keys = [(line, hit) for line, hit, _ in wanted]
    if order != keys:
        fail(where, f"خطوات التتبع ليست بترتيب التنفيذ: المطلوب {keys} والفعلي {order}")
    return [captured.get(key, dict(vars=[], output="")) for key in keys], shown_output(result)


def build_study(section: dict, snippets: dict, ids: dict) -> dict:
    blocks = []
    for index, block in enumerate(section["blocks"]):
        where = f"study/{section['id']}#{index} ({block['type']})"
        block = dict(block)
        prelude_key = block.get("prelude") or None
        prelude = snippets[prelude_key]["code"] if prelude_key else ""
        if block["type"] == "code":
            block["code"] = block["code"].rstrip("\n")
            if block.pop("run", True):
                result = run(block["code"], prelude)
                block["output"] = shown_output(result)
                if result["error"] and not block.get("fails"):
                    fail(where, f"استثناء غير متوقع: {result['error']}")
                if not block["output"]:
                    fail(where, "كود دون خرج")
        elif block["type"] == "whatif":
            items = []
            for item in block["items"]:
                item = dict(item)
                key = item.get("prelude") or None
                item["code"] = item["code"].rstrip("\n")
                result = run(item["code"], snippets[key]["code"] if key else "")
                item["output"] = shown_output(result)
                if result["error"] and not item.get("fails"):
                    fail(where, f"«{item['change']}» ينتهي باستثناء غير معلن: {result['error']}")
                items.append(item)
            block["items"] = items
        elif block["type"] == "erratum":
            for name in ("original", "corrected"):
                block[name] = block[name].rstrip("\n")
                result = run(block[name], prelude)
                block[name + "Output"] = shown_output(result)
                if name == "corrected" and result["error"]:
                    fail(where, f"الكود المصحح يفشل: {result['error']}")
            if block["originalOutput"] == block["correctedOutput"] and block.get("kind") != "note":
                fail(where, "الأصل والتصحيح لهما الناتج نفسه")
        elif block["type"] == "trace":
            code, marks = strip_marks(block["code"], where)
            wanted = [(marks[s["at"]], s.get("hit", 1), s.get("watch", [])) for s in block["steps"]]
            captured, output = trace_program(code, wanted, where)
            block["steps"] = [dict(line=line, hit=hit, text=step["text"], **state)
                              for (line, hit, _), step, state in zip(wanted, block["steps"], captured)]
            block["code"], block["output"] = code, output
        elif block["type"] == "check":
            if len(block["feedback"]) != len(block["options"]) or not 0 <= block["answer"] < len(block["options"]):
                fail(where, "سؤال تحقق غير مكتمل")
        elif block["type"] == "practice":
            for qid in block["ids"]:
                if qid not in ids:
                    fail(where, f"مرجع غير موجود {qid}")
        blocks.append(block)
    return {**{k: section[k] for k in ("id", "title", "minutes", "topics", "goal")}, "blocks": blocks}


def check_table(check: dict, study: list) -> None:
    section = next(s for s in study if s["id"] == check["section"])
    rows = [b for b in section["blocks"] if b["type"] == "table"][check["table"]]["rows"]
    actual = run(check["code"])["stdout"].strip().split("\n")
    expected = [" ".join(cell.strip("`") for cell in row[1:]) for row in rows]
    if actual != expected:
        fail(f"study/{check['section']}/table", f"الجدول {expected} لا يطابق Python {actual}")


# --------------------------------------------------------------------- main
LISTS = ("outputs", "writing", "bugs", "mcq")
MINIMUM = {"outputs": 10, "writing": 10, "bugs": 10}


def used_snippets(snippets: dict, node) -> dict:
    """الأكواد المعطاة التي يشير إليها هذا الجزء فقط، كي لا يحمّل الهاتف ما لا يحتاجه."""
    keys: set[str] = set()

    def walk(item):
        if isinstance(item, dict):
            if item.get("prelude"):
                keys.add(item["prelude"])
            for value in item.values():
                walk(value)
        elif isinstance(item, list):
            for value in item:
                walk(value)

    walk(node)
    return {k: dict(title=v["title"], code=v["code"].rstrip("\n")) for k, v in snippets.items() if k in keys}


def build_lecture(number: int, all_ids: dict) -> dict:
    source = importlib.import_module(f"content.lecture{number:02d}").LECTURE
    where = f"lecture{number:02d}"
    snippets = source["snippets"]
    for key, snippet in snippets.items():
        if run(snippet["code"])["error"]:
            fail(f"{where}/snippets/{key}", f"الكود المعطى لا يعمل: {run(snippet['code'])['error']}")
    bank = dict(
        outputs=[build_output(q, snippets) for q in source["outputs"]],
        writing=[build_writing(q, snippets) for q in source["writing"]],
        bugs=[build_bug(q, snippets) for q in source["bugs"]],
        mcq=[build_mcq(q, snippets) for q in source["mcq"]],
    )
    for name, least in MINIMUM.items():
        if len(bank[name]) < least:
            fail(where, f"{name}: {len(bank[name])} والحد الأدنى {least}")
        if len({q["level"] for q in bank[name]}) < 3:
            fail(where, f"{name}: لا تغطي المستويات الثلاثة")
    ids = {q["id"]: q for name in LISTS for q in bank[name]}
    if len(ids) != sum(len(bank[name]) for name in LISTS):
        fail(where, "يوجد معرّف مكرر داخل المحاضرة")
    for qid in ids:
        if qid in all_ids:
            fail(where, f"المعرّف {qid} مستخدم في المحاضرة {all_ids[qid]}")
        all_ids[qid] = number
    study = [build_study(s, snippets, ids) for s in source["study"]]
    for check in source.get("table_checks", []):
        check_table(check, study)
    section_ids = {s["id"] for s in study}
    if study[-1]["id"] != "review":
        fail(where, "يجب أن تنتهي المحاضرة بقسم review")
    for key, topic in source["topics"].items():
        if topic["section"] not in section_ids:
            fail(f"{where}/topics/{key}", "قسم دراسة غير موجود")
    for item in [*ids.values(), *study]:
        for topic in item["topics"]:
            if topic not in source["topics"]:
                fail(item["id"], f"موضوع غير معرّف {topic}")
    check_inline(dict(study=study, **bank), where)
    check_comments(dict(study=study, **bank), where)
    return dict(number=number, title=source["title"], summary=source["summary"], topics=source["topics"], snippets=snippets, study=study, bank=bank)


def index_entry(question: dict, name: str) -> dict:
    """ما تحتاجه القوائم ولوحة التقدم وتوليد الامتحان دون تحميل السؤال نفسه."""
    entry = dict(id=question["id"], topics=question["topics"])
    if name == "mcq":
        entry.update(number=question["number"], official=question["official"])
    else:
        entry.update(title=question["title"], level=question["level"])
        label = question.get("kind") or question.get("category")
        if label:
            entry["label"] = label
    if name == "outputs":
        entry["variants"] = len(question["variants"])
    return entry


def check_duplicates(lectures: list[dict]) -> None:
    seen: dict[str, str] = {}
    for lecture in lectures:
        for name, field in (("outputs", None), ("writing", "starter"), ("bugs", "buggy"), ("mcq", "text")):
            for question in lecture["bank"][name]:
                bodies = [v["code"] for v in question["variants"]] if name == "outputs" else [question[field] + (question.get("code") or "") + "".join(question.get("prompt", []))]
                for body in bodies:
                    key = re.sub(r"\s+", "", body)
                    if key in seen and seen[key] != question["id"]:
                        fail(question["id"], f"محتواه مطابق للسؤال {seen[key]}")
                    seen[key] = question["id"]


def dump(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = sys.argv[1:]
    check_only = "--check" in arguments
    only = {int(a) for a in arguments if a.isdigit()}      # python tools/build.py 3  : تحقق سريع من محاضرة واحدة
    course = dict(importlib.import_module("content.course").COURSE)
    files: dict[str, str] = {}
    built, metas, all_ids = [], [], {}
    for meta in course["lectures"]:
        meta = dict(meta)
        if only and meta["number"] not in only:
            continue
        if only and not meta["available"]:
            fail(f"lecture{meta['number']:02d}", "غير متاحة في content/course.py، فلم يُفحص شيء")
        if meta["available"]:
            lecture = build_lecture(meta["number"], all_ids)
            built.append(lecture)
            for part, body in (("study", lecture["study"]), ("bank", lecture["bank"])):
                content = dict(study=body) if part == "study" else body
                text = dump(dict(number=meta["number"], snippets=used_snippets(lecture["snippets"], body), **content))
                name = f"lecture-{meta['number']:02d}.{part}.json"
                files[name] = text
                meta[part + "File"] = f"{name}?v={hashlib.sha256(text.encode()).hexdigest()[:10]}"
            meta.update(summary=lecture["summary"], topics=lecture["topics"],
                        sections=[dict(id=s["id"], title=s["title"], minutes=s["minutes"]) for s in lecture["study"]],
                        **{name: [index_entry(q, name) for q in lecture["bank"][name]] for name in LISTS})
            print(f"المحاضرة {meta['number']}: دراسة {len(lecture['study'])}، " + "، ".join(f"{n} {len(lecture['bank'][n])}" for n in LISTS))
        metas.append(meta)
    check_duplicates(built)
    course["lectures"] = metas
    teaser = course["teaser"]
    if run(teaser["code"])["stdout"].strip() != teaser["options"][teaser["answer"]]:
        fail("course/teaser", "الإجابة لا تطابق Python")
    files["course.json"] = dump(course)

    totals = {n: sum(len(l["bank"][n]) for l in built) for n in LISTS}
    print(f"المجموع: {totals}، تمارين برمجية {totals['outputs'] + totals['writing'] + totals['bugs']}")
    print(f"نُفّذ {counts['programs']} برنامجاً و {counts['tests']} اختباراً بـ Python {sys.version.split()[0]}")
    if problems:
        print(f"\n{len(problems)} مشكلة:")
        for problem in problems:
            print("  ✗", problem)
        return 1
    if only:
        print("المحتوى المحدد سليم (لم تُكتب ملفات)")
        return 0
    if check_only:
        stale = [n for n, text in files.items() if not (DATA / n).exists() or (DATA / n).read_text(encoding="utf-8") != text]
        print("ملفات قديمة، شغّل tools/build.py: " + ", ".join(stale) if stale else "المحتوى سليم وملفات البيانات محدّثة")
        return 1 if stale else 0
    DATA.mkdir(parents=True, exist_ok=True)
    for old in DATA.glob("*.json"):
        if old.name not in files:
            old.unlink()
    for name, text in files.items():
        (DATA / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"كُتب site/data/{name} ({len(text.encode()) // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
