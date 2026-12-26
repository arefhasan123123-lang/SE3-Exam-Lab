"""الشرح التفاعلي للمحاضرة 4."""

from ..helpers import analogy, bullets, callout, check, code, erratum, h, p, practice, section, table, trace, whatif

STUDY = [
    section(
        "from-one-to-family", "من منتج واحد إلى عائلة", 6, ["abstract-factory"],
        "أن تميّز بين «أي صنف؟» و «أي مجموعة أصناف؟» قبل اختيار النمط.",
        analogy("غرفة نوم من متجر الأثاث", "تختار طراز «كلاسيكي» فيصلك سرير وخزانة ومرآة من الطراز نفسه. لو اخترت كل قطعة وحدها من مستودع مختلف، فقد يصلك سرير خشبي مع خزانة معدنية. كل قطعة سليمة، والغرفة خاطئة.",
                ["الطراز", "العائلة"], ["القطعة", "المنتج `Shape`"], ["المتجر الذي يبيع طرازاً واحداً", "المصنع الملموس"], ["الزبون", "`render_shapes`"]),
        p("في المحاضرة السابقة كان السؤال «أي منتج ننشئ؟». الآن المنتج جزء من مجموعة يجب أن تظهر متوافقة: زر داكن مع مربع اختيار داكن، ومستطيل مستدير مع مربع مستدير."),
        code("المشكلة: عميل يختار الأصناف بنفسه", '''\
def draw_icon(rounded):
    if rounded:
        return [RoundedRectangle().draw(), Square().draw()]      # نسي تغيير الثاني
    return [Rectangle().draw(), Square().draw()]

print(draw_icon(True))
''', prelude="families", note="لا استثناء ولا رسالة. النتيجة عائلتان مخلوطتان، ولن يكتشفها إلا من ينظر إلى الشاشة."),
        table(["النمط", "السؤال", "ما يضمنه"],
              ["Factory Method", "أي منتج واحد؟", "تأجيل النوع إلى الصنف الفرعي"],
              ["Abstract Factory", "أي عائلة منتجات؟", "توافق المنتجات داخل العائلة"],
              ["Prototype", "كيف ننسخ كائناً جاهزاً؟", "استقلال النسخ عن الأصل"]),
        callout("exam", "لا تختر Abstract Factory لمجرد وجود منتجين. اختره عندما يتحقق شرطان: خلط المنتجات خطأ، والعائلة تُستبدل كوحدة واحدة."),
        check("تطبيق فيه فاتورة وتقرير، ولا علاقة بين شكليهما. هل يناسبه Abstract Factory؟", ["نعم، لأن فيه منتجين", "لا، لا يوجد شرط توافق"], 1,
              ["عدد المنتجات وحده لا يكفي.", "صحيح. التوافق هو سبب وجود النمط."]),
        practice("mcq-37", "mcq-48"),
    ),
    section(
        "abstract-factory", "عقد العائلة", 10, ["abstract-factory"],
        "أن تكتب مصنعاً مجرداً وعائلة كاملة، وتشرح لماذا لا يتغير العميل.",
        p("المصنع المجرد يعلن دالة إنشاء لكل منتج، دون أن يذكر أي صنف ملموس. كل مصنع فرعي يملأ الدوال كلها من عائلة واحدة. والعميل يستقبل المصنع ويطلب منه."),
        trace("مصنع واحد يغذي العميل", '''\
class Sharp:
    def rectangle(self):
        return "sharp rectangle"  #@sr

    def square(self):
        return "sharp square"  #@ss

class Rounded:
    def rectangle(self):
        return "rounded rectangle"  #@rr

    def square(self):
        return "rounded square"  #@rs

def render(factory):
    first = factory.rectangle()  #@first
    second = factory.square()  #@second
    return [first, second]  #@ret

for factory in (Sharp(), Rounded()):
    print(render(factory))  #@loop
''',
              ("first", 1, ["type(factory).__name__"], "العميل يطلب المستطيل من المصنع الذي وصله. لا يذكر اسم صنف."),
              ("second", 1, ["first"], "ويطلب المربع من **المصنع نفسه**. هذا ما يضمن التوافق."),
              ("ret", 1, ["first", "second"], "العائلة الحادة كاملة."),
              ("first", 2, ["type(factory).__name__"], "الكود نفسه، ومصنع آخر."),
              ("ret", 2, ["first", "second"], "تغيّر المنتجان معاً دون أي شرط داخل `render`.")),
        whatif("ماذا لو كسرنا العقد؟",
               ("نسينا دالة في المصنع الجديد", '''\
class Dotted(AbstractFactory):
    def create_rectangle(self):
        return Rectangle()

try:
    Dotted()
except TypeError as error:
    print("create_square" in str(error))''', "`ABC` ترفض الإنشاء وتذكر الدالة الناقصة.", "families"),
               ("ورثنا من مصنع ملموس ونسينا الدالة نفسها", '''\
class Dotted(RoundedShapeFactory):
    def create_rectangle(self):
        return Rectangle()

print(render_shapes(Dotted()))''', "لا خطأ، بل عائلة مخلوطة. ارث من المجرد عندما تكتب عائلة جديدة.", "families"),
               ("أنشأ العميل منتجاً بنفسه", '''\
def render(factory):
    return [Rectangle().draw(), factory.create_square().draw()]

print(render(RoundedShapeFactory()))''', "هذا سؤال الأتمتة 50: العقد `Shape` محترم، والتوافق مكسور.", "families")),
        callout("why", "الاختبار `test_families_are_consistent` في المحاضرة يفحص **نوع** كل منتج. اختبار النص المطبوع وحده يثبت أن المنتج يعمل، ولا يثبت أنه من العائلة الصحيحة."),
        check("أضفنا عائلة `HighContrast`. ما الذي يُعدَّل في `render_shapes`؟", ["شرط جديد", "لا شيء", "نوع الإرجاع"], 1,
              ["الشروط اختفت من العميل أصلاً.", "صحيح، وهذا مبدأ الفتح/الإغلاق.", "ما زالت تعيد نصوصاً."]),
        practice("l4-out-01", "l4-wr-01", "l4-wr-08", "l4-wr-09", "l4-bug-03", "l4-bug-05", "mcq-39", "mcq-47", "mcq-50"),
    ),
    section(
        "producer", "مصنع المصانع واتجاه التغيير", 8, ["producer"],
        "أن تضع قرار العائلة في مكان واحد، وتحسب كلفة إضافة عائلة وكلفة إضافة منتج.",
        analogy("لوحة قطارات", "إضافة خط جديد تعني تعليق سطر جديد. إضافة عمود «عدد المقاعد» تعني فتح كل سطر موجود وتعبئته. اللوحة نفسها سهلة في اتجاه وصعبة في الآخر.",
                ["سطر جديد", "عائلة جديدة"], ["عمود جديد", "منتج جديد"], ["موظف الاستعلامات", "`FactoryProducer`"]),
        p("من يختار العائلة؟ قرار واحد عند بداية البرنامج: ملف إعدادات أو معامل سطر أوامر. `FactoryProducer` يضع الشرط في مكان واحد بدل تكراره."),
        code("القرار في نقطة واحدة", '''\
for flag in (False, True):
    factory = FactoryProducer.get_factory(flag)
    print(type(factory).__name__, render_shapes(factory))
''', prelude="families", source="abstract_factory.py، صفحة 4", note="`get_factory` دالة ساكنة (`@staticmethod`)، فتُستدعى على الصنف مباشرة."),
        table(["التغيير", "ما يُضاف", "ما يُعدَّل"],
              ["عائلة ثالثة", "مصنع واحد + منتجاته", "سطر الاختيار في `FactoryProducer` فقط"],
              ["منتج `Triangle`", "صنف منتج لكل عائلة", "العقد المجرد + كل مصنع ملموس"]),
        whatif("ماذا يحدث لحظة إضافة منتج إلى العقد؟",
               ("أضفنا الدالة المجردة ولم نعدّل المصانع", '''\
class AbstractFactory2(AbstractFactory):
    @abstractmethod
    def create_triangle(self): ...

class Sharp2(ShapeFactory, AbstractFactory2):
    pass

try:
    Sharp2()
except TypeError:
    print("every old factory is broken")''', "المصانع القديمة تتوقف عن العمل حتى تنفّذ الدالة. هذا ثمن معلن، وهو أفضل من نقص صامت.", "families"),
               ("نسينا قوسي الإنشاء في أحد الفرعين", '''\
factory = RoundedShapeFactory if True else ShapeFactory()
try:
    factory.create_square()
except TypeError as error:
    print("self" in str(error))''', "القوسان يخصان الفرع الثاني وحده. الرسالة تشكو من `self` ناقص.", "families")),
        callout("exam", "سؤال متكرر: «كم صنفاً تعدّل؟». لإضافة منتج إلى عائلتين: 3 أصناف معدَّلة (العقد والمصنعان) وصنفا منتج جديدان. لإضافة عائلة بمنتجين: 0 معدَّلة و 3 جديدة، ما عدا سطر الاختيار."),
        check("مشروع يضيف منتجات كل شهر، والعائلات ثابتة. هل Abstract Factory مريح؟", ["نعم", "لا"], 1,
              ["كل منتج جديد يفتح العقد وكل المصانع.", "صحيح. النمط يخدم اتجاه إضافة العائلات."]),
        practice("l4-out-09", "l4-out-11", "l4-wr-02", "l4-wr-04", "l4-bug-07", "mcq-38", "mcq-40", "mcq-46", "mcq-49"),
    ),
    section(
        "copying", "Prototype: انسخ، لكن بأي عمق؟", 12, ["copying"],
        "أن تتوقع ما يبقى مشتركاً بعد كل نوع من النسخ، دون تشغيل الكود.",
        analogy("ملف جاهز في المكتبة", "تصوّر نموذج الاستمارة بدل كتابتها كل مرة. لكن إذا كانت الاستمارة تقول «انظر الملحق المعلّق على الحائط»، فكل النسخ تشير إلى الملحق نفسه. من يكتب عليه يكتب على الجميع. النسخ العميق يصوّر الملحق أيضاً.",
                ["الاستمارة", "النموذج"], ["الملحق على الحائط", "قاموس `style`"], ["تصوير الورقة فقط", "`copy.copy`"], ["تصوير الورقة وملاحقها", "`copy.deepcopy`"]),
        p("يفيد Prototype عندما يكون إعداد الكائن مكلفاً: قراءة ملف، أو ضبط عشرات الحقول. نحتفظ بكائن مضبوط وننسخه. والشرط الحاسم هو استقلال النسخة."),
        trace("أين يذهب التعديل؟", '''\
import copy

class Shape:
    def __init__(self, size, style):
        self.size = size
        self.style = style

base = Shape(10, {"fill": "red"})  #@base
flat = copy.copy(base)  #@flat
deep = copy.deepcopy(base)  #@deep
flat.size = 99  #@size
flat.style["fill"] = "gold"  #@fill
print(base.size, base.style)  #@p1
print(deep.size, deep.style)  #@p2
''',
              ("flat", 1, ["base.style"], "نسخة سطحية: كائن جديد، وحقوله تشير إلى القيم نفسها."),
              ("deep", 1, ["flat.style is base.style"], "القاموس مشترك بين `base` و `flat`. الآن ننسخ بعمق."),
              ("size", 1, ["deep.style is base.style"], "القاموس العميق مستقل. نغيّر حجم النسخة السطحية."),
              ("fill", 1, ["flat.size", "base.size"], "الحجم إسناد على كائن مستقل، فلم يتأثر الأصل. والآن نعدّل **داخل** القاموس."),
              ("p1", 1, ["base.style", "flat.style"], "الأصل تغيّر لونه، لأن القاموس واحد."),
              ("p2", 1, ["deep.style"], "النسخة العميقة لم تتأثر.")),
        table(["الطريقة", "كائن جديد؟", "ما بداخله جديد؟"],
              ["`b = a`", "لا", "لا"], ["`copy.copy(a)`", "نعم", "لا"], ["`dataclasses.replace(a, size=5)`", "نعم", "لا"], ["`dict(d)` و `list(x)`", "نعم", "المستوى الأول فقط"], ["`copy.deepcopy(a)`", "نعم", "نعم، عدا حقول الصنف"]),
        whatif("تفاصيل يسأل عنها الامتحان",
               ("هل يعمل المُنشئ عند النسخ؟", '''\
import copy

class Report:
    built = 0
    def __init__(self):
        Report.built += 1

copy.deepcopy(Report())
print(Report.built)''', "لا. النسخ لا يستدعي `__init__`، وهذا مصدر التوفير."),
               ("حقل على مستوى الصنف", '''\
import copy

class Stamp:
    colors = ["red"]

twin = copy.deepcopy(Stamp())
twin.colors.append("blue")
print(Stamp.colors)''', "`deepcopy` تنسخ حقول الكائن فقط، والقائمة على الصنف."),
               ("نسخ يدوي نسي مستوى", '''\
layers = [{"z": 1}]
twin = list(layers)
twin[0]["z"] = 9
print(layers)''', "القائمة جديدة، والقاموس داخلها مشترك. تحتاج `[dict(x) for x in layers]`.")),
        erratum("الصنف `Shape` مطبوع دون `@dataclass`", "5",
                "الصفحة تعرض `class Shape:` مباشرة مع حقول و `field(default_factory=dict)`. دون المزخرف لا يوجد مُنشئ يستقبل القيم. المزخرف موجود في ملف الكود المرافق وسقط من الصفحة.",
                '''\
from dataclasses import field

class Shape:
    name: str
    size: float
    style: dict[str, str] = field(default_factory=dict)

Shape("Circle", 10, {"fill": "red"})''',
                '''\
from dataclasses import dataclass, field

@dataclass
class Shape:
    name: str
    size: float
    style: dict[str, str] = field(default_factory=dict)

print(Shape("Circle", 10, {"fill": "red"}))''',
                "`@dataclass` هو الذي يقرأ الحقول ويولّد `__init__`. وإذا كتبت الصنف على الورق فلا تنسه، ولا تنسَ `import copy` لأجل `clone`."),
        check("نفّذنا `b = copy.copy(a)` ثم `b.style = {}`. هل يتغير `a.style`؟", ["نعم، القاموس مشترك", "لا"], 1,
              ["كان مشتركاً، لكن هذا **إسناد** لحقل في `b` لا تعديل داخل القاموس.", "صحيح. الإسناد يغيّر ما يشير إليه `b` فقط."]),
        practice("l4-out-02", "l4-out-05", "l4-out-06", "l4-out-07", "l4-out-08", "l4-wr-03", "l4-wr-06", "l4-bug-02", "l4-bug-06", "l4-bug-08", "l4-bug-10", "mcq-41"),
    ),
    section(
        "registry", "ShapeCache: سجل النماذج", 9, ["registry"],
        "أن تحدد أي باب في السجل محمي وأي باب مفتوح.",
        analogy("مكتبة القوالب", "تطلب «قالب سيرة ذاتية» فيعطونك نسخة، ويبقى الأصل في الدرج. لكن من أودع القالب ما زال يحمل مفتاح الدرج، ويستطيع تعديل الأصل.",
                ["الدرج", "`_prototypes`"], ["تسليم نسخة", "`get` ← `clone()`"], ["المودِع الذي يحمل المفتاح", "`register` تحفظ المرجع نفسه"]),
        trace("بابان مختلفان", '''\
import copy

class Cache:
    def __init__(self):
        self.items = {}

    def register(self, name, style):
        self.items[name] = style  #@reg

    def get(self, name):
        return copy.deepcopy(self.items[name])  #@get

cache = Cache()
mine = {"fill": "black"}
cache.register("star", mine)  #@call
first = cache.get("star")  #@first
first["fill"] = "gold"  #@gold
mine["fill"] = "white"  #@white
print(cache.get("star"), first)  #@p
''',
              ("reg", 1, ["name", "style"], "التسجيل يحفظ القاموس الذي أعطيناه، دون نسخ."),
              ("get", 1, ["self.items['star']"], "الطلب ينسخ قبل التسليم."),
              ("gold", 1, ["first is mine"], "العميل يعدّل نسخته."),
              ("white", 1, ["cache.items['star']"], "السجل لم يتأثر بتعديل العميل. الآن يعدّل المودِع قاموسه."),
              ("p", 1, ["cache.items['star']"], "تغيّر النموذج، لأن السجل يحمل المرجع نفسه.")),
        erratum("«سجل النماذج يمنع تسريب النموذج الأصلي»", "7",
                "الخلاصة تقول إن السجل يمنع تسريب الأصل إلى العملاء. هذا صحيح في `get` فقط. من يستدعي `register` يحتفظ بمرجع إلى النموذج، ويستطيع تغييره. وهذا ما يؤكده سؤال الأتمتة 51.",
                '''\
cache = ShapeCache()
star = Shape("Star", 5, {"fill": "black"})
cache.register("star", star)
star.style["fill"] = "white"
print(cache.get("star").style["fill"])''',
                '''\
class SafeCache(ShapeCache):
    def register(self, name, shape):
        super().register(name, shape.clone())

cache = SafeCache()
star = Shape("Star", 5, {"fill": "black"})
cache.register("star", star)
star.style["fill"] = "white"
print(cache.get("star").style["fill"])''',
                "النسخ عند التسجيل يغلق الباب الثاني. في الامتحان أجب حسب كود المحاضرة: الناتج `white`.", prelude="prototype", note=True),
        whatif("ماذا لو تغيّر `get`؟",
               ("أعاد النموذج نفسه", '''\
class LeakyCache(ShapeCache):
    def get(self, name):
        return self._prototypes[name]

cache = LeakyCache()
cache.load()
cache.get("circle").style["fill"] = "gold"
print(cache.get("circle").style["fill"])''', "العميل الأول أفسد الدائرة على كل من بعده.", "prototype"),
               ("طبعنا الاستثناء", '''\
cache = ShapeCache()
try:
    cache.get("star")
except KeyError as error:
    print(error)
    print(error.args[0])''', "طباعة `KeyError` تضيف علامتي تنصيص حول الرسالة. انتبه لهما في أسئلة الخرج.", "prototype")),
        callout("trap", "`ShapeCache.get` ترفع `KeyError`، و `ShapeFactory.create` في المحاضرة 3 ترفع `ValueError`. الدالتان متشابهتان، والنوع مختلف."),
        check("أي سطر يحمي النموذج من العميل؟", ["`self._prototypes[name] = shape`", "`return prototype.clone()`", "`return sorted(self._prototypes)`"], 1,
              ["هذا هو الباب المفتوح.", "صحيح.", "هذا يعيد قائمة أسماء جديدة فقط."]),
        practice("l4-out-03", "l4-out-04", "l4-wr-05", "l4-wr-10", "l4-bug-01", "l4-bug-04", "l4-bug-09", "mcq-42", "mcq-43", "mcq-44", "mcq-51"),
    ),
    section(
        "resources", "ما لا يُنسخ، وكيف تختار", 7, ["resources"],
        "أن تقرر لكل حقل: يُنسخ أم يُشارَك أم يُصفَّر، وأن تبرر اختيار النمط.",
        analogy("نسخ بيت", "تنسخ مخطط البيت وأثاثه. لكن لا تنسخ خط الهاتف: النسختان إما تتشاركان الخط، أو تحصل النسخة على خط جديد.",
                ["الأثاث", "حقول عادية تُنسخ"], ["خط الهاتف", "اتصال أو قفل"], ["خط جديد", "مورد جديد في `clone`"]),
        code("deepcopy ترفض القفل", '''\
import copy, threading

class Job:
    def __init__(self):
        self.tags = ["a"]
        self.lock = threading.Lock()

    def clone(self):
        other = copy.copy(self)             # نسخة سطحية أولاً
        other.tags = list(self.tags)        # حقل يُنسخ
        other.lock = threading.Lock()       # مورد جديد
        return other

job = Job()
try:
    copy.deepcopy(job)
except TypeError as error:
    print("TypeError")
twin = job.clone()
twin.tags.append("b")
print(job.tags, twin.lock is job.lock)
''', note="القرار مكتوب سطراً سطراً. من يقرأ `clone` يعرف مصير كل حقل."),
        table(["الموقف", "الاختيار", "الكلمة الحاسمة"],
              ["أزرار وقوائم يجب أن تتوافق", "Abstract Factory", "توافق"],
              ["أشكال معدّة من ملف إعدادات، وإعدادها بطيء", "Prototype مع سجل", "وقت التشغيل، مكلف"],
              ["كائن بحقلين بسيطين", "إنشاء مباشر", "بسيط"],
              ["كائن فيه اتصال شبكة", "تجنب Prototype أو خصص `clone`", "مورد"]),
        callout("why", "يمكن الجمع بينهما: مصنع مجرد يستخدم سجل نماذج في داخله، فيعطي توافق العائلة وسرعة النسخ. هذا جواب جيد لـ «مهمة 5» إذا ذكرت سبب كل جزء."),
        check("أي كائن لا يناسبه Prototype؟", ["شكل له قاموس متداخل", "كائن يحمل قفلاً", "كائن بطيء الإعداد"], 1,
              ["النسخ العميق يعالجه.", "صحيح.", "هذه أفضل حالة للنمط."]),
        practice("l4-out-10", "l4-wr-07", "mcq-45", "mcq-52"),
    ),
    section(
        "review", "ورقة المراجعة: العائلات والنسخ", 6, ["abstract-factory", "producer", "copying", "registry", "resources"],
        "أن تراجع الفخاخ والتعريفات قبل الامتحان.",
        table(["إذا رأيت", "تذكّر"],
              ["`copy.copy` أو `replace`", "الحقول المتداخلة مشتركة"],
              ["`x.style[...] = ` بعد نسخ سطحي", "التعديل يصل إلى الأصل"],
              ["`x.style = ...` بعد أي نسخ", "الإسناد يخص `x` وحده"],
              ["`register(name, obj)`", "السجل يحفظ المرجع نفسه"],
              ["`Rectangle()` داخل العميل", "عائلتان مخلوطتان دون خطأ"],
              ["`A() if c else B()`", "افحص القوسين في الفرعين"],
              ["`print(KeyError(...))`", "الرسالة بين علامتي تنصيص"]),
        h("تعريفات بجملة واحدة"),
        table(["المصطلح", "الجملة"],
              ["Abstract Factory", "عقد لإنشاء عائلة منتجات متوافقة دون ذكر أصنافها"],
              ["مصنع المصانع", "مكان واحد يختار العائلة وقت التشغيل"],
              ["Prototype", "إنشاء كائن جديد بنسخ كائن مضبوط"],
              ["نسخ سطحي", "كائن جديد يشارك الأصل في محتوياته المتداخلة"],
              ["نسخ عميق", "كائن جديد بمحتويات جديدة على كل المستويات"],
              ["سجل النماذج", "قاموس أسماء يعيد نسخة مستقلة عند كل طلب"]),
        h("قبل أن تسلّم الورقة"),
        bullets("في أسئلة النسخ: ارسم سهماً من كل حقل متداخل إلى قاموسه، ثم نفّذ التعديل على السهم.", "في أسئلة الكتابة: `import copy` و `@dataclass` و `field(default_factory=dict)`.", "في أسئلة المقارنة: اذكر اتجاه التغيير، فهو جوهر الجواب."),
        check("ما الجملة الصحيحة؟", ["إضافة منتج أسهل من إضافة عائلة", "`copy.copy` تكفي لكائن حقوله نصوص وأعداد", "`get` في السجل يعيد النموذج"], 1,
              ["العكس هو الصحيح.", "صحيح. القيم غير القابلة للتعديل لا خطر من مشاركتها.", "يعيد نسخة منه."]),
    ),
]
