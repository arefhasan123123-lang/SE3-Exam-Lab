"""تصحيح الأخطاء — المحاضرة 3."""

from ..helpers import t

BUGS = [
    dict(
        id="l3-bug-01", title="منشئ لا يُحمَّل", category="أخطاء الصياغة", level=1, topics=["factory-method"], prelude="notify",
        goal="يجب أن يُحمَّل الملف، ويرسل `FaxCreator` الرسالة بصيغة `FAX to ...`.",
        code='''\
class FaxNotification(Notification):
    def send(self, message: str) -> str:
        return f"FAX to {self.recipient}: {message}"


class FaxCreator(NotificationCreator)  #!
    def create(self, recipient: str) -> Notification:
        return FaxNotification(recipient)
''',
        fix=[("class FaxCreator(NotificationCreator)\n", "class FaxCreator(NotificationCreator):\n")],
        demo='print(FaxCreator().notify("011", "hi"))', shows="SyntaxError",
        explain=["سطر `class` يحتاج نقطتين في نهايته، مثل `def` و `if` و `for` و `with` و `try`.", "رقم السطر في رسالة الخطأ قد يشير إلى السطر نفسه أو الذي يليه، فافحص السطرين."],
        rubric=["تحديد السطر", "إضافة `:`"],
        tests=[t("القناة تعمل", 'equal(FaxCreator().notify("011", "hi"), "FAX to 011: hi", "notify")'), t("النوع صحيح", 'assert isinstance(FaxCreator().create("1"), FaxNotification)')],
    ),
    dict(
        id="l3-bug-02", title="إعدادات تنسى", category="تطبيق نمط", level=2, topics=["singleton"], prelude="",
        goal="كل نداء `Settings()` يعيد الكائن نفسه بتعديلاته السابقة.",
        code='''\
class Settings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._ready = False
        return cls._instance

    def __init__(self):  #~
        self.values = {"lang": "ar"}  #!
        self._ready = True

    def set(self, key, value):
        self.values[key] = value
''',
        fix=[('        self.values = {"lang": "ar"}\n', '        if self._ready:\n            return\n        self.values = {"lang": "ar"}\n')],
        demo='Settings().set("lang", "en")\nprint(Settings().values["lang"])', shows="ar",
        explain=["العلامة `_ready` تُكتب ولا يقرؤها أحد. `__init__` تعمل مع كل نداء فتعيد القاموس إلى قيمه الأولى.", "الكائن فعلاً واحد: `Settings() is Settings()` صحيحة، ولهذا يمر اختبار الهوية ولا يكشف الخلل."],
        rubric=["ملاحظة أن `__init__` تتكرر", "الخروج المبكر إذا كان مهيأ", "اختبار يكشف ضياع القيمة"],
        tests=[t("التعديل يبقى", 'Settings().set("lang", "en"); Settings().set("x", 1)\nequal(Settings().values, {"lang": "en", "x": 1}, "values")'), t("كائن واحد", "assert Settings() is Settings()"), t("القيمة الافتراضية", 'equal(Settings().values["lang"], "ar", "lang")')],
    ),
    dict(
        id="l3-bug-03", title="النداء الثاني فارغ", category="تطبيق نمط", level=2, topics=["singleton"], prelude="",
        goal="`Cache()` تعيد النسخة الوحيدة في كل نداء.",
        code='''\
class Cache:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.items = {}
            return cls._instance  #!
''',
        fix=[("            return cls._instance", "        return cls._instance")],
        demo='print(type(Cache()).__name__, type(Cache()).__name__)', shows="Cache NoneType",
        explain=["`return` داخل `if`، فلا تُنفَّذ إلا في النداء الأول. بعدها تنتهي الدالة دون قيمة وتعود `None`.", "الخطأ يظهر بعيداً عن مكانه: `AttributeError: 'NoneType' object has no attribute 'items'` عند من استخدم الكائن."],
        rubric=["تحديد المسافة البادئة", "إخراج `return`", "تفسير `None`"],
        tests=[t("النداءات اللاحقة", 'first = Cache(); first.items["a"] = 1\nassert Cache() is first, "النداء الثاني لم يُعد النسخة"\nequal(Cache().items, {"a": 1}, "items")')],
    ),
    dict(
        id="l3-bug-04", title="نسخة وحيدة لكل نداء", category="البرمجة الكائنية", level=3, topics=["singleton"], prelude="",
        goal="كل نداء يعيد الكائن نفسه.",
        code='''\
class Registry:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            instance = super().__new__(cls)
            instance.names = []
            instance._instance = instance  #!
            return instance  #~
        return cls._instance
''',
        fix=[("            instance._instance = instance\n            return instance\n", "            cls._instance = instance\n")],
        demo='a, b = Registry(), Registry()\na.names.append("x")\nprint(a is b, b.names)', shows="False []",
        explain=["الإسناد `instance._instance` يضع المرجع على الكائن الجديد، والصنف ما زال يحمل `None`. كل نداء يرى `None` فينشئ من جديد.", "القراءة `cls._instance` والكتابة يجب أن تكونا على المكان نفسه: الصنف."],
        rubric=["التمييز بين حقل الكائن وحقل الصنف", "الإسناد إلى `cls`", "مثال بنداءين"],
        tests=[t("كائن واحد", 'a, b = Registry(), Registry()\nassert a is b, "كائنان مختلفان"\na.names.append("x"); equal(Registry().names, ["x"], "names")')],
    ),
    dict(
        id="l3-bug-05", title="كائن لا يُستدعى", category="أخطاء وقت التنفيذ", level=1, topics=["simple-factory"], prelude="shapes3",
        goal="`create(\"circle\", 3)` تعيد دائرة نصف قطرها 3.",
        code='''\
class MiniFactory:
    _shapes = {
        "CIRCLE": Circle(1),  #!
        "SQUARE": Square,
    }

    def create(self, kind: str, *args: float) -> Shape:
        return self._shapes[kind.upper()](*args)  #~
''',
        fix=[('"CIRCLE": Circle(1),', '"CIRCLE": Circle,')],
        demo='print(MiniFactory().create("circle", 3).radius)', shows="'Circle' object is not callable",
        explain=["القيمة في الجدول يجب أن تكون الصنف نفسه، فهو ما يمكن استدعاؤه لإنشاء كائن. الأقواس أنشأت دائرة جاهزة، والكائن لا يُستدعى.", "الجدول يعمل مع المربع ويفشل مع الدائرة، فاختبر كل مدخل فيه."],
        rubric=["تحديد مدخل الجدول", "إزالة الأقواس", "شرح الفرق بين الصنف والكائن"],
        tests=[t("الدائرة", 'equal(MiniFactory().create("circle", 3).radius, 3, "radius")\nassert MiniFactory().create("circle", 1) is not MiniFactory().create("circle", 1)'), t("المربع", 'equal(MiniFactory().create("Square", 2).area(), 4, "area")')],
    ),
    dict(
        id="l3-bug-06", title="خطأ يختبئ في None", category="الاستثناءات", level=2, topics=["simple-factory"], prelude="shapes3",
        goal="النوع المجهول يُرفض فوراً بـ `ValueError` من المصنع نفسه.",
        code='''\
class SoftFactory(ShapeFactory):
    def create(self, kind: str, *args: float) -> Shape:
        try:
            return super().create(kind, *args)
        except ValueError:  #~
            return None  #!


def total_area(factory: ShapeFactory, specs) -> float:
    return sum(factory.create(kind, *sizes).area() for kind, *sizes in specs)
''',
        fix=[('''\
        try:
            return super().create(kind, *args)
        except ValueError:
            return None
''', '''\
        return super().create(kind, *args)
''')],
        alternatives=['''\
SoftFactory = ShapeFactory


def total_area(factory, specs):
    return sum(factory.create(kind, *sizes).area() for kind, *sizes in specs)
'''],
        demo='''\
try:
    print(total_area(SoftFactory(), [("square", 2), ("hexagon", 1)]))
except ValueError as error:
    print("ValueError:", error)''', shows="'NoneType' object has no attribute 'area'",
        explain=["المصنع أخفى السبب وأعاد `None`، فانفجر البرنامج في دالة أخرى برسالة لا تذكر الشكل المجهول.", "قاعدة: إذا لم تستطع معالجة الخطأ حقاً فدعه يمر. إعادة `None` ليست معالجة."],
        rubric=["تحديد ابتلاع الاستثناء", "حذف الالتقاط", "شرح بُعد العَرَض عن السبب"],
        tests=[t("النوع المجهول والبعد الخاطئ", 'raises(ValueError, SoftFactory().create, "hexagon", 1)\nraises(ValueError, SoftFactory().create, "square", 0)'), t("المجموع السليم", 'equal(total_area(SoftFactory(), [("square", 2), ("rectangle", 2, 3)]), 10, "المجموع")')],
    ),
    dict(
        id="l3-bug-07", title="كل القنوات بريد", category="تطبيق نمط", level=2, topics=["factory-method"], prelude="notify",
        goal="الأب ينسّق الخطوات فقط، وكل منشئ فرعي يقرر نوع المنتج.",
        code='''\
class Announcer(ABC):
    @abstractmethod
    def create(self, recipient: str) -> Notification: ...

    def announce(self, recipient: str, message: str) -> str:
        notification = EmailNotification(recipient)  #!
        return notification.send(message.strip())


class PushAnnouncer(Announcer):
    def create(self, recipient: str) -> Notification:
        return PushNotification(recipient)
''',
        fix=[("notification = EmailNotification(recipient)", "notification = self.create(recipient)")],
        demo='print(PushAnnouncer().announce("phone-1", " exam "))', shows="EMAIL to phone-1",
        explain=["الأب أنشأ منتجاً ملموساً، فصارت `create` في الأبناء كوداً ميتاً لا يستدعيه أحد.", "علامة سريعة: إذا رأيت في الأب اسم صنف ملموس للمنتج فالنمط مكسور."],
        rubric=["تحديد الإنشاء المباشر", "استخدام `self.create`", "شرح أن الابن يقرر النوع"],
        tests=[
            t("القناة الصحيحة", 'equal(PushAnnouncer().announce("p", " hi "), "PUSH to p: hi", "announce")'),
            t("منشئ جديد", 'class S(Announcer):\n    def create(self, r): return SMSNotification(r)\nequal(S().announce("1", "x"), "SMS to 1: x", "منشئ جديد")'),
        ],
    ),
    dict(
        id="l3-bug-08", title="مصنع يتهم البريء", category="الاستثناءات", level=3, topics=["simple-factory"], prelude="",
        goal="«نوع مجهول» تُقال فقط عندما لا يكون النوع في الجدول. أخطاء المُنشئ تصل كما هي.",
        code='''\
class Report:
    def __init__(self, options: dict) -> None:
        self.title = options["title"]


class ReportFactory:
    _kinds = {"report": Report}

    def create(self, kind: str, options: dict) -> Report:
        try:
            return self._kinds[kind](options)  #!
        except KeyError as exc:
            raise ValueError(f"unknown kind: {kind}") from exc
''',
        fix=[('''\
        try:
            return self._kinds[kind](options)
        except KeyError as exc:
            raise ValueError(f"unknown kind: {kind}") from exc
''', '''\
        try:
            report_class = self._kinds[kind]
        except KeyError as exc:
            raise ValueError(f"unknown kind: {kind}") from exc
        return report_class(options)
''')],
        alternatives=['''\
class Report:
    def __init__(self, options):
        self.title = options["title"]


class ReportFactory:
    _kinds = {"report": Report}

    def create(self, kind, options):
        if kind not in self._kinds:
            raise ValueError(f"unknown kind: {kind}")
        return self._kinds[kind](options)
'''],
        demo='''\
try:
    ReportFactory().create("report", {})
except Exception as error:
    print(type(error).__name__, error)''', shows="unknown kind: report",
        explain=["السطر داخل `try` يفعل شيئين: يبحث في الجدول، ثم ينشئ الكائن. نقص `title` يرفع `KeyError` أيضاً، فيُترجم إلى رسالة كاذبة.", "اجعل كتلة `try` أصغر ما يمكن: العملية التي تتوقع فشلها فقط. كود المحاضرة يفعل ذلك في `ShapeFactory`."],
        rubric=["ملاحظة مصدرين لـ `KeyError`", "فصل البحث عن الإنشاء", "ذكر قاعدة تصغير `try`"],
        tests=[
            t("خطأ المُنشئ يصل كما هو", 'raises(KeyError, ReportFactory().create, "report", {})'),
            t("النوع المجهول", 'raises(ValueError, ReportFactory().create, "blob", {"title": "x"})'),
            t("الحالة السليمة", 'equal(ReportFactory().create("report", {"title": "T"}).title, "T", "title")'),
        ],
    ),
    dict(
        id="l3-bug-09", title="سباق بعد الانتظار", category="ترتيب التعليمات", level=3, topics=["locking"], prelude="",
        goal="لا تُنشأ إلا نسخة واحدة حتى لو أنشأها خيط آخر أثناء انتظار القفل.",
        code='''\
class Pool:
    _instance = None
    created = 0
    lock = None

    @classmethod
    def get(cls):
        if cls._instance is None:
            with cls.lock:
                cls.created += 1  #!
                cls._instance = object()  #~
        return cls._instance


class BusyLock:
    """Simulates another thread that creates the instance while we wait."""

    def __init__(self, other_thread_wins):
        self.other_thread_wins = other_thread_wins

    def __enter__(self):
        if self.other_thread_wins:
            Pool.created += 1
            Pool._instance = "made by the other thread"

    def __exit__(self, *_):
        return False
''',
        fix=[('''\
                cls.created += 1
                cls._instance = object()
''', '''\
                if cls._instance is None:
                    cls.created += 1
                    cls._instance = object()
''')],
        demo='Pool.lock = BusyLock(True)\nPool.get()\nprint("instances:", Pool.created)', shows="instances: 2",
        explain=["بين التحقق الخارجي والحصول على القفل قد يمر وقت. الخيط الآخر أنشأ النسخة أثناء انتظارنا، ونحن لم نسأل من جديد.", "التحقق المزدوج: خارجي للسرعة، وداخلي للصحة. هذا سؤال الأتمتة 21 في صورة كود."],
        rubric=["ملاحظة غياب التحقق الداخلي", "إضافته تحت القفل", "شرح سيناريو الانتظار"],
        tests=[
            t("خيط آخر سبقنا", 'Pool.lock = BusyLock(True)\nequal(Pool.get(), "made by the other thread", "النسخة")\nequal(Pool.created, 1, "عدد النسخ")'),
            t("دون منافس", 'Pool.lock = BusyLock(False)\na = Pool.get()\nassert a is not None and Pool.get() is a\nequal(Pool.created, 1, "عدد النسخ")'),
        ],
    ),
    dict(
        id="l3-bug-10", title="منتج بلا عودة", category="أخطاء وقت التنفيذ", level=1, topics=["factory-method"], prelude="notify",
        goal="`notify` تعيد نص الإرسال.",
        code='''\
class TelegramNotification(Notification):
    def send(self, message: str) -> str:
        return f"TELEGRAM to {self.recipient}: {message}"


class TelegramCreator(NotificationCreator):
    def create(self, recipient: str) -> Notification:
        TelegramNotification(recipient)  #!
''',
        fix=[("        TelegramNotification(recipient)\n", "        return TelegramNotification(recipient)\n")],
        demo='print(TelegramCreator().notify("lina", "hi"))', shows="'NoneType' object has no attribute 'send'",
        explain=["الكائن أُنشئ ثم ضاع. الدالة التي لا تصل إلى `return` تعيد `None`، والأب حاول استدعاء `send` عليها.", "التلميح `-> Notification` لا يفرض شيئاً وقت التشغيل."],
        rubric=["تحديد السطر", "إضافة `return`", "ربط الرسالة بالسبب"],
        tests=[t("الإرسال", 'equal(TelegramCreator().notify("lina", "hi"), "TELEGRAM to lina: hi", "notify")')],
    ),
]
