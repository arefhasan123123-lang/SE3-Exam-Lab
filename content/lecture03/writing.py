"""كتابة وتعديل الأكواد — المحاضرة 3."""

from ..helpers import t

WRITING = [
    dict(
        id="l3-wr-01", title="قناة WhatsApp", kind="تطبيق نمط", level=1, topics=["factory-method"], prelude="notify",
        prompt=["من «مهمة 2» في المحاضرة: أضف قناة جديدة بنمط Factory Method دون تعديل أي صنف موجود."],
        requirements=["`WhatsAppNotification.send(message)` تعيد `WHATSAPP to <recipient>: <message>`.", "`WhatsAppCreator` منشئ يعمل مع `notify` الموروثة كما هي."],
        hints=["كم صنفاً يحتاج Factory Method لكل قناة؟ راجع سؤال الأتمتة 30.", "انسخ شكل `SMSNotification` و `SMSCreator`: المنتج يعيد النص، والمنشئ يعيد المنتج."],
        starter='''\
class WhatsAppNotification(Notification):
    # أكمل المنتج
    pass


# أضف المنشئ هنا
''',
        solution='''\
class WhatsAppNotification(Notification):
    def send(self, message: str) -> str:
        return f"WHATSAPP to {self.recipient}: {message}"


class WhatsAppCreator(NotificationCreator):
    def create(self, recipient: str) -> Notification:
        return WhatsAppNotification(recipient)
''',
        explain=["لم نكتب `notify`، فهي موروثة وتستدعي `self.create` الخاصة بنا.", "إجابة سؤال المهمة: ملف جديد واحد، ولا تعديل على العميل الذي يستقبل منشئاً. الاستثناء هو `send_notification` لأنها مصنع بسيط، ويحتاج قاموسها سطراً."],
        rubric=["المنتج يرث `Notification` وينفّذ `send`", "المنشئ يرث `NotificationCreator` وينفّذ `create`", "`create` تعيد الكائن", "صيغة النص صحيحة"],
        tests=[
            t("الإرسال عبر notify الموروثة", 'equal(WhatsAppCreator().notify("0999", "hi"), "WHATSAPP to 0999: hi", "notify")'),
            t("المنشئ يعيد المنتج الصحيح", 'product = WhatsAppCreator().create("0999")\nassert isinstance(product, WhatsAppNotification) and isinstance(product, Notification), "create يجب أن تعيد WhatsAppNotification"\nassert isinstance(WhatsAppCreator(), NotificationCreator), "المنشئ يجب أن يرث من NotificationCreator"\nassert "notify" not in vars(WhatsAppCreator), "لا حاجة لإعادة كتابة notify"'),
        ],
    ),
    dict(
        id="l3-wr-02", title="سجل أحداث بنسخة واحدة", kind="تطبيق نمط", level=2, topics=["singleton"], prelude="",
        prompt=["اكتب الصنف `EventLog` كـ Singleton (دون خيوط في هذا التمرين)."],
        requirements=["`EventLog()` تعيد الكائن نفسه دائماً.", "`add(text)` تضيف حدثاً، و `events` قائمة الأحداث.", "نداء `EventLog()` ثانية لا يمسح الأحداث.", "`EventLog.reset()` دالة صنف تجعل النداء التالي ينشئ كائناً جديداً فارغاً."],
        hints=["التحكم في عدد الكائنات يكون في `__new__` لا في `__init__`.", "`__init__` ستُستدعى مع كل نداء. كيف تعرف أن الكائن مهيأ من قبل؟", "يمكنك إنشاء القائمة داخل `__new__` عند الإنشاء الأول والاستغناء عن `__init__`."],
        starter='''\
class EventLog:
    _instance = None

    def __init__(self) -> None:
        self.events: list[str] = []

    def add(self, text: str) -> None:
        self.events.append(text)
''',
        solution='''\
class EventLog:
    _instance = None

    def __new__(cls) -> "EventLog":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self.events: list[str] = []
        self._initialized = True

    def add(self, text: str) -> None:
        self.events.append(text)

    @classmethod
    def reset(cls) -> None:
        cls._instance = None
''',
        alternatives=['''\
class EventLog:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = object.__new__(cls)
            cls._instance.events = []
        return cls._instance

    def add(self, text):
        self.events.append(text)

    @classmethod
    def reset(cls):
        cls._instance = None
'''],
        explain=["`super().__new__(cls)` تنشئ كائناً خاماً، ونحن نقرر هل نستدعيها أم نعيد القديم.", "العلامة `_initialized` تُكتب على **الكائن** وليس على الصنف، فبعد `reset` يبدأ الكائن الجديد بعلامة خاطئة ويُهيأ بشكل صحيح.", "الحل البديل ينشئ القائمة داخل `__new__` فلا يحتاج علامة، لأنه لا توجد `__init__` تُعاد."],
        rubric=["`__new__` تعيد الكائن المحفوظ", "حماية التهيئة", "`reset` دالة صنف", "عدم مشاركة القائمة بين كائنين بعد `reset`"],
        tests=[
            t("كائن واحد", 'assert EventLog() is EventLog(), "النداءان أعادا كائنين مختلفين"'),
            t("الأحداث لا تُمسح", 'EventLog().add("a"); EventLog().add("b")\nequal(EventLog().events, ["a", "b"], "events")'),
            t("reset تبدأ من جديد", 'old = EventLog(); old.add("a"); EventLog.reset(); new = EventLog()\nassert new is not old, "بعد reset يجب إنشاء كائن جديد"\nequal((new.events, old.events), ([], ["a"]), "القوائم بعد reset")'),
        ],
    ),
    dict(
        id="l3-wr-03", title="إعدادات تُحقن", kind="تحسين تصميم", level=2, topics=["global-state"], prelude="",
        prompt=["من «مهمة 1»: حوّل الإعدادات إلى كائن عادي يُمرَّر كمعامل، مع نقطة واحدة تنشئ النسخة الافتراضية للتطبيق."],
        requirements=["`Config(values)` كائن عادي: كل نداء ينشئ كائناً مستقلاً، وينسخ القاموس الممرر.", "`get(key, default=None)` و `set(key, value)`.", "`default_config()` تعيد الكائن نفسه في كل نداء، وتنشئه عند أول طلب فقط.", "`Mailer(config)` تقرأ `sender` من الإعدادات الممررة إليها، ولا تستدعي `default_config` داخلها."],
        hints=["احذف `__new__` كلياً، فالصنف لم يعد مسؤولاً عن عدد نسخه.", "`default_config` يمكن أن تستخدم متغيراً على مستوى الملف، أو `functools.lru_cache(maxsize=None)`.", "في `Mailer.__init__` احفظ المعامل في `self.config`."],
        starter='''\
class Config:
    _instance = None

    def __new__(cls, values=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, values=None):
        self._values = values or {}


class Mailer:
    def send(self, text: str) -> str:
        return f"{Config()._values.get('sender')}: {text}"
''',
        solution='''\
class Config:
    def __init__(self, values: dict | None = None) -> None:
        self._values = dict(values or {})

    def get(self, key: str, default=None):
        return self._values.get(key, default)

    def set(self, key: str, value) -> None:
        self._values[key] = value


_default: Config | None = None


def default_config() -> Config:
    global _default
    if _default is None:
        _default = Config({"sender": "noreply"})
    return _default


class Mailer:
    def __init__(self, config: Config) -> None:
        self.config = config

    def send(self, text: str) -> str:
        return f"{self.config.get('sender')}: {text}"
''',
        alternatives=['''\
from functools import lru_cache

class Config:
    def __init__(self, values=None):
        self.data = {**(values or {})}
    def get(self, key, default=None):
        return self.data[key] if key in self.data else default
    def set(self, key, value):
        self.data[key] = value

@lru_cache(maxsize=None)
def default_config():
    return Config({"sender": "app"})

class Mailer:
    def __init__(self, config):
        self._config = config
    def send(self, text):
        return self._config.get("sender") + ": " + text
'''],
        explain=["«نسخة واحدة» صارت قراراً في نقطة التشغيل، والصنف نفسه بسيط.", "توقيع `Mailer(config)` يعلن اعتماده صراحة، فلا مفاجآت في الاختبار.", "`dict(values or {})` تنسخ القاموس. دون النسخ يستطيع المستدعي تغيير الإعدادات من الخارج."],
        rubric=["`Config` دون `__new__`", "نسخ القاموس", "`default_config` تنشئ مرة واحدة", "`Mailer` تستقبل الإعدادات"],
        tests=[
            t("كائنات مستقلة ونسخ القاموس", 'values = {"a": 1}; x, y = Config(values), Config()\nassert x is not y, "كل Config يجب أن يكون كائناً مستقلاً"\nvalues["a"] = 9; x.set("b", 2)\nequal((x.get("a"), x.get("b"), y.get("b"), y.get("z", 7)), (1, 2, None, 7), "القيم")'),
            t("default_config كائن واحد", 'assert default_config() is default_config(), "default_config يجب أن تعيد الكائن نفسه"\nassert isinstance(default_config(), Config), "يجب أن تعيد Config"'),
            t("Mailer تستخدم الممرر فقط", 'equal(Mailer(Config({"sender": "lab"})).send("hi"), "lab: hi", "send")\nequal(Mailer(Config({"sender": "x"})).send("hi"), "x: hi", "مرسل آخر")'),
        ],
    ),
    dict(
        id="l3-wr-04", title="سجل يسجّل فيه كل شكل نفسه", kind="تحسين تصميم", level=3, topics=["simple-factory"], prelude="shapes3",
        prompt=["من «مهمة 3»: اكتب مصنعاً لا يُعدَّل عند إضافة شكل. كل صنف يعلن اسمه بمزخرف."],
        requirements=["`@register(\"HEXAGON\")` فوق الصنف تسجّله، وتعيد الصنف نفسه.", "`create(kind, *args)` تتجاهل حالة الأحرف، وترفع `ValueError` للنوع المجهول.", "تسجيل الاسم نفسه مرتين يرفع `ValueError`.", "الأشكال الأربعة الموجودة مسجلة مسبقاً."],
        hints=["`register(name)` دالة تعيد دالة أخرى تستقبل الصنف.", "الهيكل: `def register(name): def decorate(cls): ...; return cls; return decorate`.", "سجّل الأشكال الموجودة بحلقة: `register(name)(cls)`."],
        starter='''\
REGISTRY: dict[str, type] = {}


def register(name: str):
    # اكتب جسم الدالة
    pass


def create(kind: str, *args: float) -> Shape:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
REGISTRY: dict[str, type] = {}


def register(name: str):
    key = name.upper()

    def decorate(cls):
        if key in REGISTRY:
            raise ValueError(f"already registered: {name}")
        REGISTRY[key] = cls
        return cls

    return decorate


def create(kind: str, *args: float) -> Shape:
    try:
        shape_class = REGISTRY[kind.upper()]
    except KeyError as exc:
        raise ValueError(f"unknown shape: {kind}") from exc
    return shape_class(*args)


for _name, _cls in (("CIRCLE", Circle), ("RECTANGLE", Rectangle), ("SQUARE", Square), ("TRIANGLE", Triangle)):
    register(_name)(_cls)
''',
        alternatives=['''\
class register:
    table = {}
    def __init__(self, name):
        self.name = name.lower()
    def __call__(self, cls):
        if self.name in register.table:
            raise ValueError("duplicate")
        register.table[self.name] = cls
        return cls

def create(kind, *args):
    maker = register.table.get(kind.lower())
    if maker is None:
        raise ValueError(kind)
    return maker(*args)

register("circle")(Circle); register("rectangle")(Rectangle)
register("square")(Square); register("triangle")(Triangle)
'''],
        explain=["إجابة سؤال المهمة: القاموس الثابت يعرف كل الأشكال مسبقاً، والسجل لا يعرف أحداً، بل يعرّف كل شكل عن نفسه. لذلك لا يُفتح ملف المصنع عند التوسع.", "`return cls` ضرورية، فالمزخرف يستبدل الاسم بما يعيده. نسيانها يجعل `Hexagon` تساوي `None`.", "حصر `try` في سطر البحث يمنع إخفاء `KeyError` قد يرفعه مُنشئ الشكل."],
        rubric=["المزخرف بمستويين", "إعادة الصنف", "رفض التكرار", "توحيد حالة الأحرف"],
        tests=[
            t("شكل جديد يسجل نفسه", '''\
@register("Hexagon")
class Hexagon(Shape):
    def __init__(self, side): self.side = side
    def area(self): return 1
    def draw(self): return f"hex({self.side})"
assert Hexagon is not None and isinstance(Hexagon, type), "المزخرف يجب أن يعيد الصنف نفسه"
equal(create("hexagon", 3).draw(), "hex(3)", "create")'''),
            t("الأشكال الموجودة", 'equal([type(create(k, *a)).__name__ for k, a in (("circle", (1,)), ("RECTANGLE", (1, 2)), ("Square", (2,)), ("triangle", (1, 1)))], ["Circle", "Rectangle", "Square", "Triangle"], "الأنواع")'),
            t("المجهول والمكرر", 'raises(ValueError, create, "blob")\nraises(ValueError, register("circle"), Circle)'),
        ],
    ),
    dict(
        id="l3-wr-05", title="مصنع يفهم النصوص", kind="إضافة دالة", level=2, topics=["simple-factory"], prelude="shapes3",
        prompt=["يأتي وصف الشكل من ملف إعدادات كنص. أضف `from_text(line)` إلى `TextShapeFactory`."],
        requirements=["`\"rectangle 2 3\"` تنتج مستطيلاً ببعدين عشريين.", "المسافات الزائدة لا تهم.", "النص الفارغ، والعدد غير الصالح، والنوع المجهول، وعدد الأبعاد الخاطئ: كلها `ValueError`."],
        hints=["`line.split()` دون معاملات تتجاهل المسافات الزائدة.", "`float(\"abc\")` ترفع `ValueError` أصلاً.", "عدد الأبعاد الخاطئ يرفع `TypeError` من المُنشئ. حوّله إلى `ValueError`."],
        starter='''\
class TextShapeFactory(ShapeFactory):
    def from_text(self, line: str) -> Shape:
        kind, *sizes = line.split()
        return self.create(kind, *sizes)
''',
        solution='''\
class TextShapeFactory(ShapeFactory):
    def from_text(self, line: str) -> Shape:
        parts = line.split()
        if not parts:
            raise ValueError("empty shape description")
        kind, *sizes = parts
        numbers = [float(size) for size in sizes]
        try:
            return self.create(kind, *numbers)
        except TypeError as exc:
            raise ValueError(f"wrong number of sizes for {kind}") from exc
''',
        explain=["الكود الأولي يمرر نصوصاً، فيقارن المُنشئ `\"2\" <= 0` ويرفع `TypeError`.", "المستدعي يتعامل مع نوع واحد من الأخطاء مهما كان سبب فساد النص، وهذا أسهل من التقاط ثلاثة أنواع."],
        rubric=["التحويل إلى `float`", "معالجة النص الفارغ", "تحويل `TypeError`", "ترك `create` كما هي"],
        tests=[
            t("نص سليم", 's = TextShapeFactory().from_text("rectangle 2 3")\nequal((type(s).__name__, s.width, s.height), ("Rectangle", 2.0, 3.0), "المستطيل")\nequal(TextShapeFactory().from_text("  Circle   1.5 ").radius, 1.5, "الدائرة")'),
            t("نصوص فاسدة", 'f = TextShapeFactory()\nfor bad in ("", "   ", "circle abc", "blob 1", "rectangle 2", "square 1 2", "square 0"):\n    raises(ValueError, f.from_text, bad)'),
        ],
    ),
    dict(
        id="l3-wr-06", title="إشعار جماعي في الأب", kind="إضافة دالة", level=1, topics=["factory-method"], prelude="notify",
        prompt=["أضف `notify_all(recipients, message)` بحيث يرثها كل منشئ دون تكرار. استخدم الصنف الابن المجرد `BulkCreator`."],
        requirements=["تعيد قائمة النتائج بترتيب المستلمين.", "تتخطى المستلم الفارغ أو المكوّن من مسافات.", "لا تذكر أي صنف ملموس للإشعارات."],
        hints=["لديك `self.notify(recipient, message)` جاهزة.", "`recipient.strip()` نص فارغ إذا كان المستلم مسافات فقط."],
        starter='''\
class BulkCreator(NotificationCreator):
    # أضف الدالة هنا
    pass


class BulkEmail(BulkCreator, EmailCreator):
    pass
''',
        solution='''\
class BulkCreator(NotificationCreator):
    def notify_all(self, recipients: list[str], message: str) -> list[str]:
        return [self.notify(recipient, message) for recipient in recipients if recipient.strip()]


class BulkEmail(BulkCreator, EmailCreator):
    pass
''',
        alternatives=['''\
class BulkCreator(NotificationCreator):
    def notify_all(self, recipients, message):
        sent = []
        for person in recipients:
            if not person or person.isspace():
                continue
            sent.append(self.create(person).send(message))
        return sent


class BulkEmail(BulkCreator, EmailCreator):
    pass
'''],
        explain=["الدالة مكتوبة مرة في الأب وتعمل مع كل قناة، لأنها تعتمد على `self.notify` أو `self.create`.", "`BulkEmail` تأخذ `notify_all` من أب و `create` من الآخر."],
        rubric=["استخدام `self.notify` أو `self.create`", "تخطي الفارغ", "إعادة قائمة"],
        tests=[
            t("ترتيب وتخطٍ", 'equal(BulkEmail().notify_all(["a", " ", "", "b"], "hi"), ["EMAIL to a: hi", "EMAIL to b: hi"], "النتائج")\nequal(BulkEmail().notify_all([], "hi"), [], "قائمة فارغة")'),
            t("تعمل مع قناة أخرى", 'class BulkSMS(BulkCreator, SMSCreator): pass\nequal(BulkSMS().notify_all(["1"], "x"), ["SMS to 1: x"], "SMS")'),
        ],
    ),
    dict(
        id="l3-wr-07", title="من if/elif إلى منشئات", kind="تحسين تصميم", level=2, topics=["factory-method"], prelude="",
        prompt=["الدالة `export` تتضخم مع كل صيغة جديدة. أعد بناءها بنمط Factory Method."],
        requirements=["`Exporter` صنف مجرد فيه `create_writer()` مجردة، و `export(rows)` تستخدمها.", "`CsvExporter` تفصل القيم بفاصلة، و `TabExporter` بـ `\\t`، والأسطر تفصلها `\\n`.", "الكاتب كائن له `line(row)` تعيد سطراً واحداً.", "`export` مكتوبة مرة واحدة في الأب ولا تحوي `if`."],
        hints=["ابدأ بالمنتج: صنفان لهما `line(row)`.", "`export` في الأب: أنشئ الكاتب، ثم اجمع الأسطر بـ `\"\\n\".join(...)`.", "القيم قد تكون أعداداً، فحوّلها بـ `str`."],
        starter='''\
from abc import ABC, abstractmethod


def export(kind, rows):
    if kind == "csv":
        return "\\n".join(",".join(str(v) for v in row) for row in rows)
    elif kind == "tab":
        return "\\n".join("\\t".join(str(v) for v in row) for row in rows)
''',
        solution='''\
from abc import ABC, abstractmethod


class CsvWriter:
    def line(self, row) -> str:
        return ",".join(str(value) for value in row)


class TabWriter:
    def line(self, row) -> str:
        return "\\t".join(str(value) for value in row)


class Exporter(ABC):
    @abstractmethod
    def create_writer(self):
        """Factory Method."""

    def export(self, rows) -> str:
        writer = self.create_writer()
        return "\\n".join(writer.line(row) for row in rows)


class CsvExporter(Exporter):
    def create_writer(self):
        return CsvWriter()


class TabExporter(Exporter):
    def create_writer(self):
        return TabWriter()
''',
        explain=["كل فرع صار منتجاً ومنشئاً، والخطوات المشتركة بقيت في الأب مرة واحدة.", "الاختبار الأخير يضيف صيغة لم تعرفها أنت، ويعمل دون تعديل كودك. هذا هو الدليل على نجاح التصميم."],
        rubric=["`Exporter` مجرد", "`export` في الأب فقط", "منتجان بالعقد نفسه", "لا يوجد `if` على الصيغة"],
        tests=[
            t("الصيغتان", 'rows = [["a", 1], ["b", 2]]\nequal(CsvExporter().export(rows), "a,1\\nb,2", "csv")\nequal(TabExporter().export(rows), "a\\t1\\nb\\t2", "tab")\nequal(CsvExporter().export([]), "", "دون صفوف")'),
            t("Exporter مجرد", "raises(TypeError, Exporter)"),
            t("صيغة جديدة دون تعديل", '''\
class PipeWriter:
    def line(self, row): return "|".join(map(str, row))
class PipeExporter(Exporter):
    def create_writer(self): return PipeWriter()
equal(PipeExporter().export([[1, 2], [3, 4]]), "1|2\\n3|4", "صيغة جديدة")
assert "export" not in vars(CsvExporter), "export يجب أن تبقى في الأب"'''),
        ],
    ),
    dict(
        id="l3-wr-08", title="نسخة لكل اسم", kind="تطبيق نمط", level=3, topics=["singleton"], prelude="",
        prompt=["نريد مسجلاً واحداً **لكل اسم**، لا مسجلاً واحداً للبرنامج كله. عمّم الفكرة في `NamedLogger`."],
        requirements=["`NamedLogger(\"db\")` تعيد الكائن نفسه لكل نداء بالاسم `db`.", "اسمان مختلفان يعطيان كائنين مختلفين.", "الأسطر المسجلة لا تضيع عند طلب الاسم نفسه ثانية.", "الاسم حساس لحالة الأحرف، والاسم الفارغ يرفع `ValueError` ولا يُخزَّن."],
        hints=["بدل `_instance` واحدة احتفظ بقاموس `_instances` على مستوى الصنف.", "افحص الاسم قبل إنشاء أي شيء.", "أنشئ قائمة الأسطر داخل `__new__` عند الإنشاء الأول كي لا تعيدها `__init__`."],
        starter='''\
class NamedLogger:
    def __init__(self, name: str) -> None:
        self.name = name
        self.lines: list[str] = []

    def log(self, text: str) -> None:
        self.lines.append(text)
''',
        solution='''\
class NamedLogger:
    _instances: dict[str, "NamedLogger"] = {}

    def __new__(cls, name: str) -> "NamedLogger":
        if not name:
            raise ValueError("name is required")
        if name not in cls._instances:
            logger = super().__new__(cls)
            logger.name = name
            logger.lines = []
            cls._instances[name] = logger
        return cls._instances[name]

    def log(self, text: str) -> None:
        self.lines.append(text)
''',
        alternatives=['''\
class NamedLogger:
    _all = {}

    def __new__(cls, name):
        if name == "":
            raise ValueError("empty")
        found = cls._all.get(name)
        if found is None:
            found = object.__new__(cls)
            found._ready = False
            cls._all[name] = found
        return found

    def __init__(self, name):
        if self._ready:
            return
        self.name, self.lines, self._ready = name, [], True

    def log(self, text):
        self.lines.append(text)
'''],
        explain=["التعميم يغيّر سطراً واحداً في التفكير: «النسخة» صارت «النسخة لهذا المفتاح».", "مكتبة `logging` في Python تعمل بالطريقة نفسها: `logging.getLogger(\"db\")` تعيد المسجل نفسه.", "رفع الاستثناء قبل الإنشاء يضمن أن الأسماء الفاسدة لا تترك أثراً في القاموس."],
        rubric=["قاموس على مستوى الصنف", "التهيئة مرة واحدة لكل اسم", "رفض الاسم الفارغ قبل التخزين"],
        tests=[
            t("كائن لكل اسم", 'assert NamedLogger("db") is NamedLogger("db"), "الاسم نفسه أعطى كائنين"\nassert NamedLogger("db") is not NamedLogger("web"), "اسمان مختلفان أعطيا كائناً واحداً"\nassert NamedLogger("db") is not NamedLogger("DB"), "الاسم حساس لحالة الأحرف"'),
            t("الأسطر محفوظة ومنفصلة", 'NamedLogger("db").log("x"); NamedLogger("db").log("y"); NamedLogger("web").log("z")\nequal((NamedLogger("db").lines, NamedLogger("web").lines), (["x", "y"], ["z"]), "الأسطر")\nequal(NamedLogger("db").name, "db", "الاسم")'),
            t("الاسم الفارغ", 'raises(ValueError, NamedLogger, "")\nraises(ValueError, NamedLogger, "")'),
        ],
    ),
    dict(
        id="l3-wr-09", title="إعدادات تتجدد", kind="تغيير سلوك", level=3, topics=["singleton", "global-state"], prelude="",
        prompt=["من «مهمة 5»: نريد إعادة القراءة عندما يتغير الملف، مع بقاء كل المراجع القديمة صالحة. بدل القرص نحقن دالتين."],
        requirements=["`LiveConfig(version, load)`: ‏`version()` تعيد رقم إصدار الملف، و `load()` تعيد قاموس القيم.", "`get(key)` تعيد القراءة فقط إذا تغيّر الإصدار منذ آخر تحميل.", "التحميل الأول يحدث عند أول `get` لا عند الإنشاء.", "الكائن نفسه يبقى، فمن يحمل مرجعاً إليه يرى القيم الجديدة."],
        hints=["احفظ رقم آخر إصدار محمَّل، وابدأه بقيمة لا يمكن أن تكون إصداراً.", "في بداية `get` قارن `self._version()` بالمحفوظ.", "حدّث القيم داخل الكائن نفسه، ولا تنشئ كائناً جديداً."],
        starter='''\
class LiveConfig:
    def __init__(self, version, load) -> None:
        self._version = version
        self._values = load()

    def get(self, key: str):
        return self._values.get(key)
''',
        solution='''\
class LiveConfig:
    def __init__(self, version, load) -> None:
        self._version = version
        self._load = load
        self._loaded_version = None
        self._values: dict = {}

    def get(self, key: str):
        current = self._version()
        if current != self._loaded_version:
            self._values = self._load()
            self._loaded_version = current
        return self._values.get(key)
''',
        explain=["إجابة سؤال المهمة «ما الذي يجب أن يبقى ثابتاً؟»: هوية الكائن وواجهته `get`. الذي يتغير هو محتواه.", "إعادة إنشاء الكائن عند التغيير تترك من يحمل المرجع القديم مع قيم ميتة، كما رأيت في سؤال «إعادة ضبط وذكرى قديمة».", "حقن `version` و `load` يسمح باختبار التجديد دون ملفات ودون انتظار."],
        rubric=["التحميل عند أول `get`", "المقارنة بآخر إصدار", "تحديث الكائن نفسه", "عدم التحميل بلا داعٍ"],
        tests=[
            t("التحميل كسول ومرة واحدة", 'calls = []\nc = LiveConfig(lambda: 1, lambda: calls.append(1) or {"a": 5})\nequal(len(calls), 0, "التحميل عند الإنشاء")\nequal([c.get("a"), c.get("a"), c.get("z")], [5, 5, None], "القيم")\nequal(len(calls), 1, "عدد مرات التحميل")'),
            t("يتجدد عند تغيّر الإصدار", 'state = {"v": 1}\nc = LiveConfig(lambda: state["v"], lambda: {"a": state["v"] * 10}); alias = c\nequal(c.get("a"), 10, "قبل"); state["v"] = 2\nequal(alias.get("a"), 20, "بعد")'),
            t("إصدار صفر", 'calls = []\nc = LiveConfig(lambda: 0, lambda: calls.append(1) or {"a": 1})\nequal((c.get("a"), c.get("a"), len(calls)), (1, 1, 1), "إصدار 0")'),
        ],
    ),
    dict(
        id="l3-wr-10", title="مصنع بقائمة أنواع", kind="إكمال دوال", level=1, topics=["simple-factory"], prelude="shapes3",
        prompt=["وسّع `ShapeFactory` في الصنف الابن `CatalogFactory` كي تعرض الواجهة الأنواع المتاحة وتنشئ عدة أشكال دفعة واحدة."],
        requirements=["`kinds()` تعيد أسماء الأنواع بأحرف صغيرة مرتبة أبجدياً.", "`supports(kind)` تعيد `True` للنوع المعروف مهما كانت حالة الأحرف.", "`create_many(specs)` حيث `specs` قائمة من `(kind, *sizes)`، تعيد الأشكال بالترتيب نفسه."],
        hints=["المفاتيح موجودة في `self._shapes` بأحرف كبيرة.", "`for kind, *sizes in specs` تفصل الاسم عن الأبعاد."],
        starter='''\
class CatalogFactory(ShapeFactory):
    def kinds(self) -> list[str]:
        # أكمل
        pass

    def supports(self, kind: str) -> bool:
        # أكمل
        pass

    def create_many(self, specs) -> list[Shape]:
        # أكمل
        pass
''',
        solution='''\
class CatalogFactory(ShapeFactory):
    def kinds(self) -> list[str]:
        return sorted(name.lower() for name in self._shapes)

    def supports(self, kind: str) -> bool:
        return kind.upper() in self._shapes

    def create_many(self, specs) -> list[Shape]:
        return [self.create(kind, *sizes) for kind, *sizes in specs]
''',
        explain=["`in` على القاموس تفحص المفاتيح مباشرة، ولا حاجة إلى `try/except`.", "`create_many` تعيد استخدام `create`، فأي تحسين في رسالة الخطأ يصل إليها تلقائياً."],
        rubric=["القراءة من `_shapes` لا قائمة مكتوبة يدوياً", "توحيد حالة الأحرف", "استخدام `create`"],
        tests=[
            t("kinds و supports", 'f = CatalogFactory()\nequal(f.kinds(), ["circle", "rectangle", "square", "triangle"], "kinds")\nequal([f.supports(k) for k in ("Circle", "SQUARE", "blob")], [True, True, False], "supports")'),
            t("create_many", 'made = CatalogFactory().create_many([("square", 2), ("rectangle", 2, 3)])\nequal([s.area() for s in made], [4, 6], "المساحات")\nequal(CatalogFactory().create_many([]), [], "قائمة فارغة")'),
            t("القائمة تتبع الجدول", 'class More(CatalogFactory):\n    _shapes = {**ShapeFactory._shapes, "DOT": Circle}\nequal(More().kinds()[1], "dot", "kinds مع نوع جديد")'),
        ],
    ),
]
