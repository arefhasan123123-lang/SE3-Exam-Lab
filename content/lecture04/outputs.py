"""استنتاج الخرج — المحاضرة 4."""

from ..helpers import step

OUTPUTS = [
    dict(
        id="l4-out-01", title="ابن يغيّر منتجاً واحداً", level=1, topics=["abstract-factory"], prelude="families",
        code='''\
class DottedSquare(Square):
    def draw(self):
        return "dotted " + super().draw()  #@dot

class MixedFactory(<<base>>):
    def create_square(self):  #@sq
        return DottedSquare()

for line in render_shapes(MixedFactory()):  #@loop
    print(line)
print(isinstance(MixedFactory().create_square(), Square))  #@p1
print(isinstance(MixedFactory(), ShapeFactory))  #@p2
''',
        variants=[dict(base="RoundedShapeFactory"), dict(base="ShapeFactory")],
        derive=lambda v: dict(rect="مستديراً" if v["base"].startswith("R") else "حاداً", yes="ليس ابناً لها" if v["base"].startswith("R") else "ابن مباشر لها"),
        steps=[
            step("loop", "المستطيل موروث من `<<base>>`، فيأتي <<rect>>.", [0]),
            step("dot sq loop", "المربع أُعيد تعريفه. `DottedSquare` يستدعي رسم المربع الحاد ثم يضيف الكلمة قبله.", [1]),
            step("p1", "`DottedSquare` يرث من `Square` بغض النظر عن المصنع الذي أنشأه.", [2]),
            step("p2", "المصنع يرث من `<<base>>`، فبالنسبة إلى `ShapeFactory` هو <<yes>>.", [3]),
        ],
        trap="المصنع التزم بالعقد `AbstractFactory` كاملاً، ومع ذلك قد يخلط عائلتين. `ABC` تفحص وجود الدوال، ولا تفحص التوافق.",
    ),
    dict(
        id="l4-out-02", title="نسخة عميقة ونسخة سطحية", level=1, topics=["copying"], prelude="prototype",
        code='''\
base = Shape("Circle", <<n>>, {"fill": "<<c>>"})
deep = base.clone()  #@deep
flat = copy.copy(base)  #@flat

flat.size = 99  #@size
flat.style["fill"] = "gold"  #@fill
print(base.size, base.style["fill"])  #@p1
print(deep.size, deep.style["fill"])  #@p2
print(flat.style is base.style, deep.style is base.style)  #@p3
''',
        variants=[dict(n=7, c="red"), dict(n=12, c="blue")],
        steps=[
            step("flat size fill p1", "`size` إسناد على كائن مستقل فلا يصل إلى الأصل. أما القاموس فهو نفسه، فتغيّر لون الأصل.", [0]),
            step("deep p2", "النسخة العميقة أُخذت قبل التعديل ولها قاموسها الخاص.", [1]),
            step("p3", "اختبار الهوية يؤكد: المشترك هو السطحي فقط.", [2]),
        ],
        trap="السؤال ليس «هل نُسخ الكائن؟» بل «هل نُسخ ما بداخله؟».",
    ),
    dict(
        id="l4-out-03", title="سجل وعملاؤه", level=2, topics=["registry", "copying"], prelude="prototype",
        code='''\
cache = ShapeCache()
cache.load()
star = Shape("Star", 5, {"fill": "black"})
cache.register("star", star)  #@reg

one = cache.get("star")  #@one
star.style["fill"] = "white"  #@late
star = Shape("Star", 50)  #@rebind
two = cache.get("star")  #@two
one.style["fill"] = "gold"  #@gold

print(one.describe())  #@p1
print(two.describe())  #@p2
print(cache.get("star").style == two.style, len(cache.names))  #@p3
''',
        steps=[
            step("one gold p1", "النسخة الأولى أُخذت قبل تعديل النموذج، ثم لُوّنت بالذهبي وحدها.", [0]),
            step("reg late rebind two p2", "السجل يحمل مرجعاً إلى الكائن الأول، فوصل إليه التعديل `white`. أما السطر التالي فنقل الاسم `star` إلى كائن آخر، والسجل لا يعرف بذلك.", [1]),
            step("p3", "نسختان متتاليتان من النموذج نفسه متساويتان. وعدد الأسماء 3 من `load` وواحد مسجل.", [2]),
        ],
        trap="تعديل الكائن المسجل يصل إلى السجل، وإعادة إسناد الاسم لا تصل. الفرق بين `x.a = ...` و `x = ...`.",
    ),
    dict(
        id="l4-out-04", title="خطأ برسالة محسّنة", level=2, topics=["registry"], prelude="prototype",
        code='''\
cache = ShapeCache()
cache.load()

for name in ("square", "Square", "<<bad>>"):
    try:
        print(cache.get(name).size)  #@ok
    except KeyError as error:
        print(error, "|", error.args[0])  #@err

try:
    cache.get("x")
except LookupError as error:  #@look
    print(type(error).__name__, type(error.__cause__).__name__, error.__cause__)  #@p2
''',
        variants=[dict(bad="star"), dict(bad="hexagon")],
        steps=[
            step("ok", "المربع مسجل بالحجم 8.", [0]),
            step("err", "المفاتيح حساسة لحالة الأحرف. وطباعة `KeyError` تعرض رسالته بين علامتي تنصيص، بينما `args[0]` هي النص نفسه.", [1]),
            step("err", "اسم غير مسجل أصلاً، والسلوك نفسه.", [2]),
            step("look p2", "`KeyError` ابن `LookupError` فيُلتقط. السبب الأصلي `KeyError` من القاموس، ورسالته اسم المفتاح بين علامتي تنصيص.", [3]),
        ],
        trap="`str(KeyError(\"x\"))` هي `'x'` مع العلامتين. هذا خاص بـ `KeyError`، ولا يحدث مع `ValueError`.",
    ),
    dict(
        id="l4-out-05", title="replace لا تكفي", level=2, topics=["copying"], prelude="prototype",
        code='''\
from dataclasses import replace

base = Shape("Box", 4, {"fill": "blue"})
big = replace(base, size=<<n>>)  #@big
safe = replace(base, style={**base.style, "line": "thin"})  #@safe

big.style["fill"] = "pink"  #@pink
safe.style["line"] = "thick"  #@gray
print(base.describe())  #@p1
print(big.describe())  #@p2
print(safe.describe())  #@p3
print(base == big, base.style == big.style)  #@p4
''',
        variants=[dict(n=8), dict(n=12)],
        steps=[
            step("big pink p1", "`replace` تنشئ كائناً جديداً وتمرر الحقول الباقية كما هي، فالقاموس مشترك بين `base` و `big`. تعديل `big` ظهر في الأصل.", [0]),
            step("big p2", "الحجم الجديد خاص بالنسخة.", [1]),
            step("safe gray p3", "هنا بنينا قاموساً جديداً من القديم قبل تعديل `pink`، فبقي اللون `blue`. وتعديل الخط خاص به.", [2]),
            step("p4", "المقارنة في `dataclass` تفحص كل الحقول، والحجم مختلف. أما القاموسان فهما الكائن نفسه.", [3]),
        ],
        trap="«أنشأ كائناً جديداً» لا تعني «نسخ محتواه». `replace` و `copy.copy` كلاهما سطحي.",
    ),
    dict(
        id="l4-out-06", title="هل يعمل المُنشئ عند النسخ؟", level=2, topics=["copying"],
        code='''\
import copy

class Report:
    built = 0

    def __init__(self, title):
        Report.built += 1  #@cnt
        self.title = title
        self.pages = ["cover"]

    def clone(self):
        print("clone", self.title)  #@msg
        return copy.deepcopy(self)  #@deep

first = Report("A")  #@first
second = first.clone()  #@second
second.title = "B"
third = second.clone()  #@third
third.pages.append("end")
print(Report.built, first.pages, third.pages)  #@p1
print(type(third) is Report, first.title, third.title)  #@p2
''',
        steps=[
            step("first cnt second msg", "الإنشاء العادي يرفع العداد. ثم النسخ يطبع رسالة `clone` بعنوان الأصل.", [0]),
            step("third msg", "نسخنا النسخة بعد أن صار عنوانها B.", [1]),
            step("deep p1", "`deepcopy` تصنع الكائن دون استدعاء `__init__`، فالعداد 1. هذا هو توفير Prototype: لا يُعاد الإعداد المكلف. والقوائم مستقلة.", [2]),
            step("p2", "النوع محفوظ، والعنوان انتقل من `second` إلى نسختها فقط.", [3]),
        ],
        trap="إذا كان المُنشئ يسجل الكائن في مكان ما أو يفتح مورداً، فالنسخة لن تفعل ذلك.",
    ),
    dict(
        id="l4-out-07", title="مرجعان داخل النسخة", level=3, topics=["copying"],
        code='''\
import copy

row = [0, 0]
grid = [row, row, [0, 0]]  #@grid
deep = copy.deepcopy(grid)  #@deep
flat = copy.copy(grid)  #@flat

deep[0][0] = <<x>>  #@d0
flat[2][1] = <<y>>  #@f2
flat.append("new")  #@app
print(deep)  #@p1
print(grid)  #@p2
print(deep[0] is deep[1], flat[0] is grid[0], len(grid))  #@p3
''',
        variants=[dict(x=5, y=7), dict(x=1, y=2)],
        steps=[
            step("grid deep d0 p1", "`deepcopy` تتذكر ما نسخته: العنصران الأولان كانا قائمة واحدة فبقيا قائمة واحدة جديدة. تعديل الأول يظهر في الثاني.", [0]),
            step("flat f2 p2", "السطحي نسخ القائمة الخارجية فقط، فالقائمة الثالثة مشتركة وتعديلها يظهر في الأصل.", [1]),
            step("app p3", "`append` عمل على القائمة الخارجية للنسخة، والأصل ما زال بثلاثة عناصر.", [2]),
        ],
        trap="النسخ العميق يحافظ على **شكل** المراجع الداخلية. ما كان مشتركاً داخل الأصل يبقى مشتركاً داخل النسخة.",
    ),
    dict(
        id="l4-out-08", title="ما لا تراه deepcopy", level=3, topics=["copying", "registry"],
        code='''\
import copy

class Stamp:
    colors = ["red"]  #@cls

    def __init__(self, name):
        self.name = name
        self.marks = []

proto = Stamp("base")
a = copy.deepcopy(proto)  #@a
b = copy.deepcopy(proto)  #@b

a.colors.append("blue")  #@app
a.marks.append(1)  #@marks
b.colors = ["green"]  #@set
print(proto.colors, b.colors)  #@p1
print(proto.marks, Stamp.colors is a.colors)  #@p2
print("colors" in vars(a), "colors" in vars(b))  #@p3
''',
        steps=[
            step("cls a app p1", "`colors` على الصنف وليست في الكائن، فلا يصل إليها النسخ العميق. الإضافة عبر `a` غيّرت القائمة الوحيدة، ويراها `proto`. أما `b` فحصل على حقل خاص بالإسناد.", [0]),
            step("marks p2", "`marks` حقل كائن فنُسخ، وبقي الأصل فارغاً. و `a.colors` هي قائمة الصنف نفسها.", [1]),
            step("set p3", "الإسناد أنشأ `colors` داخل `b` فقط. `append` لا تنشئ حقلاً.", [2]),
        ],
        trap="`deepcopy` تنسخ ما في `vars(obj)` فقط. الحقول المعرّفة على مستوى الصنف خارج النسخة.",
    ),
    dict(
        id="l4-out-09", title="عائلتان وقرار واحد", level=2, topics=["producer", "abstract-factory"],
        code='''\
class Light:
    def button(self): return "white button"
    def box(self): return "white box"

class Dark(Light):
    def button(self): return "black button"  #@db

class Producer:
    calls = 0
    themes = {"light": Light, "dark": Dark}

    @classmethod
    def get(cls, name):
        cls.calls += 1  #@calls
        return cls.themes.get(name, Light)()  #@pick

def form(theme):
    return f"{theme.button()} + {theme.box()}"  #@form

for name in ("dark", "light", "Dark"):
    print(form(Producer.get(name)))  #@loop
print(Producer.calls, Producer.get("dark") is Producer.get("dark"), Producer.calls)  #@p
''',
        steps=[
            step("db form loop", "`Dark` أعاد تعريف الزر ونسي الصندوق، فورث الصندوق الأبيض. عائلة مخلوطة دون أي خطأ.", [0]),
            step("loop", "العائلة الفاتحة كاملة.", [1]),
            step("pick loop", "المفتاح `Dark` بحرف كبير ليس في القاموس، فعادت القيمة البديلة `Light` دون أي تنبيه.", [2]),
            step("calls p", "معاملات `print` تُحسب من اليسار: 3، ثم نداءان ينشئان كائنين مختلفين، ثم تُقرأ القيمة 5.", [3]),
        ],
        trap="الوراثة من عائلة أخرى تخفي النقص. لو ورث `Dark` من صنف مجرد لرفضت Python إنشاءه.",
    ),
    dict(
        id="l4-out-10", title="قفل داخل النموذج", level=3, topics=["resources", "copying"],
        code='''\
import copy

class Lock:
    def __deepcopy__(self, memo):
        raise TypeError("cannot copy a lock")

class Job:
    def __init__(self, name):
        self.name = name
        self.tags = [name]
        self.lock = Lock()

    def clone(self):
        other = copy.copy(self)  #@flat
        other.tags = copy.deepcopy(self.tags)  #@tags
        <<action>>  #@act
        return other

job = Job("A")
try:
    copy.deepcopy(job)  #@deep
except TypeError as error:
    print(error)  #@p1
twin = job.clone()
twin.tags.append("B")
twin.name = "T"
print(job.tags, job.name, twin.lock is job.lock)  #@p2
''',
        variants=[dict(action="other.lock = Lock()"), dict(action="other.name = self.name")],
        derive=lambda v: dict(lock="السطر الأخير في `clone` أعطى النسخة قفلاً جديداً." if "Lock" in v["action"] else "لم يغيّر أحد القفل، فالنسخة السطحية تشير إلى قفل الأصل."),
        steps=[
            step("deep p1", "`deepcopy` وصلت إلى القفل فرفض النسخ، وفشلت العملية كلها.", [0]),
            step("flat tags act p2", "`clone` تنسخ السطح ثم تعالج كل حقل بما يناسبه: القائمة نُسخت بعمق فبقي الأصل سليماً. <<lock>>", [1]),
        ],
        trap="مشاركة القفل بين نسختين قد تكون خطأً أو قراراً مقصوداً. المهم أن تكتب القرار في `clone` ولا تتركه للصدفة.",
    ),
    dict(
        id="l4-out-11", title="منتج ناقص في العائلة", level=1, topics=["producer", "abstract-factory"], prelude="families",
        code='''\
class WiderFactory(AbstractFactory):
    @abstractmethod
    def create_triangle(self): ...

class OldFactory(ShapeFactory, WiderFactory):
    pass

class NewFactory(OldFactory):
    def create_triangle(self):
        return Square()  #@tri

for factory_class in (ShapeFactory, OldFactory, NewFactory):
    try:
        factory = factory_class()  #@make
        print(factory_class.__name__, len(render_shapes(factory)))  #@ok
    except TypeError:
        print(factory_class.__name__, "is abstract")  #@err

print(NewFactory().create_triangle().draw())  #@p
''',
        steps=[
            step("make ok", "المصنع الأصلي لا يعرف شيئاً عن المثلث، ويعمل كما كان.", [0]),
            step("make err", "`OldFactory` ورث دالة مجردة جديدة ولم ينفذها. الإنشاء نفسه يفشل قبل أي رسم.", [1]),
            step("make ok", "`NewFactory` نفّذ المطلوب، والعميل يطلب منتجين فقط.", [2]),
            step("tri p", "العقد يقول إن الدالة موجودة، ولا يفحص ماذا تعيد. فرُسم مربع باسم مثلث.", [3]),
        ],
        trap="إضافة دالة مجردة إلى عقد قائم تكسر كل من يرثه. هذا هو ثمن إضافة منتج.",
    ),
]
