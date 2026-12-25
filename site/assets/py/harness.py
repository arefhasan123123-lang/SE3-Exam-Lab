"""محرك التنفيذ والتصحيح — ملف واحد يستخدمه مكانان:

1. tools/build.py     : يتحقق من المحتوى على جهاز المطوّر قبل النشر.
2. pyworker.js        : ينفّذ كود الطالب داخل Pyodide في المتصفح.

وجود نسخة واحدة يضمن أن ما نجح أثناء البناء هو نفسه ما يُصحَّح به الطالب.
"""

import builtins
import io
import json
import sys
import types

OUTPUT_LIMIT = 20_000
MODULE_NAME = "student"


class OutputLimitExceeded(BaseException):
    """يرث BaseException كي لا يبتلعه `except Exception` في كود الطالب."""


class _LimitedOutput(io.StringIO):
    def __init__(self):
        super().__init__()
        self._size = 0

    def write(self, text):
        self._size += len(text)
        if self._size > OUTPUT_LIMIT:
            raise OutputLimitExceeded()
        return super().write(text)


def _no_input(prompt=""):
    raise RuntimeError("input() غير متاحة هنا: اكتب القيم مباشرة داخل الكود")


def _new_module():
    # موديول حقيقي مسجَّل في sys.modules: تحتاجه dataclasses عند وجود
    # `from __future__ import annotations`، ويعزل كل تشغيل عن سابقه.
    module = types.ModuleType(MODULE_NAME)
    sys.modules[MODULE_NAME] = module
    return module


def _error_info(exc, source_name="<student>"):
    line = None
    if isinstance(exc, SyntaxError) and exc.filename == source_name:
        line = exc.lineno
    tb = exc.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_filename == source_name:
            line = tb.tb_lineno
        tb = tb.tb_next
    if isinstance(exc, OutputLimitExceeded):
        return {"type": "OutputLimitExceeded", "message": "الخرج أطول من الحد المسموح، غالباً بسبب حلقة طباعة لا تنتهي", "line": line}
    message = exc.msg if isinstance(exc, SyntaxError) else str(exc)
    return {"type": type(exc).__name__, "message": message, "line": line}


class _Sandbox:
    """يحوّل stdout ويعطّل input() أثناء التنفيذ ثم يعيدهما دائماً."""

    def __enter__(self):
        self.out = _LimitedOutput()
        self._stdout, self._stderr, self._input = sys.stdout, sys.stderr, builtins.input
        sys.stdout = sys.stderr = self.out
        builtins.input = _no_input
        return self.out

    def __exit__(self, *_):
        sys.stdout, sys.stderr = self._stdout, self._stderr
        builtins.input = self._input
        return False


def _execute(code, prelude, namespace):
    # الكود المعطى (prelude) باسم ملف مستقل كي تبقى أرقام الأسطر المعروضة
    # للطالب مطابقة لأسطر كوده هو.
    if prelude:
        exec(compile(prelude, "<prelude>", "exec", dont_inherit=True), namespace)
    exec(compile(code, "<student>", "exec", dont_inherit=True), namespace)


def run_code(code, prelude=""):
    """ينفّذ برنامجاً كاملاً ويعيد خرجه والاستثناء غير المعالج إن وُجد."""
    module = _new_module()
    namespace = module.__dict__
    error = None
    with _Sandbox() as out:
        previous = sys.modules.get("__main__")
        try:
            sys.modules["__main__"] = module
            namespace["__name__"] = "__main__"
            _execute(code, prelude, namespace)
        except (KeyboardInterrupt, GeneratorExit):
            raise
        except BaseException as exc:  # noqa: BLE001 - نريد التقاط SystemExit أيضاً
            error = _error_info(exc)
        finally:
            sys.modules["__main__"] = previous
    stdout = out.getvalue()
    if error and error["type"] == "OutputLimitExceeded":
        stdout = stdout[:600] + "\n..."
    return {"stdout": stdout, "error": error}


def raises(expected, func, *args, **kwargs):
    """يعيد الاستثناء إذا رُفع من النوع المطلوب، وإلا يفشل الاختبار برسالة واضحة."""
    names = getattr(expected, "__name__", None) or " أو ".join(e.__name__ for e in expected)
    try:
        result = func(*args, **kwargs)
    except expected as exc:
        return exc
    except Exception as exc:  # noqa: BLE001
        raise AssertionError(f"المتوقع رفع {names}، لكن رُفع {type(exc).__name__}: {exc}") from exc
    raise AssertionError(f"المتوقع رفع {names}، لكن الاستدعاء أعاد {result!r} دون استثناء")


def approx(actual, expected, tolerance=1e-6):
    if not isinstance(actual, (int, float)) or isinstance(actual, bool):
        raise AssertionError(f"المتوقع عدد يقارب {expected}، لكن القيمة هي {actual!r}")
    return abs(actual - expected) <= tolerance


def equal(actual, expected, label="القيمة"):
    if actual != expected or isinstance(actual, bool) != isinstance(expected, bool):
        raise AssertionError(f"{label}: المتوقع {expected!r} والناتج {actual!r}")


def _load_student(code, prelude):
    module = _new_module()
    namespace = module.__dict__
    _execute(code, prelude, namespace)
    return namespace


def grade(code, tests, prelude=""):
    """يشغّل كل اختبار على نسخة جديدة من كود الطالب.

    إعادة التحميل لكل اختبار مقصودة: تمنع تسرّب الحالة (مثل قائمة على مستوى الصنف)
    من اختبار إلى آخر.
    """
    report = {"loaded": False, "error": None, "results": []}
    with _Sandbox():
        try:
            _load_student(code, prelude)
            report["loaded"] = True
        except (KeyboardInterrupt, GeneratorExit):
            raise
        except BaseException as exc:  # noqa: BLE001
            report["error"] = _error_info(exc)
    if not report["loaded"]:
        report["results"] = [{"name": t["name"], "ok": False, "message": "لم يُنفَّذ: الكود لم يُحمَّل"} for t in tests]
        return report

    for test in tests:
        item = {"name": test["name"], "ok": False, "message": ""}
        with _Sandbox() as out:
            try:
                namespace = _load_student(code, prelude)
                namespace.update(raises=raises, approx=approx, equal=equal, captured=out)
                exec(compile(test["code"], "<test>", "exec", dont_inherit=True), namespace)
                item["ok"] = True
            except (KeyboardInterrupt, GeneratorExit):
                raise
            except AssertionError as exc:
                item["message"] = str(exc) or "الناتج لا يطابق السلوك المطلوب"
            except BaseException as exc:  # noqa: BLE001
                info = _error_info(exc)
                where = f" (السطر {info['line']} من كودك)" if info["line"] else ""
                item["message"] = f"{info['type']}: {info['message']}{where}"
        report["results"].append(item)
    return report


def handle(request_json):
    """نقطة الدخول الوحيدة من JavaScript: نص JSON يدخل ونص JSON يخرج."""
    request = json.loads(request_json)
    if request["kind"] == "run":
        result = run_code(request["code"], request.get("prelude", ""))
    elif request["kind"] == "grade":
        result = grade(request["code"], request["tests"], request.get("prelude", ""))
    else:
        raise ValueError(f"unknown request kind: {request['kind']}")
    return json.dumps(result, ensure_ascii=False)
