"""تصحيح الأخطاء — المحاضرة 6."""

from ..helpers import t

BUGS = [
    dict(
        id="l6-bug-01", title="جسم دون مسافة", category="أخطاء الصياغة", level=1, topics=["delegation"], prelude="notifier",
        goal="يُحمَّل الملف، ويضيف الغلاف سطر Telegram.",
        code='''\
class TelegramDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
    lines = super().send(subject, message)  #!
        return lines + [f"[telegram] {subject}: {message}"]
''',
        fix=[("    lines = super()", "        lines = super()")],
        demo='print(TelegramDecorator(ConsoleNotifier()).send("A", "b"))', shows="IndentationError",
        explain=["بعد سطر `def` ينتظر Python كتلة أعمق منه. السطر على مستوى `def` نفسه، فالدالة بلا جسم.", "`IndentationError` نوع من `SyntaxError`: لا يعمل أي سطر من الملف، ولا حتى الأسطر السليمة."],
        rubric=["تحديد السطر", "ضبط المسافة البادئة"],
        tests=[t("الغلاف يعمل", 'equal(TelegramDecorator(ConsoleNotifier()).send("A", "b"), ["[console] A: b", "[telegram] A: b"], "send")')],
    ),
    dict(
        id="l6-bug-02", title="قناة تبتلع ما قبلها", category="تطبيق نمط", level=1, topics=["delegation"], prelude="notifier",
        goal="الغلاف يضيف سطره إلى نتيجة الداخل ولا يستبدلها.",
        code='''\
class PagerDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        return [f"[pager] {subject}: {message}"]  #!
''',
        fix=[('return [f"[pager] {subject}: {message}"]', 'return super().send(subject, message) + [f"[pager] {subject}: {message}"]')],
        demo='print(len(PagerDecorator(EmailDecorator(ConsoleNotifier())).send("A", "b")))', shows="1",
        explain=["الغلاف لم يستدعِ الداخل إطلاقاً، فضاعت الرسالة على شاشة التحكم وفي البريد.", "الجملة التي تلخص النمط: «فوّض ثم أضف». غياب `super().send` يعني غياب نصف النمط."],
        rubric=["ملاحظة غياب التفويض", "استدعاء `super().send`", "جمع القائمتين"],
        tests=[t("كل القنوات", 'equal([l.split()[0] for l in PagerDecorator(EmailDecorator(ConsoleNotifier())).send("A", "b")], ["[console]", "[email]", "[pager]"], "الأسطر")')],
    ),
    dict(
        id="l6-bug-03", title="غلاف يستدعي نفسه", category="أخطاء وقت التنفيذ", level=2, topics=["delegation"], prelude="notifier",
        goal="الغلاف يفوّض إلى الداخل ثم يضيف سطره.",
        code='''\
class PushDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        lines = self.send(subject, message)  #!
        return lines + [f"[push] {subject}: {message}"]
''',
        fix=[("self.send(subject, message)", "self._wrapped.send(subject, message)")],
        alternatives=['''\
class PushDecorator(NotifierDecorator):
    def send(self, subject, message):
        return super().send(subject, message) + [f"[push] {subject}: {message}"]
'''],
        demo='''\
try:
    print(PushDecorator(ConsoleNotifier()).send("A", "b"))
except RecursionError:
    print("RecursionError")''', shows="RecursionError",
        explain=["`self.send` هي هذه الدالة نفسها، فتستدعي نفسها بلا نهاية.", "ثلاث كتابات متشابهة: `self.send` تكرار، و `super().send` منطق الأب، و `self._wrapped.send` الكائن الداخلي مباشرة."],
        rubric=["تفسير التكرار", "التفويض إلى الداخل", "التمييز بين الكتابات الثلاث"],
        tests=[t("التفويض", 'equal(PushDecorator(ConsoleNotifier()).send("A", "b"), ["[console] A: b", "[push] A: b"], "send")'), t("غلافان", 'equal(len(PushDecorator(PushDecorator(ConsoleNotifier())).send("A", "b")), 3, "التداخل")')],
    ),
    dict(
        id="l6-bug-04", title="غلاف نسي ما بداخله", category="الوراثة والتجريد", level=1, topics=["behavior"], prelude="notifier",
        goal="يعدّ الغلاف الرسائل ويمررها إلى الداخل.",
        code='''\
class CountingDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier) -> None:
        self.count = 0  #!

    def send(self, subject: str, message: str) -> list[str]:
        self.count += 1
        return super().send(subject, message)  #~
''',
        fix=[("        self.count = 0\n", "        super().__init__(wrapped)\n        self.count = 0\n")],
        demo='counter = CountingDecorator(ConsoleNotifier())\nprint(counter.send("A", "b"))', shows="has no attribute '_wrapped'",
        explain=["`__init__` الابن حلّ محل `__init__` الأب، فلم يُحفظ `_wrapped`. المعامل وصل ولم يستخدمه أحد.", "الخطأ يظهر داخل كود الأب، لا في الصنف الذي كتبته. اقرأ اسم الخاصية الناقصة واسأل: من المسؤول عن إنشائها؟"],
        rubric=["ربط `_wrapped` بمُنشئ الأب", "استدعاء `super().__init__(wrapped)`"],
        tests=[t("العد والتمرير", 'c = CountingDecorator(SMSDecorator(ConsoleNotifier()))\nequal((len(c.send("A", "b")), len(c.send("A", "b")), c.count), (2, 2, 2), "النتيجة")')],
    ),
    dict(
        id="l6-bug-05", title="الأساس يتضخم", category="المراجع والنسخ", level=3, topics=["delegation"], prelude="",
        goal="تكرار القراءة عبر الغلاف يعطي النتيجة نفسها، والأساس لا يتغير.",
        code='''\
class Menu:
    def __init__(self) -> None:
        self._items = ["tea"]

    def items(self) -> list[str]:
        return self._items


class WithCake:
    def __init__(self, inner) -> None:
        self._inner = inner

    def items(self) -> list[str]:
        result = self._inner.items()  #~
        result.append("cake")  #!
        return result
''',
        fix=[('''\
        result = self._inner.items()
        result.append("cake")
        return result
''', '''\
        return self._inner.items() + ["cake"]
''')],
        alternatives=['''\
class Menu:
    def __init__(self):
        self._items = ["tea"]

    def items(self):
        return list(self._items)


class WithCake:
    def __init__(self, inner):
        self._inner = inner

    def items(self):
        return [*self._inner.items(), "cake"]
'''],
        demo='menu = Menu()\ncake = WithCake(menu)\ncake.items()\nprint(cake.items(), menu.items())', shows="['tea', 'cake', 'cake'] ['tea', 'cake', 'cake']",
        explain=["`items()` أعادت القائمة الداخلية نفسها، و `append` عدّلتها. كل قراءة تترك أثراً في الأساس.", "`+` تبني قائمة جديدة. وإذا كنت تملك الأساس، فأعد نسخة من `items` أيضاً: حماية من الجهتين."],
        rubric=["كشف المرجع المشترك", "بناء قائمة جديدة", "اختبار القراءة مرتين"],
        tests=[t("القراءة لا تترك أثراً", 'm = Menu(); c = WithCake(m)\nequal((c.items(), c.items(), m.items()), (["tea", "cake"], ["tea", "cake"], ["tea"]), "القراءة مرتين")'), t("التداخل", 'equal(WithCake(WithCake(Menu())).items(), ["tea", "cake", "cake"], "غلافان")')],
    ),
    dict(
        id="l6-bug-06", title="نتيجة ضائعة", category="أخطاء وقت التنفيذ", level=2, topics=["behavior"], prelude="notifier",
        goal="غلاف القياس يعمل في أي موضع من السلسلة ويعيد نتيجة الداخل.",
        code='''\
class MeasureDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier) -> None:
        super().__init__(wrapped)
        self.lengths: list[int] = []

    def send(self, subject: str, message: str) -> list[str]:
        self.lengths.append(len(message))
        super().send(subject, message)  #!
''',
        fix=[("        super().send(subject, message)\n", "        return super().send(subject, message)\n")],
        demo='print(MeasureDecorator(ConsoleNotifier()).send("A", "b"))\nprint(SMSDecorator(MeasureDecorator(ConsoleNotifier())).send("A", "b"))', shows="None\nTypeError",
        explain=["وحده يعيد `None` بصمت. وعندما تلفّه قناة تحاول جمع `None` مع قائمة فيظهر `TypeError` في صنف سليم.", "غلاف الأثر الجانبي يجب أن يعيد النتيجة كما هي، وإلا كسر العقد."],
        rubric=["ربط `None` بغياب `return`", "الإعادة دون تغيير", "اختبار الغلاف داخل غيره"],
        tests=[t("وحده وداخل سلسلة", 'm = MeasureDecorator(ConsoleNotifier())\nequal((m.send("A", "bcd"), m.lengths), (["[console] A: bcd"], [3]), "وحده")\nequal(len(SMSDecorator(m).send("A", "b")), 2, "داخل سلسلة")')],
    ),
    dict(
        id="l6-bug-07", title="فك بالترتيب الخطأ", category="ترتيب التعليمات", level=3, topics=["data-source"], prelude="source",
        goal="القراءة تعيد النص الأصلي حرفياً لأي نص.",
        code='''\
class PackDecorator(DataSourceDecorator):
    """Write: add a marker, then reverse the text."""

    def write(self, data: str) -> str:
        return super().write((">" + data)[::-1])

    def read(self) -> str:
        payload = super().read()
        return payload[1:][::-1]  #!
''',
        fix=[("payload[1:][::-1]", "payload[::-1][1:]")],
        alternatives=['''\
class PackDecorator(DataSourceDecorator):
    def write(self, data):
        return super().write((">" + data)[::-1])

    def read(self):
        return super().read()[:-1][::-1]
'''],
        demo='source = PackDecorator(FileDataSource())\nsource.write("exam")\nprint(source.read())', shows=">exa",
        explain=["الكتابة: علامة ثم عكس. القراءة يجب أن تكون: عكس ثم حذف العلامة. الكود حذف أولاً فأزال آخر حرف من النص بدل العلامة.", "نص متناظر مثل حرف واحد مكرر قد يمر من بعض الاختبارات. اختبر round-trip بنص غير متناظر."],
        rubric=["كتابة خطوات `write` بالترتيب", "عكس الترتيب في `read`", "اختبار round-trip"],
        tests=[t("round-trip", 's = PackDecorator(FileDataSource())\nfor text in ("exam", "", "a", "لينا", "ab ba>"):\n    s.write(text); equal(s.read(), text, repr(text))'), t("صيغة التخزين", 'f = FileDataSource(); PackDecorator(f).write("ab")\nequal(f.read(), "ba>", "المخزن")')],
    ),
    dict(
        id="l6-bug-08", title="سجل لا يُكتب أبداً", category="ترتيب التعليمات", level=1, topics=["behavior"], prelude="notifier",
        goal="تُسجَّل كل رسالة بعد إرسالها بنجاح.",
        code='''\
class AfterAudit(NotifierDecorator):
    def __init__(self, wrapped: Notifier) -> None:
        super().__init__(wrapped)
        self.log: list[str] = []

    def send(self, subject: str, message: str) -> list[str]:
        return super().send(subject, message)  #!
        self.log.append(subject)  #~
''',
        fix=[('''\
        return super().send(subject, message)
        self.log.append(subject)
''', '''\
        result = super().send(subject, message)
        self.log.append(subject)
        return result
''')],
        demo='audit = AfterAudit(ConsoleNotifier())\naudit.send("A", "b")\nprint(audit.log)', shows="[]",
        explain=["كل سطر بعد `return` في المسار نفسه لا يُنفَّذ أبداً، ولا يعطي Python أي تحذير.", "للعمل «بعد» الداخل: احفظ النتيجة، ثم اعمل، ثم أعدها. هذا شكل ثابت لكل غلاف من نوع «بعد»."],
        rubric=["كشف السطر الميت", "حفظ النتيجة في متغير", "الإعادة في النهاية"],
        tests=[t("التسجيل بعد النجاح", 'a = AfterAudit(ConsoleNotifier())\nequal((a.send("A", "b"), a.log), (["[console] A: b"], ["A"]), "النتيجة والسجل")'), t("لا تسجيل عند الفشل", 'class Down:\n    def send(self, s, m): raise OSError("x")\na = AfterAudit(Down())\nraises(OSError, a.send, "A", "b")\nequal(a.log, [], "log بعد الفشل")')],
    ),
    dict(
        id="l6-bug-09", title="غلاف بواجهة خاصة", category="تطبيق نمط", level=2, topics=["delegation"], prelude="notifier",
        goal="يعمل الغلاف في أي موضع، ويضيف درجة الأهمية إلى العنوان.",
        code='''\
class UrgentDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier, level: str = "HIGH") -> None:
        super().__init__(wrapped)
        self.level = level

    def send(self, subject: str, message: str, level: str) -> list[str]:  #!
        return super().send(f"{level} {subject}", message)  #~
''',
        fix=[("message: str, level: str) -> list[str]", "message: str) -> list[str]"), ('f"{level} {subject}"', 'f"{self.level} {subject}"')],
        demo='print(SMSDecorator(UrgentDecorator(ConsoleNotifier())).send("A", "b"))', shows="missing 1 required positional argument: 'level'",
        explain=["الغلاف أضاف معاملاً إلزامياً، فتغيّر العقد. القناة التي تلفّه تستدعي `send` بمعاملين كما ينص العقد.", "الإعدادات الإضافية مكانها المُنشئ، لا توقيع الدالة المشتركة."],
        rubric=["تسمية المشكلة: تغيير الواجهة", "نقل المعامل إلى المُنشئ", "اختبار داخل سلسلة"],
        tests=[t("داخل سلسلة", 'equal(SMSDecorator(UrgentDecorator(ConsoleNotifier())).send("A", "b"), ["[console] HIGH A: b", "[sms] A: b"], "send")'), t("درجة أخرى", 'equal(UrgentDecorator(ConsoleNotifier(), "LOW").send("A", "b"), ["[console] LOW A: b"], "LOW")')],
    ),
    dict(
        id="l6-bug-10", title="إعادة محاولة تكذب", category="الاستثناءات", level=3, topics=["behavior"], prelude="notifier",
        goal="بعد فشل كل المحاولات يعرف المستدعي أن الرسالة لم تُرسل.",
        code='''\
class PersistentDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        last_error = None  #~
        for _ in range(3):
            try:
                return super().send(subject, message)
            except OSError as error:
                last_error = error
        return []  #!
''',
        fix=[("        return []\n", "        raise last_error\n")],
        demo='''\
class Offline:
    def send(self, subject, message):
        raise OSError("network down")

try:
    print("sent:", PersistentDecorator(Offline()).send("A", "b"))
except OSError as error:
    print("failed:", error)''', shows="sent: []",
        explain=["حفظ الكود الخطأ الأخير ثم أهمله. القائمة الفارغة تبدو نتيجة عادية، والأغلفة الخارجية ستضيف أسطرها فوقها.", "الالتقاط مبرر داخل الحلقة لأننا سنحاول ثانية. بعد انتهاء المحاولات لا يبقى مبرر لإخفاء الخطأ."],
        rubric=["كشف الفشل الصامت", "رفع آخر خطأ", "ذكر أثره على الأغلفة الخارجية"],
        tests=[
            t("الفشل يصل", 'class Down:\n    n = 0\n    def send(self, s, m): self.n += 1; raise OSError("x")\nd = Down()\nraises(OSError, PersistentDecorator(d).send, "A", "b")\nequal(d.n, 3, "عدد المحاولات")'),
            t("النجاح المتأخر", 'class Flaky:\n    n = 0\n    def send(self, s, m):\n        self.n += 1\n        if self.n < 3: raise OSError("x")\n        return ["ok"]\nequal(PersistentDecorator(Flaky()).send("A", "b"), ["ok"], "النتيجة")'),
        ],
    ),
    dict(
        id="l6-bug-11", title="بايتات في عقد نصي", category="أخطاء وقت التنفيذ", level=2, topics=["data-source"], prelude="source",
        goal="يمكن وضع غلاف الضغط حول أي مصدر، ومنها غلاف آخر.",
        code='''\
class ZipDecorator(DataSourceDecorator):
    def write(self, data: str) -> str:
        payload = zlib.compress(data.encode("utf-8"))  #!
        return super().write(payload)

    def read(self) -> str:
        return zlib.decompress(super().read()).decode("utf-8")  #~
''',
        fix=[('payload = zlib.compress(data.encode("utf-8"))', 'payload = base64.b64encode(zlib.compress(data.encode("utf-8"))).decode("ascii")'), ('zlib.decompress(super().read())', 'zlib.decompress(base64.b64decode(super().read()))')],
        demo='alone = ZipDecorator(FileDataSource())\nalone.write("Lina")\nprint(alone.read())\nZipDecorator(EncryptionDecorator(FileDataSource())).write("Lina")\nprint("stacked")', shows="Lina\nAttributeError: 'bytes' object has no attribute 'encode'",
        explain=["وحده يعمل بالصدفة، لأن الملف الوهمي يخزن أي شيء. عند التكديس يستقبل الغلاف الداخلي بايتات وينادي `encode` عليها.", "العقد يقول `write(data: str)`. الترميز base64 يعيد البايتات إلى نص، وهذا جواب سؤال الأتمتة 77."],
        rubric=["العودة إلى توقيع العقد", "الترميز والفك في الطرفين", "اختبار التكديس"],
        tests=[t("وحده ومع غيره", 'for make in (lambda f: ZipDecorator(f), lambda f: ZipDecorator(EncryptionDecorator(f)), lambda f: EncryptionDecorator(ZipDecorator(f)), lambda f: ZipDecorator(ZipDecorator(f))):\n    s = make(FileDataSource()); s.write("Lina,1"); equal(s.read(), "Lina,1", "round-trip")'), t("المخزن نص", 'f = FileDataSource(); ZipDecorator(f).write("Lina")\nassert isinstance(f.read(), str), "يجب أن يصل نص إلى الداخل"')],
    ),
]
