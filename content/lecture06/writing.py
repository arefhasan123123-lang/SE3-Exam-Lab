"""كتابة وتعديل الأكواد — المحاضرة 6."""

from ..helpers import t

WRITING = [
    dict(
        id="l6-wr-01", title="قناة WhatsApp", kind="تطبيق نمط", level=1, topics=["delegation"], prelude="notifier",
        prompt=["من «مهمة 1»: أضف قناة جديدة دون تعديل أي غلاف موجود."],
        requirements=["تضيف السطر `[whatsapp] <subject>: <message>` بعد نتيجة الداخل.", "تعمل في أي موضع من السلسلة."],
        hints=["من أي صنف ترث كي تحصل على التفويض جاهزاً؟", "`super().send(subject, message) + [سطر جديد]`."],
        starter='''\
class WhatsAppDecorator(NotifierDecorator):
    # أكمل الدالة
    pass
''',
        solution='''\
class WhatsAppDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        return super().send(subject, message) + [f"[whatsapp] {subject}: {message}"]
''',
        explain=["جواب المهمة: ملف جديد واحد، ولا يتغير العميل. من يبني السلسلة يضيف غلافاً.", "`+` تبني قائمة جديدة فلا تعدّل ما يملكه الداخل."],
        rubric=["الوراثة من `NotifierDecorator`", "استدعاء الداخل مرة واحدة", "إعادة قائمة جديدة", "صيغة السطر"],
        tests=[
            t("بعد نتيجة الداخل", 'equal(WhatsAppDecorator(ConsoleNotifier()).send("A", "b"), ["[console] A: b", "[whatsapp] A: b"], "send")'),
            t("في وسط السلسلة", 'equal([line.split()[0] for line in SMSDecorator(WhatsAppDecorator(EmailDecorator(ConsoleNotifier()))).send("A", "b")], ["[console]", "[email]", "[whatsapp]", "[sms]"], "الترتيب")'),
            t("نداء واحد للداخل", 'audit = AuditDecorator(ConsoleNotifier()); WhatsAppDecorator(audit).send("A", "b")\nequal(len(audit.log), 1, "عدد نداءات الداخل")'),
        ],
    ),
    dict(
        id="l6-wr-02", title="بادئة لعنوان الرسالة", kind="إضافة صنف", level=1, topics=["delegation", "order"], prelude="notifier",
        prompt=["ليس كل غلاف يضيف قناة. اكتب غلافاً يعدّل **المدخلات** قبل التفويض."],
        requirements=["`PrefixDecorator(wrapped, prefix)` تضيف البادئة قبل العنوان لكل ما بداخلها.", "الرسالة والأسطر المعادة لا تتغير بغير ذلك.", "غلافا بادئة متداخلان يعملان معاً."],
        hints=["لديك معامل زائد، فتحتاج `__init__` تستدعي `super().__init__(wrapped)`.", "`return super().send(self.prefix + subject, message)`."],
        starter='''\
class PrefixDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier, prefix: str) -> None:
        # أكمل المُنشئ ثم الدالة
        pass
''',
        solution='''\
class PrefixDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier, prefix: str) -> None:
        super().__init__(wrapped)
        self._prefix = prefix

    def send(self, subject: str, message: str) -> list[str]:
        return super().send(self._prefix + subject, message)
''',
        explain=["التعديل قبل التفويض يصل إلى كل الطبقات الداخلية، ولا يصل إلى قناة تلفّ هذا الغلاف من الخارج.", "مع غلافين متداخلين: الداخلي يضيف بادئته آخراً فتظهر أولاً."],
        rubric=["استدعاء `super().__init__`", "التعديل قبل التفويض", "إعادة النتيجة كما هي"],
        tests=[
            t("يصل إلى الداخل فقط", 'chain = SMSDecorator(PrefixDecorator(EmailDecorator(ConsoleNotifier()), "LAB-"))\nequal(chain.send("A", "b"), ["[console] LAB-A: b", "[email] LAB-A: b", "[sms] A: b"], "send")'),
            t("بادئتان", 'equal(PrefixDecorator(PrefixDecorator(ConsoleNotifier(), "1"), "2").send("A", "b"), ["[console] 12A: b"], "التداخل")'),
        ],
    ),
    dict(
        id="l6-wr-03", title="حد زمني للإرسال", kind="تطبيق نمط", level=2, topics=["behavior"], prelude="notifier",
        prompt=["من «مهمة 2»: غلاف يمنع أكثر من رسالة في الثانية. كي نختبره دون انتظار، نحقن دالة الوقت."],
        requirements=["`RateLimitDecorator(wrapped, clock, interval=1.0)` حيث `clock()` تعيد الوقت بالثواني.", "إذا مر أقل من `interval` منذ آخر رسالة **مقبولة** تُعاد `[]` ولا يصل النداء إلى الداخل.", "الرسالة المرفوضة لا تؤخر التي بعدها.", "الرسالة الأولى مقبولة دائماً، ولو كان الوقت صفراً."],
        hints=["أين العدّاد؟ في الغلاف نفسه: وقت آخر رسالة مقبولة.", "ابدأ بـ `None` كي تميّز «لم يُرسل شيء بعد» عن الوقت صفر.", "لا تحدّث الوقت المحفوظ عند الرفض."],
        starter='''\
class RateLimitDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier, clock, interval: float = 1.0) -> None:
        super().__init__(wrapped)
        self._clock = clock
        self._interval = interval
        # أكمل المُنشئ ثم الدالة
''',
        solution='''\
class RateLimitDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier, clock, interval: float = 1.0) -> None:
        super().__init__(wrapped)
        self._clock = clock
        self._interval = interval
        self._last: float | None = None

    def send(self, subject: str, message: str) -> list[str]:
        now = self._clock()
        if self._last is not None and now - self._last < self._interval:
            return []
        self._last = now
        return super().send(subject, message)
''',
        explain=["جواب المهمة: العدّاد في الغلاف لأن الحد يخص هذه السلسلة، ولا يمرر النداء عند الرفض.", "`if self._last and ...` خطأ خفي: الوقت صفر قيمة خاطئة منطقياً، فتمر رسالة ثانية في اللحظة نفسها.", "ضعه في أقصى الخارج. لو لفّته قناة لأضافت سطرها رغم الرفض."],
        rubric=["حقن الوقت", "عدم التمرير عند الرفض", "تحديث الوقت عند القبول فقط", "`is None` بدل القيمة المنطقية"],
        tests=[
            t("القبول والرفض", 'times = iter([0, 0.5, 1.0, 1.9, 2.0]); audit = AuditDecorator(ConsoleNotifier())\nr = RateLimitDecorator(audit, lambda: next(times))\nequal([len(r.send("A", str(i))) for i in range(5)], [1, 0, 1, 0, 1], "المقبول")\nequal(audit.log, ["A: 0", "A: 2", "A: 4"], "ما وصل إلى الداخل")'),
            t("الرفض لا يؤخر", 'times = iter([10, 10.6, 11.0]); r = RateLimitDecorator(ConsoleNotifier(), lambda: next(times))\nequal([len(r.send("A", "b")) for _ in range(3)], [1, 0, 1], "المقبول")'),
            t("فترة أخرى وغلافان مستقلان", 'now = [0]; clock = lambda: now[0]\na, b = RateLimitDecorator(ConsoleNotifier(), clock, 5), RateLimitDecorator(ConsoleNotifier(), clock, 5)\nequal((len(a.send("A", "x")), len(b.send("A", "x"))), (1, 1), "كل غلاف وعدّاده")\nnow[0] = 4.9\nequal(a.send("A", "x"), [], "قبل نهاية الفترة")'),
        ],
    ),
    dict(
        id="l6-wr-04", title="تدقيق يعرف النتيجة", kind="تغيير سلوك", level=2, topics=["behavior"], prelude="notifier",
        prompt=["من «مهمة 3»: غلاف المحاضرة يسجل قبل الإرسال، فلا يعرف هل نجح. اكتب `OutcomeAudit` يسجل بعده ويلتقط الفشل."],
        requirements=["`log` تحوي `ok <subject>` عند النجاح، و `failed <subject>` عند الفشل.", "الاستثناء يصل إلى المستدعي كما هو.", "النتيجة تُعاد دون تغيير."],
        hints=["استدعِ الداخل داخل `try`، وسجّل في `except` ثم `raise` وحدها.", "سطر النجاح يأتي بعد الاستدعاء لا قبله."],
        starter='''\
class OutcomeAudit(NotifierDecorator):
    def __init__(self, wrapped: Notifier) -> None:
        super().__init__(wrapped)
        self.log: list[str] = []

    def send(self, subject: str, message: str) -> list[str]:
        self.log.append(f"ok {subject}")
        return super().send(subject, message)
''',
        solution='''\
class OutcomeAudit(NotifierDecorator):
    def __init__(self, wrapped: Notifier) -> None:
        super().__init__(wrapped)
        self.log: list[str] = []

    def send(self, subject: str, message: str) -> list[str]:
        try:
            result = super().send(subject, message)
        except Exception:
            self.log.append(f"failed {subject}")
            raise
        self.log.append(f"ok {subject}")
        return result
''',
        alternatives=['''\
class OutcomeAudit(NotifierDecorator):
    def __init__(self, wrapped):
        super().__init__(wrapped)
        self.log = []

    def send(self, subject, message):
        status = "failed"
        try:
            result = self._wrapped.send(subject, message)
            status = "ok"
            return result
        finally:
            self.log.append(f"{status} {subject}")
'''],
        explain=["جواب المهمة: «قبل» تعني «طُلب الإرسال»، و «بعد» تعني «هذا ما حدث». لتدقيق الفشل نحتاج الثاني مع التقاط الاستثناء.", "`raise` وحدها تعيد رفع الاستثناء نفسه بتتبعه الأصلي. غلاف التدقيق لا يحق له أن يخفي الفشل."],
        rubric=["التسجيل بعد النداء", "تسجيل الفشل", "إعادة رفع الاستثناء", "إعادة النتيجة"],
        tests=[
            t("النجاح", 'a = OutcomeAudit(SMSDecorator(ConsoleNotifier()))\nequal((len(a.send("A", "b")), a.log), (2, ["ok A"]), "النتيجة والسجل")'),
            t("الفشل", 'class Down:\n    def send(self, s, m): raise OSError("x")\na = OutcomeAudit(Down())\nraises(OSError, a.send, "A", "b")\nequal(a.log, ["failed A"], "log")'),
        ],
    ),
    dict(
        id="l6-wr-05", title="تشفير يفهم العربية", kind="معالجة حالات حدية", level=2, topics=["data-source"], prelude="source",
        prompt=["`EncryptionDecorator` يفشل عند قراءة نص عربي. اكتب `UnicodeEncryption` يصلح ذلك مع بقاء الفكرة نفسها."],
        requirements=["round-trip يعيد أي نص حرفياً: عربي، ورموز، وفارغ.", "النص المخزن يبقى من أحرف ASCII ولا يساوي الأصل (لغير الفارغ).", "يعمل مع `CompressionDecorator` بالترتيبين."],
        hints=["ما نوع البيانات التي عكسناها عند الكتابة: نص أم بايتات؟", "اعكس الشيء نفسه عند القراءة، **قبل** فك UTF-8.", "`base64.b64decode(payload)[::-1].decode(\"utf-8\")`."],
        starter='''\
class UnicodeEncryption(DataSourceDecorator):
    def write(self, data: str) -> str:
        payload = base64.b64encode(data.encode("utf-8")[::-1]).decode("ascii")
        return super().write(payload)

    def read(self) -> str:
        payload = base64.b64decode(super().read()).decode("utf-8")
        return payload[::-1]
''',
        solution='''\
class UnicodeEncryption(DataSourceDecorator):
    def write(self, data: str) -> str:
        payload = base64.b64encode(data.encode("utf-8")[::-1]).decode("ascii")
        return super().write(payload)

    def read(self) -> str:
        return base64.b64decode(super().read())[::-1].decode("utf-8")
''',
        alternatives=['''\
class UnicodeEncryption(DataSourceDecorator):
    def write(self, data):
        return super().write(base64.b64encode(data[::-1].encode("utf-8")).decode("ascii"))

    def read(self):
        return base64.b64decode(super().read()).decode("utf-8")[::-1]
'''],
        explain=["الكتابة عكست **البايتات**، والقراءة حاولت فك UTF-8 وهي معكوسة ثم عكست **النص**. مع الإنجليزية كل حرف بايت واحد فلا يظهر الفرق.", "القاعدة: القراءة تنفّذ عكس كل خطوة بترتيب معكوس تماماً. البديل يعكس النص في الطرفين، وهو صحيح أيضاً."],
        rubric=["عكس الشيء نفسه في الاتجاهين", "ترتيب الخطوات عند القراءة", "اختبار بنص عربي"],
        tests=[
            t("نصوص متنوعة", 'for text in ("لينا، 100000", "Lina", "", "a\\nب\\t😀"):\n    s = UnicodeEncryption(FileDataSource()); s.write(text)\n    equal(s.read(), text, repr(text))'),
            t("المخزن مرمّز", 'f = FileDataSource(); UnicodeEncryption(f).write("سر")\nassert f.read().isascii() and "سر" not in f.read(), "النص المخزن يجب أن يكون ASCII ومرمّزاً"\nassert UnicodeEncryption(f).write("Lina") != "Lina", "النص خُزّن دون ترميز"'),
            t("مع الضغط بالترتيبين", 'text = "بيانات " * 20\nfor make in (lambda f: UnicodeEncryption(CompressionDecorator(f)), lambda f: CompressionDecorator(UnicodeEncryption(f))):\n    s = make(FileDataSource()); s.write(text); equal(s.read(), text, "round-trip")'),
        ],
    ),
    dict(
        id="l6-wr-06", title="ابنِ السلسلة من قائمة", kind="إضافة دالة", level=2, topics=["composition", "order"], prelude="notifier",
        prompt=["أسماء القنوات تأتي من ملف إعدادات. اكتب دالة تبني السلسلة وقت التشغيل."],
        requirements=["`build(base, names)`: أول اسم هو الأقرب إلى الأساس.", "الأسماء المدعومة: `email` و `sms` و `slack` و `facebook`، دون حساسية لحالة الأحرف.", "قائمة فارغة تعيد `base` نفسه، والاسم المجهول `ValueError`.", "إذا كان أحد الأسماء مجهولاً فلا يُنشأ أي غلاف."],
        hints=["قاموس من الاسم إلى الصنف يغني عن الشروط.", "حلقة تعيد إسناد المتغير نفسه: `chain = wrapper(chain)`.", "ترجم كل الأسماء إلى أصناف أولاً، ثم ابنِ."],
        starter='''\
CHANNELS = {"email": EmailDecorator}


def build(base: Notifier, names: list[str]) -> Notifier:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
CHANNELS = {
    "email": EmailDecorator,
    "sms": SMSDecorator,
    "slack": SlackDecorator,
    "facebook": FacebookDecorator,
}


def build(base: Notifier, names: list[str]) -> Notifier:
    unknown = [name for name in names if name.lower() not in CHANNELS]
    if unknown:
        raise ValueError(f"unknown channels: {unknown}")
    chain = base
    for name in names:
        chain = CHANNELS[name.lower()](chain)
    return chain
''',
        explain=["هذا ما تعنيه المقارنة في المحاضرة: التركيب ديناميكي وقت التشغيل. الوراثة لا تستطيع بناء صنف من قائمة إعدادات بهذه البساطة.", "التكرار مسموح: `[\"email\", \"email\"]` تعطي سطرين."],
        rubric=["قاموس بدل الشروط", "الترتيب الصحيح", "القائمة الفارغة", "التحقق قبل البناء"],
        tests=[
            t("الترتيب", 'equal([l.split()[0] for l in build(ConsoleNotifier(), ["sms", "Email", "SLACK", "facebook"]).send("A", "b")], ["[console]", "[sms]", "[email]", "[slack]", "[facebook]"], "الأسطر")'),
            t("قائمة فارغة وتكرار", 'base = ConsoleNotifier()\nassert build(base, []) is base, "القائمة الفارغة يجب أن تعيد الأساس نفسه"\nequal(len(build(base, ["sms", "sms"]).send("A", "b")), 3, "التكرار")'),
            t("اسم مجهول", 'raises(ValueError, build, ConsoleNotifier(), ["email", "fax"])'),
        ],
    ),
    dict(
        id="l6-wr-07", title="إعادة المحاولة", kind="تطبيق نمط", level=3, topics=["behavior"], prelude="notifier",
        prompt=["اكتب غلافاً يعيد المحاولة عند فشل الشبكة، دون أن يخفي الفشل النهائي."],
        requirements=["`RetryDecorator(wrapped, times)` تحاول حتى `times` مرات عند `OSError` فقط.", "بعد آخر محاولة فاشلة يصل الاستثناء الأخير إلى المستدعي.", "أي استثناء آخر يصل فوراً دون إعادة.", "`times` أقل من 1 يرفع `ValueError` عند الإنشاء."],
        hints=["كيف تعرف أنها المحاولة الأخيرة؟ `attempt == self._times`.", "داخل `except OSError`: إن كانت الأخيرة `raise`، وإلا أكمل الحلقة.", "`return` داخل `try` تنهي كل شيء عند النجاح."],
        starter='''\
class RetryDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier, times: int) -> None:
        super().__init__(wrapped)
        self._times = times

    def send(self, subject: str, message: str) -> list[str]:
        for _ in range(self._times):
            try:
                return super().send(subject, message)
            except Exception:
                pass
        return []
''',
        solution='''\
class RetryDecorator(NotifierDecorator):
    def __init__(self, wrapped: Notifier, times: int) -> None:
        super().__init__(wrapped)
        if times < 1:
            raise ValueError("times must be at least 1")
        self._times = times

    def send(self, subject: str, message: str) -> list[str]:
        for attempt in range(1, self._times + 1):
            try:
                return super().send(subject, message)
            except OSError:
                if attempt == self._times:
                    raise
        raise AssertionError("unreachable")
''',
        alternatives=['''\
class RetryDecorator(NotifierDecorator):
    def __init__(self, wrapped, times):
        super().__init__(wrapped)
        if times <= 0:
            raise ValueError("times")
        self.times = times

    def send(self, subject, message):
        left = self.times
        while True:
            try:
                return self._wrapped.send(subject, message)
            except OSError:
                left -= 1
                if left == 0:
                    raise
'''],
        explain=["الكود الأولي يخفي كل شيء: خطأ برمجي مثل `TypeError` يُعاد ثلاث مرات ثم يعود `[]` كأن الرسالة أُرسلت.", "موضع الغلاف مهم: إذا كان خارج قناة نجحت سابقاً فستُرسل مرتين. ضعه حول القناة المتقلبة وحدها."],
        rubric=["التقاط `OSError` فقط", "رفع الاستثناء الأخير", "التوقف عند النجاح", "تحقق المُنشئ"],
        tests=[
            t("النجاح بعد فشل", '''\
class Flaky:
    def __init__(self, bad): self.bad, self.calls = bad, 0
    def send(self, s, m):
        self.calls += 1
        if self.calls <= self.bad: raise OSError(f"try {self.calls}")
        return ["ok"]
f = Flaky(2)
equal((RetryDecorator(f, 3).send("A", "b"), f.calls), (["ok"], 3), "بعد فشلين")
g = Flaky(0)
equal((RetryDecorator(g, 3).send("A", "b"), g.calls), (["ok"], 1), "نجاح فوري")'''),
            t("الفشل النهائي يصل", '''\
class Down:
    calls = 0
    def send(self, s, m):
        self.calls += 1
        raise OSError(f"try {self.calls}")
d = Down()
try:
    RetryDecorator(d, 2).send("A", "b")
    raise AssertionError("كان يجب أن يصل الاستثناء")
except OSError as error:
    equal((str(error), d.calls), ("try 2", 2), "آخر استثناء")'''),
            t("استثناء آخر فوراً", '''\
class Bug:
    calls = 0
    def send(self, s, m):
        self.calls += 1
        raise TypeError("bug")
b = Bug()
raises(TypeError, RetryDecorator(b, 5).send, "A", "b")
equal(b.calls, 1, "عدد المحاولات")
raises(ValueError, RetryDecorator, b, 0)'''),
        ],
    ),
    dict(
        id="l6-wr-08", title="كشف التلف", kind="إضافة تحقق", level=3, topics=["data-source"], prelude="source",
        prompt=["اكتب غلاف بيانات يضيف طول النص عند الكتابة، ويتحقق منه عند القراءة."],
        requirements=["`LengthDecorator.write(\"abc\")` تمرر إلى الداخل النص `3:abc`.", "`read()` تعيد النص الأصلي، ولو احتوى على `:` أو كان فارغاً.", "إذا لم يطابق الطول، أو غابت البادئة، يُرفع `ValueError`.", "يعمل مع الضغط والتشفير."],
        hints=["`payload.partition(\":\")` تقسم عند أول نقطتين فقط.", "`int(\"abc\")` ترفع `ValueError` وحدها.", "قارن `len(text)` بالعدد المقروء قبل الإعادة."],
        starter='''\
class LengthDecorator(DataSourceDecorator):
    def write(self, data: str) -> str:
        # أكمل
        return super().write(data)

    def read(self) -> str:
        # أكمل
        return super().read()
''',
        solution='''\
class LengthDecorator(DataSourceDecorator):
    def write(self, data: str) -> str:
        return super().write(f"{len(data)}:{data}")

    def read(self) -> str:
        header, separator, data = super().read().partition(":")
        if not separator or not header.isdigit() or int(header) != len(data):
            raise ValueError("stored data is damaged")
        return data
''',
        explain=["`split(\":\")` تنكسر عند نص يحوي نقطتين. `partition` تقسم مرة واحدة وتعيد ثلاثة أجزاء دائماً.", "كل غلاف يعكس ما فعله هو: أضاف بادئة فيحذف بادئة، ولا يهتم بما فعله غيره."],
        rubric=["عكس دقيق", "التقسيم مرة واحدة", "كشف التلف", "الحفاظ على العقد النصي"],
        tests=[
            t("الصيغة والعودة", 'f = FileDataSource(); s = LengthDecorator(f)\nfor text in ("abc", "", "a:b:c", "لينا", "12:x"):\n    s.write(text); equal(f.read(), f"{len(text)}:{text}", "المخزن"); equal(s.read(), text, "القراءة")'),
            t("كشف التلف", 'f = FileDataSource(); s = LengthDecorator(f)\nfor bad in ("5:abc", "2:abc", "abc", "", "x:abc", "-3:abc"):\n    f.write(bad); raises(ValueError, s.read)'),
            t("مع أغلفة أخرى", 'for make in (lambda f: LengthDecorator(CompressionDecorator(f)), lambda f: CompressionDecorator(LengthDecorator(f)), lambda f: LengthDecorator(EncryptionDecorator(f))):\n    s = make(FileDataSource()); s.write("Name:Lina"); equal(s.read(), "Name:Lina", "round-trip")'),
        ],
    ),
    dict(
        id="l6-wr-09", title="من أصناف متفجرة إلى أغلفة", kind="تحسين تصميم", level=2, topics=["composition"], prelude="",
        prompt=["لكل تركيبة تقرير صنف مستقل. أعد التصميم بحيث تُركَّب الإضافات بحرية."],
        requirements=["`Report(text)` أساس له `render()` تعيد النص.", "`Titled(inner, title)` تضيف سطر العنوان قبل المحتوى.", "`Bordered(inner)` تضيف سطراً من ثلاث شرطات `---` قبل المحتوى وبعده.", "`Numbered(inner)` ترقّم كل سطر من ناتج الداخل: `1. ...`."],
        hints=["كل غلاف يحفظ `inner` ويستدعي `self.inner.render()`.", "الترقيم: `enumerate(text.split(\"\\n\"), 1)`.", "لا يحتاج أي غلاف إلى معرفة نوع ما بداخله."],
        starter='''\
class Report:
    def __init__(self, text: str) -> None:
        self.text = text

    def render(self) -> str:
        return self.text


class TitledReport(Report):
    def render(self) -> str:
        return "Title\\n" + self.text


class TitledBorderedReport(Report):
    def render(self) -> str:
        return "---\\nTitle\\n" + self.text + "\\n---"
''',
        solution='''\
class Report:
    def __init__(self, text: str) -> None:
        self.text = text

    def render(self) -> str:
        return self.text


class ReportDecorator:
    def __init__(self, inner) -> None:
        self._inner = inner

    def render(self) -> str:
        return self._inner.render()


class Titled(ReportDecorator):
    def __init__(self, inner, title: str) -> None:
        super().__init__(inner)
        self._title = title

    def render(self) -> str:
        return f"{self._title}\\n{super().render()}"


class Bordered(ReportDecorator):
    def render(self) -> str:
        return f"---\\n{super().render()}\\n---"


class Numbered(ReportDecorator):
    def render(self) -> str:
        lines = super().render().split("\\n")
        return "\\n".join(f"{number}. {line}" for number, line in enumerate(lines, 1))
''',
        explain=["ثلاثة أغلفة تغطي كل التركيبات والترتيبات، بدل صنف لكل واحدة.", "`Bordered(Titled(r))` تضع العنوان داخل الإطار، و `Titled(Bordered(r))` تضعه فوقه. بالوراثة كنا سنحتاج صنفين."],
        rubric=["الأغلفة بالواجهة نفسها", "التفويض إلى الداخل", "عدم فحص الأنواع", "عمل كل الترتيبات"],
        tests=[
            t("كل غلاف وحده", 'r = Report("a\\nb")\nequal(r.render(), "a\\nb", "الأساس")\nequal(Titled(r, "T").render(), "T\\na\\nb", "Titled")\nequal(Bordered(r).render(), "---\\na\\nb\\n---", "Bordered")\nequal(Numbered(r).render(), "1. a\\n2. b", "Numbered")'),
            t("الترتيب يغيّر النتيجة", 'r = Report("a")\nequal(Bordered(Titled(r, "T")).render(), "---\\nT\\na\\n---", "الإطار خارجي")\nequal(Titled(Bordered(r), "T").render(), "T\\n---\\na\\n---", "العنوان خارجي")\nequal(Numbered(Titled(r, "T")).render(), "1. T\\n2. a", "الترقيم خارجي")'),
            t("أساس من نوع آخر", 'class Other:\n    def render(self): return "x"\nequal(Bordered(Other()).render(), "---\\nx\\n---", "أي كائن له render")'),
        ],
    ),
    dict(
        id="l6-wr-10", title="اكشف طبقات السلسلة", kind="إكمال دوال", level=2, topics=["delegation"], prelude="notifier",
        prompt=["اكتب دالتين لفحص سلسلة جاهزة عند تتبع الأعطال."],
        requirements=["`layers(notifier)` تعيد أسماء الأصناف من الخارج إلى الداخل، والأساس آخرها.", "`find_layer(notifier, kind)` تعيد أول غلاف من النوع المطلوب، أو `None`.", "تعملان على أساس بلا أغلفة."],
        hints=["كل غلاف يحمل ما بداخله في `_wrapped`، والأساس لا يملكه.", "`getattr(layer, \"_wrapped\", None)` تعطي `None` عند الأساس.", "حلقة `while layer is not None`."],
        starter='''\
def layers(notifier: Notifier) -> list[str]:
    return [type(notifier).__name__, type(notifier._wrapped).__name__]


def find_layer(notifier: Notifier, kind: type):
    # اكتب جسم الدالة
    pass
''',
        solution='''\
def walk(notifier: Notifier):
    layer = notifier
    while layer is not None:
        yield layer
        layer = getattr(layer, "_wrapped", None)


def layers(notifier: Notifier) -> list[str]:
    return [type(layer).__name__ for layer in walk(notifier)]


def find_layer(notifier: Notifier, kind: type):
    return next((layer for layer in walk(notifier) if isinstance(layer, kind)), None)
''',
        alternatives=['''\
def layers(notifier):
    names = [type(notifier).__name__]
    if hasattr(notifier, "_wrapped"):
        names += layers(notifier._wrapped)
    return names

def find_layer(notifier, kind):
    if isinstance(notifier, kind):
        return notifier
    if hasattr(notifier, "_wrapped"):
        return find_layer(notifier._wrapped, kind)
'''],
        explain=["`find_layer(chain, AuditDecorator).log` تصل إلى سجل مدفون داخل السلسلة، وهي مشكلة رأيتها في سؤال «أين اختفى السجل؟».", "الحاجة المتكررة إلى هذه الدالة علامة تحذير: ربما كان عليك الاحتفاظ بمرجع للغلاف عند بنائه."],
        rubric=["المرور حتى الأساس", "التوقف الصحيح", "إعادة `None`", "عمل الدالة على الأساس وحده"],
        tests=[
            t("layers", 'equal(layers(SMSDecorator(AuditDecorator(EmailDecorator(ConsoleNotifier())))), ["SMSDecorator", "AuditDecorator", "EmailDecorator", "ConsoleNotifier"], "سلسلة")\nequal(layers(ConsoleNotifier()), ["ConsoleNotifier"], "الأساس وحده")'),
            t("find_layer", 'audit = AuditDecorator(ConsoleNotifier()); chain = SMSDecorator(EmailDecorator(audit)); base = audit._wrapped\nassert find_layer(chain, AuditDecorator) is audit and find_layer(chain, ConsoleNotifier) is base\nequal(find_layer(chain, SlackDecorator), None, "غير موجود")\nassert find_layer(chain, NotifierDecorator) is chain, "أول غلاف من الخارج"'),
        ],
    ),
]
