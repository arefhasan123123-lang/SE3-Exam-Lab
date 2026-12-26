"""الشرح التفاعلي للمحاضرة 3."""

from ..helpers import analogy, bullets, callout, check, code, erratum, h, p, practice, section, table, trace, whatif

STUDY = [
    section(
        "creation", "ثلاثة أسئلة في كل إنشاء", 7, ["factory-method", "singleton"],
        "أن تحدد أي سؤال يحله كل نمط قبل أن تكتب سطراً واحداً.",
        analogy("طلب سيارة أجرة", "عندما تطلب سيارة فأنت لا تختار المحرك ولا السائق، بل تقول «إلى الجامعة» ويصل ما يناسب. لو كان على كل راكب أن يركّب سيارته قطعة قطعة، لاحتاج كل الركاب إلى تعلم طريقة جديدة كلما تغيّر نوع السيارات.",
                ["تطبيق الطلب", "المصنع"], ["السيارة التي وصلت", "المنتج"], ["الراكب", "العميل الذي يعرف العقد فقط"]),
        p("السطر `EmailNotification(\"lina\")` يبدو بريئاً، لكنه يجيب عن ثلاثة أسئلة دفعة واحدة: أي صنف؟ وكيف يُبنى؟ وكم نسخة؟ إذا تكرر في عشرين مكاناً، فتغيير أي إجابة يعني عشرين تعديلاً."),
        table(["النمط", "السؤال الذي يعزله", "الوسيلة", "الخطر"],
              ["Singleton", "كم نسخة؟", "`__new__` تعيد النسخة المحفوظة", "حالة عامة مخفية"],
              ["Factory Method", "أي منتج؟", "صنف منشئ فرعي يقرر", "شجرة منشئات كبيرة"],
              ["Simple Factory", "أي منتج؟", "جدول بحث في مكان واحد", "المصنع يُعدَّل مع كل نوع"]),
        whatif("ماذا لو بقي الإنشاء مبعثراً؟",
               ("تغيّر مُنشئ المنتج", '''\
class Email:
    def __init__(self, to, sender):          # أضفنا معاملاً جديداً
        self.to, self.sender = to, sender

def welcome(user):
    return Email(user)                       # مكان لم يُحدَّث

try:
    welcome("lina")
except TypeError:
    print("TypeError: missing sender")''', "كل مكان ينشئ الكائن مباشرة سيفشل، ولن تعرف به إلا عند تنفيذه.")),
        callout("why", "قاعدة المحاضرة: لا تبدأ بالنمط، ابدأ بالمشكلة. هل نحتاج نسخة واحدة فعلاً؟ هل يتغير النوع؟ من يملك القرار؟"),
        check("نريد إضافة نوع إشعار دون لمس الأصناف الموجودة. أي نمط؟", ["Singleton", "Factory Method", "Simple Factory"], 1,
              ["يحل سؤال العدد لا سؤال النوع.", "صحيح. صنفان جديدان، ولا تعديل على القديم.", "يحتاج سطراً داخل المصنع الموجود."]),
        practice("mcq-26", "mcq-30"),
    ),
    section(
        "singleton", "Singleton: كائن واحد وتهيئة واحدة", 11, ["singleton"],
        "أن تتوقع متى تعمل `__new__` ومتى تعمل `__init__`، وماذا يضيع إذا غابت الحماية.",
        analogy("مدير الجامعة", "كل قسم يقول «أريد المدير» فيُوصل بالشخص نفسه. المدير يُعيَّن مرة واحدة. لو أُجبر على إعادة قسم التعيين مع كل زيارة لمُسحت كل قراراته السابقة.",
                ["طلب المدير", "`ConfigManager()`"], ["مكتب التعيينات", "`__new__`"], ["قسم التعيين", "`__init__`"], ["«عُيّن من قبل»", "`_initialized`"]),
        p("الاستدعاء `C()` في Python خطوتان دائماً: `C.__new__(C)` لإحضار كائن، ثم `C.__init__(الكائن)` لتهيئته. نحن نتحكم في الأولى كي تعيد الكائن المحفوظ، ونحمي الثانية كي لا تكرر عملها."),
        trace("نداءان متتاليان", '''\
class Config:
    _instance = None

    def __new__(cls):
        if cls._instance is None:  #@chk
            instance = super().__new__(cls)  #@mk
            instance._initialized = False
            cls._instance = instance
        return cls._instance  #@ret

    def __init__(self):
        if self._initialized:  #@guard
            return  #@skip
        self.data = {"app": "LabCourse"}  #@data
        self._initialized = True

a = Config()  #@a
a.data["app"] = "Exam"  #@edit
b = Config()  #@b
print(a is b, b.data["app"])  #@p
''',
              ("chk", 1, ["cls._instance"], "النداء الأول: لا توجد نسخة بعد."),
              ("guard", 1, ["self._initialized"], "بعد `__new__` تعمل `__init__`. العلامة خاطئة، فنكمل التهيئة."),
              ("data", 1, [], "القاموس يُنشأ هنا، ولمرة واحدة."),
              ("edit", 1, ["a.data"], "نعدّل الإعدادات عبر الاسم `a`."),
              ("chk", 2, ["cls._instance is None", "cls._instance.data"], "النداء الثاني: النسخة موجودة، فيُتخطى الإنشاء."),
              ("skip", 1, ["self._initialized", "self.data"], "`__init__` عملت مرة ثانية على الكائن القديم، والعلامة أوقفتها قبل أن تمسح التعديل."),
              ("p", 1, ["b.data"], "الاسمان لكائن واحد، والتعديل باقٍ.")),
        whatif("ماذا لو حذفنا جزءاً؟",
               ("حذفنا الحماية من `__init__`", '''\
class Config:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    def __init__(self):
        self.data = {"app": "LabCourse"}

Config().data["app"] = "Exam"
print(Config().data["app"], Config() is Config())''', "الكائن واحد فعلاً، لكن كل نداء يعيد القاموس إلى بدايته."),
               ("نسينا `return` في `__new__`", '''\
class Config:
    def __new__(cls):
        super().__new__(cls)
    def __init__(self):
        print("init")

print(Config())''', "`__new__` أعادت `None`، ولأن الناتج ليس من نوع الصنف لا تُستدعى `__init__` أصلاً."),
               ("ورثنا من الصنف", '''\
class Config:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

class TestConfig(Config):
    pass

Config()
print(type(TestConfig()).__name__)''', "الابن قرأ `_instance` الأب فحصل على كائن من النوع الخطأ. الوراثة مع هذا التنفيذ فخ.")),
        erratum("المطبوع من `ConfigManager` ناقص", "3",
                "الصفحة تعرض `__new__` فقط، ثم تعرض ناتج برنامج يستخدم `get` و `set`. تشغيل المطبوع وحده يفشل. وأسطر `import threading` و `__init__` موجودة في ملف الكود المرافق.",
                '''\
import threading

class ConfigManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialized = False
                    cls._instance = instance
        return cls._instance

print(ConfigManager().get("app_name"))''',
                '''\
config = ConfigManager()
print(config.get("app_name"), config.get("missing", "none"))
print(sorted(config._data))''',
                "في الملف الكامل تُنشئ `__init__` القاموس `_data` مرة واحدة تحت حماية `_initialized`، وتقرأ `get` منه.", prelude="config"),
        callout("trap", "اختبار `a is b` لا يكفي للحكم على Singleton. قد ينجح بينما التهيئة تتكرر وتمسح البيانات. اختبر بقاء **قيمة** عدّلتها."),
        check("كم مرة تعمل `__init__` بعد ثلاثة نداءات `ConfigManager()`؟", ["مرة", "ثلاث مرات", "صفر"], 1,
              ["التهيئة الفعلية حدثت مرة، لكن الدالة استُدعيت أكثر.", "صحيح. وفي المرتين الأخيرتين تخرج فوراً عند الفحص.", "`__new__` أعادت كائناً من الصنف نفسه، فتُستدعى."]),
        practice("l3-out-01", "l3-out-02", "l3-out-03", "l3-out-04", "l3-wr-02", "l3-wr-08", "l3-bug-02", "l3-bug-03", "l3-bug-04", "mcq-22"),
    ),
    section(
        "locking", "القفل والتحقق المزدوج", 9, ["locking"],
        "أن تشرح وظيفة كل تحقق، وتحدد أيهما يمكن حذفه دون كسر البرنامج.",
        analogy("آخر رغيف", "نظرت من زجاج المخبز فرأيت رغيفاً، ودخلت ووقفت في الطابور. عندما وصل دورك تسأل من جديد «هل بقي رغيف؟»، لأن من سبقك ربما أخذه. النظرة الأولى وفّرت عليك الوقوف إن كان الرف فارغاً، والسؤال الثاني هو الذي يحميك.",
                ["النظر من الزجاج", "التحقق الخارجي"], ["الطابور", "`with cls._lock`"], ["السؤال عند دورك", "التحقق الداخلي"]),
        trace("خيطان يصلان معاً (محاكاة)", '''\
class Store:
    instance = None
    created = 0

def visit(name):
    if Store.instance is None:  #@outer
        yield  #@wait
        if Store.instance is None:  #@inner
            Store.created += 1  #@make
            Store.instance = name

a, b = visit("A"), visit("B")
next(a)  #@na
next(b)  #@nb
next(a, None)  #@fa
next(b, None)  #@fb
print(Store.instance, Store.created)  #@p
''',
              ("outer", 1, ["name", "Store.instance"], "الخيط A يفحص خارج القفل: لا نسخة، فيتجه إلى القفل."),
              ("outer", 2, ["name", "Store.instance"], "الخيط B يفحص قبل أن ينشئ A شيئاً، فيرى الشيء نفسه."),
              ("inner", 1, ["name", "Store.instance"], "دخل A أولاً. يسأل ثانية، وما زالت فارغة."),
              ("make", 1, ["name", "Store.created"], "ينشئ النسخة ثم يترك القفل."),
              ("inner", 2, ["name", "Store.instance"], "دخل B بعد الانتظار. لولا هذا السؤال لأنشأ نسخة ثانية."),
              ("p", 1, ["Store.created"], "نسخة واحدة رغم أن الاثنين اجتازا التحقق الأول.")),
        table(["إذا حذفنا", "الأثر"],
              ["التحقق الخارجي", "صحيح، لكن كل نداء ينتظر القفل حتى بعد الإنشاء"],
              ["التحقق الداخلي", "نسختان ممكنتان عند التزامن"],
              ["القفل نفسه", "نسختان ممكنتان، والخطأ يظهر أحياناً فقط"]),
        callout("exam", "«شغّلت الاختبار عشر مرات ونجح» لا تثبت شيئاً. الخلل مرتبط بالتوقيت، فقد يغيب آلاف المرات. واختبار الخيوط الناجح يثبت أن القفل موجود ويعمل في هذا السيناريو، ولا يثبت غياب الأخطاء إلى الأبد."),
        callout("note", "المحاكاة هنا تستخدم المولّدات: `yield` تمثل لحظة توقف الخيط. هكذا نتحكم في التداخل ونحصل على ناتج ثابت، وهو مستحيل مع خيوط حقيقية.", "لماذا لم نستخدم خيوطاً حقيقية؟"),
        check("أي تحقق وظيفته السرعة فقط؟", ["الخارجي", "الداخلي", "كلاهما"], 0,
              ["صحيح. يتجنب أخذ القفل بعد أن أصبحت النسخة موجودة.", "الداخلي هو الذي يمنع النسخة الثانية.", "لكل منهما وظيفة مختلفة."]),
        practice("l3-out-10", "l3-bug-09", "mcq-21", "mcq-23", "mcq-32", "mcq-35"),
    ),
    section(
        "global-state", "الثمن: حالة عامة مخفية", 8, ["global-state"],
        "أن تكشف الاعتماد المخفي في دالة، وتعيد كتابتها بالحقن.",
        analogy("ثلاجة السكن", "وضعت عصيرك في الثلاجة المشتركة، ثم وجدته ناقصاً. لم يخبرك أحد لأن الجميع يفتحها. لو كان لكل غرفة ثلاجتها لعرفت من المسؤول.",
                ["الثلاجة المشتركة", "نسخة Singleton"], ["العصير الناقص", "اختبار يفشل دون سبب ظاهر"], ["ثلاجة لكل غرفة", "كائن إعدادات يُمرَّر كمعامل"]),
        code("التوقيع يخفي الحقيقة", '''\
def total(prices):                        # يبدو أنها تعتمد على معاملها فقط
    tax = float(ConfigManager().get("tax", "1.0"))
    return sum(prices) * tax

print(total([100]))
ConfigManager().set("tax", "1.2")         # سطر في ملف آخر
print(total([100]))
''', prelude="config", note="المدخل نفسه أعطى نتيجتين. الدالة لم تتغير، والمستدعي لم يغيّر شيئاً."),
        code("الاعتماد معلن", '''\
class Config:
    def __init__(self, tax):
        self.tax = tax

def total(prices, config):
    return sum(prices) * config.tax

print(total([100], Config(1.0)), total([100], Config(1.2)))
''', note="كل اختبار يمرر إعداداته، ولا يحتاج إلى تنظيف. هذا هو حقن الاعتماد (Dependency Injection)."),
        callout("why", "الدالة `reset()` موجودة للاختبارات فقط. الحاجة إلى دالة «للتخلص من الحالة» اعتراف بأن الحالة العامة هي المشكلة. اسأل: لو مررنا الكائن كمعامل، هل كنا سنحتاجها؟"),
        whatif("ماذا يحدث للمراجع القديمة بعد `reset`؟",
               ("احتفظ كائن بمرجع قبل التنظيف", '''\
class Mailer:
    def __init__(self):
        self.config = ConfigManager()

mailer = Mailer()
ConfigManager.reset()
ConfigManager().set("app_name", "New")
print(mailer.config.get("app_name"), ConfigManager().get("app_name"))''', "صار في البرنامج نسختان من «النسخة الوحيدة». التنظيف لا يصل إلى من احتفظ بالمرجع.", "config")),
        callout("exam", "إذا طُلب قرار تصميمي عن الإعدادات (مهمة 4)، فاذكر ثلاث نقاط: صعوبة عزل الاختبار، والحاجة إلى قفل عند التزامن، وبديل الحقن مع `default_config()` عند حدود التطبيق."),
        check("ما المكسب الأساسي من الحقن بدل Singleton؟", ["ضمان نسخة واحدة", "عزل الاختبارات دون `reset`", "سرعة أكبر"], 1,
              ["الحقن يسمح بأكثر من نسخة عمداً.", "صحيح، وهو سؤال الأتمتة 36.", "السرعة لا تتغير."]),
        practice("l3-out-11", "l3-wr-03", "l3-wr-09", "mcq-24", "mcq-31", "mcq-36"),
    ),
    section(
        "factory-method", "Factory Method: الأب يعرف متى، والابن ماذا", 11, ["factory-method"],
        "أن تضيف منتجاً جديداً بصنفين دون لمس الأب، وتكشف الأب الذي يعرف أكثر مما يجب.",
        analogy("خطة رحلة", "دليل الشركة يقول: «احجز وسيلة نقل، ثم انطلق، ثم أرسل صورة». فرع الساحل يحجز قارباً، وفرع الجبل يحجز حافلة. الخطة مكتوبة مرة واحدة، وكل فرع يملأ خانة «وسيلة النقل».",
                ["الخطة العامة", "`NotificationCreator.notify`"], ["خانة وسيلة النقل", "`create` المجردة"], ["قرار الفرع", "`EmailCreator.create`"]),
        trace("من ينشئ ومن يستخدم؟", '''\
class Creator:
    def create(self, to):
        raise NotImplementedError

    def notify(self, to, text):
        product = self.create(to)  #@call
        return product.send(text)  #@send

class Email:
    def __init__(self, to):
        self.to = to

    def send(self, text):
        return f"EMAIL to {self.to}: {text}"  #@es

class SMS(Email):
    def send(self, text):
        return f"SMS to {self.to}: {text}"  #@ss

class EmailCreator(Creator):
    def create(self, to):
        return Email(to)  #@ec

class SMSCreator(Creator):
    def create(self, to):
        return SMS(to)  #@sc

for creator in (EmailCreator(), SMSCreator()):
    print(creator.notify("lina", "hi"))  #@loop
''',
              ("call", 1, ["type(self).__name__", "to"], "نحن داخل دالة الأب، لكن `self` من نوع `EmailCreator`. البحث عن `create` يبدأ من هناك."),
              ("ec", 1, ["to"], "المنشئ الفرعي وحده يذكر اسم الصنف الملموس."),
              ("send", 1, ["type(product).__name__"], "الأب يستخدم المنتج عبر العقد `send`، ولا يعرف نوعه."),
              ("call", 2, ["type(self).__name__"], "السطر نفسه للمرة الثانية مع منشئ آخر."),
              ("sc", 1, [], "ينتج نوعاً مختلفاً دون أن يتغير حرف في الأب."),
              ("send", 2, ["type(product).__name__"], "المنتج الآن `SMS`، والخطوات بقيت نفسها.")),
        whatif("ماذا لو كسرنا القاعدة؟",
               ("الأب ينشئ منتجاً ملموساً", '''\
class Shouter(NotificationCreator):
    def notify(self, recipient, message):
        return EmailNotification(recipient).send(message.upper())

class SMSShouter(Shouter):
    def create(self, recipient):
        return SMSNotification(recipient)

print(SMSShouter().notify("lina", "hi"))''', "طلبنا SMS فخرج بريد. دالة `create` في الابن لم يستدعها أحد.", "notify"),
               ("نسي الابن تنفيذ `create`", '''\
class Broken(NotificationCreator):
    pass

try:
    Broken()
except TypeError as error:
    print("TypeError", "create" in str(error))''', "`ABC` ترفض إنشاء المنشئ الناقص من البداية.", "notify")),
        callout("trap", "الدالة `send_notification` في الملف نفسه ليست Factory Method، بل مصنع بسيط يعتمد على قاموس. وجود كلمة «منشئات» داخل القاموس لا يغيّر ذلك. السؤال الحاسم: هل القرار بالوراثة أم بجدول؟"),
        check("أضفنا `WhatsAppCreator`. كم سطراً تغيّر في `NotificationCreator`؟", ["صفر", "سطر واحد", "سطران"], 0,
              ["صحيح. هذا هو مبدأ الفتح/الإغلاق.", "السطر الواحد يُضاف في قاموس المصنع البسيط.", "الصنفان الجديدان ملف مستقل، ولا يُعدَّل الأب."]),
        practice("l3-out-05", "l3-out-06", "l3-wr-01", "l3-wr-06", "l3-wr-07", "l3-bug-01", "l3-bug-07", "l3-bug-10", "mcq-25", "mcq-33", "mcq-34"),
    ),
    section(
        "simple-factory", "Simple Factory: جدول بحث في مكان واحد", 9, ["simple-factory"],
        "أن تقرأ مصنعاً قائماً على قاموس، وتعرف متى يصبح عبئاً.",
        analogy("آلة المشروبات", "تضغط رقماً فتسقط علبة. الأرقام والعلب مكتوبة في جدول داخل الآلة. إضافة مشروب جديد تعني فتح الآلة وتعديل الجدول.",
                ["الرقم", "`\"CIRCLE\"`"], ["الجدول الداخلي", "`_shapes`"], ["رقم غير موجود", "`ValueError: unknown shape`"]),
        code("الجدول يخزن أصنافاً لا كائنات", '''\
factory = ShapeFactory()
print(factory._shapes["CIRCLE"])
print(factory.create("Circle", 1.5).draw())
for kind, *sizes in (("hexagon", 2), ("square", -1)):
    try:
        factory.create(kind, *sizes)
    except ValueError as error:
        print(error)
''', prelude="shapes3", source="shape_factory.py، صفحة 6", note="الفشلان من نوع `ValueError`، لكن الأول من الجدول والثاني من مُنشئ المربع."),
        table(["", "Factory Method", "Simple Factory"],
              ["من يقرر النوع؟", "صنف منشئ فرعي", "قاموس أو شرط"], ["إضافة نوع", "صنفان جديدان", "سطر في الجدول"], ["OCP", "لا يُعدَّل القديم", "المصنع يُعدَّل"], ["متى؟", "الأنواع تتغير كثيراً", "أنواع قليلة ومحددة، أو تحويل نص إلى كائن"]),
        whatif("ماذا لو غيّرنا المصنع؟",
               ("خزّنا كائناً بدل الصنف", '''\
makers = {"CIRCLE": Circle(1)}
try:
    makers["CIRCLE"](3)
except TypeError as error:
    print(error)''', "الكائن الجاهز لا يُستدعى. نريد «وصفة»، أي الصنف نفسه.", "shapes3"),
               ("حذفنا `.upper()`", '''\
table = {"CIRCLE": "ok"}
for kind in ("CIRCLE", "Circle"):
    print(kind, table.get(kind, "unknown"))''', "المفاتيح حساسة لحالة الأحرف، فيُرفض `Circle` المكتوب بشكل طبيعي."),
               ("وسّعنا كتلة `try`", '''\
class Report:
    def __init__(self, options):
        self.title = options["title"]

try:
    try:
        {"report": Report}["report"]({})
    except KeyError as exc:
        raise ValueError("unknown kind: report") from exc
except ValueError as error:
    print(error)''', "النوع معروف، والناقص هو `title`. الترجمة كذبت لأن `try` شملت الإنشاء أيضاً.")),
        callout("why", "`raise ValueError(...) from exc` تعطي العميل خطأً بلغته، وتبقي السبب الأصلي في `__cause__`. العميل لا يجب أن يعرف أن في الداخل قاموساً."),
        check("قاموس `{\"SQUARE\": Square()}` في مصنع يستدعي `self._shapes[kind](*args)`. متى يظهر الخطأ؟", ["عند تعريف الصنف `ShapeFactory`", "عند أول `create`", "لا يظهر"], 0,
              ["صحيح. `Square()` تُنفَّذ فور قراءة جسم الصنف، وينقصها `side` فترفع `TypeError` هناك.", "لو كان المُنشئ بلا معاملات لتأخر الخطأ إلى هنا.", "الكائن ليس قابلاً للاستدعاء، والمُنشئ هنا يحتاج معاملاً."]),
        practice("l3-out-07", "l3-out-08", "l3-out-09", "l3-wr-04", "l3-wr-05", "l3-wr-10", "l3-bug-05", "l3-bug-06", "l3-bug-08", "mcq-27", "mcq-28", "mcq-29"),
    ),
    section(
        "review", "ورقة المراجعة: Singleton والمصانع", 6, ["singleton", "locking", "global-state", "factory-method", "simple-factory"],
        "أن تراجع الفخاخ والتعريفات قبل الامتحان.",
        table(["إذا رأيت", "تذكّر"],
              ["`__new__` و `__init__` معاً", "الاثنتان تعملان مع كل نداء"],
              ["`cls._instance` مقابل `self._instance`", "الأولى على الصنف وتبقى، والثانية على كائن واحد"],
              ["`return` داخل `if` في `__new__`", "النداء الثاني يعيد `None`"],
              ["ابن لصنف Singleton", "قد يحصل على نسخة أبيه"],
              ["قيمة في جدول المصنع بأقواس", "كائن مشترك، وليس وصفة"],
              ["`_shapes` على مستوى الصنف", "تعديلها عبر كائن يصل إلى كل المصانع"],
              ["صنف ملموس داخل الأب", "Factory Method مكسور"]),
        h("تعريفات بجملة واحدة"),
        table(["المصطلح", "الجملة"],
              ["Singleton", "يضمن نسخة واحدة ونقطة وصول واحدة إليها"],
              ["التحقق المزدوج", "فحص قبل القفل للسرعة، وفحص بعده للصحة"],
              ["Factory Method", "الأب يحدد متى يُنشأ المنتج، والابن يحدد نوعه"],
              ["Simple Factory", "مكان واحد يحوّل اسماً إلى كائن عبر جدول بحث"],
              ["السجل (registry)", "جدول تملؤه الأصناف بنفسها، فلا يُعدَّل المصنع"],
              ["حقن الاعتماد", "تمرير ما تحتاجه الدالة كمعامل بدل أن تبحث عنه"]),
        h("قبل أن تسلّم الورقة"),
        bullets("في أسئلة الخرج: اكتب عدد مرات `new` و `init` لكل نداء.", "في أسئلة الكتابة: `return` في `__new__` وفي `create`. نسيانهما أشهر خطأ.", "في أسئلة المقارنة: انتبه إلى ترتيب الطرفين «أ / ب» في الخيارات."),
        check("ما الجملة الصحيحة؟", ["Singleton يحل «أي نوع»", "Factory Method يحل «كم نسخة»", "Simple Factory يحل «أي نوع» بجدول"], 2,
              ["يحل سؤال العدد.", "يحل سؤال النوع بالوراثة.", "صحيح."]),
    ),
]
