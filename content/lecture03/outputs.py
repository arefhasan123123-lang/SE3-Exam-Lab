"""استنتاج الخرج — المحاضرة 3."""

from ..helpers import step

OUTPUTS = [
    dict(
        id="l3-out-01", title="ثلاثة أسماء لكائن واحد", level=1, topics=["singleton"], prelude="config",
        code='''\
a = ConfigManager()
b = ConfigManager()
a.set("app_name", "<<name>>")  #@set
print(a is b, b.get("app_name"))  #@p1

c = ConfigManager()  #@c
print(c.get("app_name"), c.get("theme"), c.get("theme", "dark"))  #@p2
b.set("theme", "light")
print(a.get("theme"), a == c)  #@p3
''',
        variants=[dict(name="Lab"), dict(name="Exam")],
        steps=[
            step("set p1", "`a` و `b` اسمان للكائن نفسه، فالتعديل عبر أحدهما يظهر عبر الآخر.", [0]),
            step("c p2", "النداء الثالث لا يعيد ضبط الإعدادات لأن `__init__` ترى `_initialized` صحيحة فتخرج. المفتاح `theme` غير موجود: تعود `None` مرة، والقيمة البديلة مرة.", [1]),
            step("p3", "التعديل الأخير وصل إلى الجميع. و `==` صحيحة لأن الكائن يساوي نفسه.", [2]),
        ],
        trap="`get` مع قيمة بديلة لا تحفظها في القاموس. القراءة التالية دون بديل ستعيد `None` من جديد.",
    ),
    dict(
        id="l3-out-02", title="من يُستدعى كل مرة؟", level=1, topics=["singleton"],
        code='''\
class Logger:
    _instance = None

    def __new__(cls, name):
        print("new")  #@new
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, name):
        print("init", name)  #@init
        self.name = name

first = Logger("A")  #@a
second = Logger("B")  #@b
print(first.name, second.name, first is second)  #@p
''',
        steps=[
            step("a new init", "النداء الأول: `__new__` ينشئ الكائن، ثم `__init__` يضع الاسم A.", [0, 1]),
            step("b new init", "النداء الثاني: `__new__` تعمل أيضاً وتعيد الكائن القديم، ثم تعمل `__init__` **عليه** مرة ثانية.", [2, 3]),
            step("p", "الكائن واحد، والتهيئة الثانية كتبت فوق الاسم. الاسمان يعرضان B.", [4]),
        ],
        trap="النمط يمنع كائناً ثانياً، ولا يمنع تهيئة ثانية. هذا سبب وجود `_initialized` في كود المحاضرة.",
    ),
    dict(
        id="l3-out-03", title="إعادة ضبط وذكرى قديمة", level=2, topics=["singleton", "global-state"], prelude="config",
        code='''\
old = ConfigManager()
old.set("environment", "<<env>>")
ConfigManager.reset()  #@reset
new = ConfigManager()  #@new
new.set("environment", "test")
print(old is new, old.get("environment"), new.get("environment"))  #@p1

old.set("app_name", "ghost")  #@ghost
print(ConfigManager().get("app_name"), ConfigManager() is new)  #@p2
''',
        variants=[dict(env="prod"), dict(env="staging")],
        steps=[
            step("reset new p1", "`reset` تمسح المرجع في الصنف فقط. الكائن القديم ما زال حياً لأن المتغير `old` يشير إليه، ويحتفظ بقيمته.", [0]),
            step("ghost p2", "الكتابة في الكائن القديم لا تصل إلى أحد غيره. النسخة الحالية تحمل الاسم الافتراضي `LabCourse`.", [1]),
        ],
        trap="بعد `reset` قد يوجد كائنان في البرنامج: واحد في الصنف، وآخر عند من احتفظ بمرجع قديم.",
    ),
    dict(
        id="l3-out-04", title="ابن يرث النسخة", level=3, topics=["singleton"],
        code='''\
class Config:
    _instance = None

    def __new__(cls):
        if cls._instance is None:  #@chk
            cls._instance = super().__new__(cls)  #@mk
        return cls._instance

    def __init__(self):
        self.kind = type(self).__name__  #@init

class TestConfig(Config):
    def __init__(self):
        super().__init__()
        self.debug = True

base = Config()
child = TestConfig()  #@child
print(child is base, type(child).__name__, hasattr(child, "debug"))  #@p1

Config._instance = None
child = TestConfig()  #@child2
base = Config()  #@base2
print(child is base, type(child).__name__, child.debug)  #@p2
''',
        steps=[
            step("child chk p1", "`TestConfig._instance` غير معرّفة فيه، فيجد البحث قيمة الأب وهي كائن `Config`. يعيده `__new__`، ولأنه ليس من نوع `TestConfig` لا تُستدعى `__init__` إطلاقاً، فلا يوجد `debug`.", [0]),
            step("child2 mk base2 p2", "بعد التصفير يُنشأ الابن أولاً، والإسناد `cls._instance = ...` يكتب في `TestConfig` نفسه لا في الأب. لذلك يبقى الأب بلا نسخة، وينشئ `Config()` كائناً آخر.", [1]),
        ],
        trap="القراءة عبر `cls` تصعد إلى الأب، والكتابة عبر `cls` تبقى في الابن. ترتيب الإنشاء يغيّر النتيجة.",
    ),
    dict(
        id="l3-out-05", title="منشئ يعرف متى", level=1, topics=["factory-method"],
        code='''\
class Creator:
    def create(self, name):
        raise NotImplementedError

    def deliver(self, name):
        print("prepare")  #@prep
        product = self.create(name)  #@call
        print("send", product)  #@send
        return len(product)

class Letter(Creator):
    def create(self, name):
        print("make letter")  #@letter
        return f"<{name}>"

class Parcel(Letter):
    def create(self, name):
        return "box:" + super().create(name)  #@parcel

print(Letter().deliver("<<a>>"))  #@p1
print(Parcel().deliver("<<b>>"))  #@p2
''',
        variants=[dict(a="Lina", b="Omar"), dict(a="Rana", b="Sam")],
        steps=[
            step("prep letter send p1", "الخطوات في الأب ثابتة: تجهيز، ثم إنشاء، ثم إرسال. سطر `make letter` يُطبع في الوسط لأن الإنشاء يقع بين الطباعتين. الطول يشمل القوسين `<` و `>`.", [0, 1, 2, 3]),
            step("parcel letter p2", "`Parcel` يستدعي `create` الأب `Letter` فتُطبع رسالته، ثم يضيف `box:`. الطول = 4 + 2 + طول الاسم.", [4, 5, 6, 7]),
        ],
        trap="`return` في `deliver` يعيد الطول لا المنتج، و `print` الخارجية تطبعه في سطر مستقل.",
    ),
    dict(
        id="l3-out-06", title="قنوات وتسلسل", level=2, topics=["factory-method", "simple-factory"], prelude="notify",
        code='''\
class LoudSMSCreator(SMSCreator):
    def notify(self, recipient, message):
        return super().notify(recipient, message.upper()) + "!"  #@loud

creators = [EmailCreator(), LoudSMSCreator(), PushCreator()]
for creator in creators:
    print(creator.notify("lina", "exam at 9"))  #@loop

print(type(creators[1].create("x")).__name__, isinstance(creators[1], NotificationCreator))  #@p1
try:
    send_notification("Email", "lina", "hi")  #@bad
except ValueError as error:
    print(error, type(error.__cause__).__name__)  #@p2
''',
        steps=[
            step("loop", "`EmailCreator` يستخدم `notify` الأب كما هي.", [0]),
            step("loud loop", "الابن أعاد تعريف `notify` وليس `create`: يكبّر الرسالة، ثم يترك الأب يكمل، ثم يضيف علامة التعجب إلى النص المعاد.", [1]),
            step("loop", "`PushCreator` كالأول.", [2]),
            step("p1", "المنتج ما زال `SMSNotification` لأن `create` موروثة.", [3]),
            step("bad p2", "مفاتيح القاموس في `send_notification` بأحرف صغيرة ولا توجد `lower()`، فـ `\"Email\"` غير معروفة. السبب الأصلي محفوظ بفضل `from exc`.", [4]),
        ],
        trap="`ShapeFactory` توحّد حالة الأحرف، و `send_notification` لا تفعل. لا تنقل سلوك دالة إلى أخرى.",
    ),
    dict(
        id="l3-out-07", title="مصنع الأشكال تحت الضغط", level=2, topics=["simple-factory"], prelude="shapes3",
        code='''\
factory = ShapeFactory()
for kind, *sizes in (("square", <<s>>), ("Rectangle", 2), ("circle", 0), ("hexagon", 2), ("TRIANGLE", 3, <<h>>)):
    try:
        shape = factory.create(kind, *sizes)
        print(shape.draw(), shape.area())  #@ok
    except ValueError as error:
        print("ValueError:", error)  #@val
    except TypeError:
        print("TypeError")  #@type
''',
        variants=[dict(s=4, h=2), dict(s=5, h=4)],
        derive=lambda v: dict(sa=v["s"] ** 2, ta=0.5 * 3 * v["h"]),
        steps=[
            step("ok", "المربع: `side * side` عددان صحيحان فالناتج `<<sa>>` دون فاصلة.", [0]),
            step("type", "المستطيل يحتاج بعدين ومررنا واحداً، فيفشل استدعاء المُنشئ بـ `TypeError`.", [1]),
            step("val", "الدائرة معروفة، لكن نصف القطر صفر يرفضه مُنشئها. نوع الاستثناء هو نفسه نوع «شكل غير معروف»، والرسالة تفرّق بينهما.", [2]),
            step("val", "السداسي غير موجود في الجدول. الرسالة تعرض النص كما كُتب لا بعد `upper()`.", [3]),
            step("ok", "المثلث: الضرب بـ `0.5` يجعل الناتج `float`، أي `<<ta>>`.", [4]),
        ],
        trap="لكل فشل مصدر مختلف: الجدول، أو عدد المعاملات، أو تحقق المُنشئ. حدد أين توقف التنفيذ.",
    ),
    dict(
        id="l3-out-08", title="سجل مشترك بين المصانع", level=3, topics=["simple-factory"],
        code='''\
class Factory:
    _makers = {"a": str}

    def register(self, key, maker):
        self._makers[key] = maker  #@reg

    def create(self, key, value):
        return self._makers[key](value)

class PrivateFactory(Factory):
    def __init__(self):
        self._makers = dict(self._makers)  #@copy

one, two, private = Factory(), Factory(), PrivateFactory()
one.register("b", list)  #@r1
print(two.create("b", "xy"), "b" in private._makers)  #@p1

private.register("c", tuple)  #@r2
print("c" in one._makers, private.create("c", "xy"))  #@p2
two._makers = {}  #@shadow
print(len(one._makers), len(two._makers), len(Factory._makers))  #@p3
''',
        steps=[
            step("reg r1 p1", "`_makers` معرّفة على الصنف، فالتسجيل عبر `one` يعدّل القاموس الذي يراه `two`. أما `private` فنسخ القاموس عند إنشائه، قبل إضافة `b`.", [0]),
            step("copy r2 p2", "التسجيل في النسخة الخاصة لا يصل إلى الآخرين.", [1]),
            step("shadow p3", "الإسناد `two._makers = {}` ينشئ حقلاً على الكائن `two` يحجب قاموس الصنف، ولا يمسحه.", [2]),
        ],
        trap="`self._makers[key] = ...` تعديل للمشترك، و `self._makers = ...` إنشاء حقل خاص. حرفان يغيّران المعنى.",
    ),
    dict(
        id="l3-out-09", title="منشئات محفوظة أم أصناف؟", level=3, topics=["simple-factory", "factory-method"],
        code='''\
class Ticket:
    count = 0

    def __init__(self):
        Ticket.count += 1  #@cnt
        self.number = Ticket.count
        self.seats = []

ready = {"vip": Ticket()}  #@ready
lazy = {"vip": Ticket}  #@lazy

def from_ready(kind):
    return ready[kind]

def from_lazy(kind):
    return lazy[kind]()  #@call

a, b = from_ready("vip"), from_ready("vip")
a.seats.append("A1")
print(a is b, b.seats, Ticket.count)  #@p1
c, d = from_lazy("vip"), from_lazy("vip")
c.seats.append("B1")
print(c is d, d.seats, d.number, Ticket.count)  #@p2
''',
        steps=[
            step("ready lazy cnt p1", "القاموس الأول يخزن **كائناً** أُنشئ مرة عند بناء القاموس، فكل طلب يعيد الكائن نفسه ومقاعده مشتركة. والثاني يخزن الصنف دون إنشاء شيء. العدد حتى الآن 1.", [0]),
            step("call p2", "استدعاء الصنف ينشئ كائناً جديداً في كل مرة: الرقمان 2 و 3، والمقاعد منفصلة.", [1]),
        ],
        trap="الأقواس داخل القاموس هي الفرق كله: `Ticket()` كائن جاهز، و `Ticket` وصفة لصنع كائنات.",
    ),
    dict(
        id="l3-out-10", title="سباق على الإنشاء", level=3, topics=["locking"],
        code='''\
class Store:
    instance = None
    created = 0

def get(second_check):
    if Store.instance is None:  #@outer
        yield "waiting"  #@wait
        if second_check and Store.instance is not None:  #@inner
            return
        Store.created += 1  #@make
        Store.instance = object()

def race(second_check):
    Store.instance, Store.created = None, 0
    threads = [get(second_check), get(second_check)]
    for thread in threads:
        next(thread)  #@start
    for thread in threads:
        next(thread, None)  #@finish
    late = next(get(second_check), "skipped")  #@late
    return Store.created, late

print(race(False))  #@p1
print(race(True))  #@p2
''',
        steps=[
            step("outer start finish make p1", "كل مولّد يمثل خيطاً. الاثنان اجتازا التحقق الخارجي قبل أن ينشئ أحدهما شيئاً، ثم أكمل كل منهما وأنشأ. نسختان. الطلب المتأخر يجد نسخة موجودة فينتهي المولّد دون `yield`، وتعيد `next` القيمة البديلة.", [0]),
            step("inner p2", "مع التحقق الثاني: الأول أنشأ، والثاني عاد من الانتظار فسأل من جديد ووجد النسخة، فخرج. نسخة واحدة.", [1]),
        ],
        trap="التحقق الخارجي وحده لا يحمي من شيء. الذي يحمي هو السؤال **بعد** الحصول على القفل.",
    ),
    dict(
        id="l3-out-11", title="اختبار يلوّث جاره", level=2, topics=["global-state"], prelude="config",
        code='''\
def price(amount, config=None):
    config = config or ConfigManager()  #@which
    return amount * float(config.get("tax", "1.1"))

class FakeConfig:
    def get(self, key, default=None):
        return "2"

def test_custom_tax():
    ConfigManager().set("tax", "1.5")
    return price(100) == 150.0

def test_default_tax():
    return round(price(100), 2) == 110.0

print(test_default_tax(), test_custom_tax(), test_default_tax())  #@p1
ConfigManager.reset()
print(test_default_tax(), price(10, FakeConfig()))  #@p2
''',
        steps=[
            step("which p1", "الاختبار الأول ينجح لأن المفتاح غير موجود. الثاني يكتب الضريبة في النسخة العالمية وينجح. والأول نفسه يفشل عند تكراره، لأن أثر الثاني بقي.", [0]),
            step("which p2", "بعد التنظيف يعود النجاح. وعند حقن إعدادات خاصة لا تُلمس النسخة العالمية إطلاقاً: 10 × 2.0.", [1]),
        ],
        trap="اختبار ينجح أو يفشل حسب ترتيب التشغيل هو العَرَض الأوضح للحالة العامة.",
    ),
]
