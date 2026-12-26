"""تصحيح الأخطاء — المحاضرة 4."""

from ..helpers import t

BUGS = [
    dict(
        id="l4-bug-01", title="قوس لم يُغلق", category="أخطاء الصياغة", level=1, topics=["registry"], prelude="prototype",
        goal="يُحمَّل الملف، ويعيد `make_cache()` سجلاً فيه نموذجان.",
        code='''\
def make_cache() -> ShapeCache:
    cache = ShapeCache()
    cache.register("star", Shape("Star", 5, {"fill": "black"})  #!
    cache.register("dot", Shape("Dot", 1))
    return cache
''',
        fix=[('{"fill": "black"})\n', '{"fill": "black"}))\n')],
        demo="print(make_cache().names)", shows="SyntaxError",
        explain=["في السطر ثلاثة أقواس مفتوحة: `register(` و `Shape(` و `{`. أُغلق اثنان فقط.", "Python يكمل القراءة إلى السطر التالي باحثاً عن القوس، لذلك قد تشير الرسالة إلى سطر سليم. ابدأ العد من السطر المذكور صعوداً."],
        rubric=["تحديد السطر الصحيح", "إضافة القوس في مكانه"],
        tests=[t("السجل يعمل", 'c = make_cache()\nequal(c.names, ["dot", "star"], "names")\nequal((c.get("star").size, c.get("star").style), (5, {"fill": "black"}), "star")')],
    ),
    dict(
        id="l4-bug-02", title="لون ينتقل بالعدوى", category="المراجع والنسخ", level=1, topics=["copying"], prelude="",
        goal="كل نسخة مستقلة تماماً عن النموذج وعن بقية النسخ.",
        code='''\
import copy


class Badge:
    def __init__(self, text: str, style: dict) -> None:
        self.text = text
        self.style = style

    def clone(self) -> "Badge":
        return copy.copy(self)  #!
''',
        fix=[("copy.copy(self)", "copy.deepcopy(self)")],
        alternatives=['''\
class Badge:
    def __init__(self, text, style):
        self.text = text
        self.style = style

    def clone(self):
        return Badge(self.text, dict(self.style))
'''],
        demo='base = Badge("A", {"fill": "red"})\ntwin = base.clone()\ntwin.style["fill"] = "gold"\nprint(base.style["fill"])', shows="gold",
        explain=["`copy.copy` أنشأت `Badge` جديداً يحمل **المرجع نفسه** إلى القاموس. هذه «نقطة تحقق 2» في المحاضرة.", "تعديل `text` لن يكشف الخطأ لأنه إسناد. اختبر دائماً حقلاً متداخلاً."],
        rubric=["تسمية المشكلة: نسخ سطحي", "النسخ العميق", "اختبار يعدّل القاموس"],
        tests=[t("استقلال القاموس", 'a = Badge("A", {"fill": "red"}); b = a.clone(); b.style["fill"] = "gold"; b.text = "B"\nequal((a.text, a.style), ("A", {"fill": "red"}), "الأصل")'), t("النسخة مطابقة", 'a = Badge("A", {"fill": "red"}); b = a.clone()\nequal((b.text, b.style), ("A", {"fill": "red"}), "النسخة")\nassert a is not b')],
    ),
    dict(
        id="l4-bug-03", title="واجهة مخلوطة", category="تطبيق نمط", level=2, topics=["abstract-factory"], prelude="families",
        goal="`render_page` ترسم كل شيء من العائلة الممررة.",
        code='''\
def render_page(factory: AbstractFactory) -> list[str]:
    header = Rectangle()  #!
    icon = factory.create_square()
    return [header.draw(), icon.draw()]
''',
        fix=[("header = Rectangle()", "header = factory.create_rectangle()")],
        demo="for line in render_page(RoundedShapeFactory()):\n    print(line)", shows="draw rectangle",
        explain=["لا يوجد استثناء، والمنتجان يلتزمان بعقد `Shape`. الخلل أن العميل عرف صنفاً ملموساً فخلط عائلتين.", "مع `ShapeFactory` يبدو كل شيء سليماً، فاختبر دائماً بعائلة غير الافتراضية."],
        rubric=["تحديد الإنشاء المباشر", "الطلب من المصنع", "ذكر التوافق"],
        tests=[t("العائلة المستديرة", 'equal(render_page(RoundedShapeFactory()), ["draw rounded rectangle", "draw rounded square"], "rounded")'), t("العائلة الحادة", 'equal(render_page(ShapeFactory()), ["draw rectangle", "draw square"], "sharp")')],
    ),
    dict(
        id="l4-bug-04", title="السجل يوزع الأصل", category="المراجع والنسخ", level=2, topics=["registry"], prelude="prototype",
        goal="كل طلب يعطي نسخة مستقلة، حتى مع القيمة الافتراضية.",
        code='''\
class FriendlyCache(ShapeCache):
    def get_or(self, name: str, default: str) -> Shape:
        if name in self.names:
            return self.get(name)
        return self._prototypes[default]  #!
''',
        fix=[("return self._prototypes[default]", "return self.get(default)")],
        demo='''\
cache = FriendlyCache()
cache.load()
cache.get_or("hexagon", "circle").style["fill"] = "gold"
print(cache.get("circle").style["fill"])''', shows="gold",
        explain=["المسار العادي سليم، والمسار البديل يصل إلى القاموس الداخلي مباشرة ويسلّم النموذج نفسه.", "الأخطاء تختبئ في المسارات النادرة. اختبر الفرعين كليهما بالطريقة نفسها."],
        rubric=["ملاحظة اختلاف الفرعين", "استخدام `get`", "اختبار الفرع البديل"],
        tests=[t("الفرع البديل", 'c = FriendlyCache(); c.load(); c.get_or("x", "circle").style["fill"] = "gold"\nequal(c.get("circle").style["fill"], "red", "النموذج")'), t("الفرع العادي", 'c = FriendlyCache(); c.load()\nequal(c.get_or("square", "circle").name, "Square", "الاسم")\nraises(KeyError, c.get_or, "x", "y")')],
    ),
    dict(
        id="l4-bug-05", title="مصنع يرفض أن يُنشأ", category="الوراثة والتجريد", level=1, topics=["abstract-factory"], prelude="families",
        goal="`ThinFactory()` تعمل وتنتج مستطيلاً ومربعاً.",
        code='''\
class ThinFactory(AbstractFactory):
    def create_rectangle(self) -> Shape:
        return Rectangle()

    def make_square(self) -> Shape:  #!
        return Square()
''',
        fix=[("def make_square", "def create_square")],
        demo="print(render_shapes(ThinFactory()))", shows="Can't instantiate abstract class ThinFactory",
        explain=["الاسم مختلف، فالدالة المجردة `create_square` بقيت دون تنفيذ. `ABC` ترفض الإنشاء وتذكر اسم الدالة الناقصة في الرسالة.", "هذا فائدة الوراثة من المجرد: الخطأ يظهر عند الإنشاء، لا عند أول مربع يُطلب بعد ساعة."],
        rubric=["قراءة اسم الدالة من الرسالة", "تصحيح الاسم", "شرح متى يظهر الخطأ"],
        tests=[t("المصنع يعمل", 'equal(render_shapes(ThinFactory()), ["draw rectangle", "draw square"], "render_shapes")')],
    ),
    dict(
        id="l4-bug-06", title="قاموس افتراضي واحد", category="المراجع والنسخ", level=2, topics=["copying"], prelude="",
        goal="كل لوحة تبدأ بأسلوب فارغ خاص بها.",
        code='''\
class Panel:
    def __init__(self, name: str, style: dict = {}) -> None:  #!
        self.name = name
        self.style = style  #~

    def paint(self, color: str) -> "Panel":
        self.style["fill"] = color
        return self
''',
        fix=[("style: dict = {})", "style: dict | None = None)"), ("        self.style = style\n", "        self.style = dict(style or {})\n")],
        demo='Panel("A").paint("red")\nprint(Panel("B").style)', shows="{'fill': 'red'}",
        explain=["القيمة الافتراضية تُنشأ مرة واحدة عند تعريف الدالة، فيتشاركها كل كائن لم يمرر قاموساً.", "كود المحاضرة يتجنب ذلك بـ `field(default_factory=dict)`، التي تستدعي `dict()` لكل كائن."],
        rubric=["شرح وقت إنشاء القيمة الافتراضية", "استخدام `None`", "إنشاء قاموس جديد"],
        tests=[t("استقلال الافتراضي", 'Panel("A").paint("red")\nequal(Panel("B").style, {}, "لوحة جديدة")'), t("القاموس الممرر", 'equal(Panel("C", {"line": "thin"}).paint("blue").style, {"line": "thin", "fill": "blue"}, "style")')],
    ),
    dict(
        id="l4-bug-07", title="صنف بدل كائن", category="أخطاء وقت التنفيذ", level=2, topics=["producer"], prelude="families",
        goal="`pick(True)` و `pick(False)` تعيدان مصنعاً جاهزاً للاستخدام.",
        code='''\
def pick(rounded: bool) -> AbstractFactory:
    return RoundedShapeFactory if rounded else ShapeFactory()  #!
''',
        fix=[("return RoundedShapeFactory if", "return RoundedShapeFactory() if")],
        demo="print(render_shapes(pick(False))[0])\nprint(render_shapes(pick(True))[0])", shows="missing 1 required positional argument: 'self'",
        explain=["القوسان في آخر السطر يخصان `ShapeFactory` وحدها. الفرع الآخر أعاد الصنف.", "استدعاء دالة على الصنف يحتاج تمرير `self` يدوياً، ولهذا تتحدث الرسالة عن `self` الناقص. إذا رأيتها فابحث عن أقواس منسية عند الإنشاء."],
        rubric=["ربط الرسالة بالسبب", "إضافة القوسين", "اختبار الفرعين"],
        tests=[t("الفرعان", 'equal(render_shapes(pick(True)), ["draw rounded rectangle", "draw rounded square"], "True")\nequal(render_shapes(pick(False)), ["draw rectangle", "draw square"], "False")')],
    ),
    dict(
        id="l4-bug-08", title="خمس نسخ متشابهة", category="ترتيب التعليمات", level=3, topics=["copying"], prelude="prototype",
        goal="تعيد `series` أشكالاً مستقلة بأحجام متزايدة تبدأ من حجم الأصل.",
        code='''\
def series(base: Shape, count: int) -> list[Shape]:
    result = []
    item = base.clone()  #!
    for number in range(count):
        item.size = base.size + number  #~
        result.append(item)  #~
    return result
''',
        fix=[('''\
    item = base.clone()
    for number in range(count):
        item.size''', '''\
    for number in range(count):
        item = base.clone()
        item.size''')],
        alternatives=['''\
def series(base, count):
    result = []
    for number in range(count):
        copy_ = base.clone()
        copy_.size += number
        result.append(copy_)
    return result
'''],
        demo='print([shape.size for shape in series(Shape("Dot", 1), 3)])', shows="[3, 3, 3]",
        explain=["النسخ حدث مرة واحدة قبل الحلقة، فالقائمة تحمل ثلاثة مراجع إلى كائن واحد. آخر قيمة تظهر في كل مكان.", "نقل السطر إلى داخل الحلقة يصحح كل شيء. الترتيب هنا يغيّر عدد الكائنات لا قيمها فقط."],
        rubric=["ملاحظة عدد مرات النسخ", "نقل السطر", "اختبار الاستقلال"],
        tests=[t("الأحجام والاستقلال", 'base = Shape("Dot", 1, {"fill": "red"}); s = series(base, 3)\nequal([x.size for x in s], [1, 2, 3], "الأحجام")\ns[0].style["fill"] = "gold"\nequal((s[1].style["fill"], base.style["fill"], base.size), ("red", "red", 1), "الاستقلال")'), t("عدد صفر", 'equal(series(Shape("D", 1), 0), [], "صفر")')],
    ),
    dict(
        id="l4-bug-09", title="التقاط النوع الخطأ", category="الاستثناءات", level=2, topics=["registry"], prelude="prototype",
        goal="الاسم المجهول يعطي شكلاً بديلاً، وبقية الأخطاء تصل كما هي.",
        code='''\
def safe_get(cache: ShapeCache, name: str) -> Shape:
    try:
        return cache.get(name)
    except ValueError:  #!
        return Shape("Unknown", 0)
''',
        fix=[("except ValueError:", "except KeyError:")],
        demo='cache = ShapeCache()\ncache.load()\nprint(safe_get(cache, "square").name)\nprint(safe_get(cache, "hexagon").name)', shows="KeyError",
        explain=["`ShapeCache.get` ترفع `KeyError`. مصنع الأشكال في المحاضرة 3 يرفع `ValueError`، ومن هنا يأتي الخلط.", "الحل ليس `except Exception`، فهي ستخفي أخطاء لا علاقة لها بالاسم. التقط النوع الذي توثقه الدالة."],
        rubric=["معرفة نوع الاستثناء الفعلي", "التقاط ضيق", "رفض `except Exception`"],
        tests=[t("المجهول والمعروف", 'c = ShapeCache(); c.load()\nequal((safe_get(c, "hexagon").name, safe_get(c, "square").size), ("Unknown", 8), "النتيجة")'), t("الأخطاء الأخرى تصل", 'class Broken(ShapeCache):\n    def get(self, name): raise TypeError("bug")\nraises(TypeError, safe_get, Broken(), "x")')],
    ),
    dict(
        id="l4-bug-10", title="النجمة صارت شكلاً", category="الوراثة والتجريد", level=3, topics=["copying"], prelude="",
        goal="نسخة أي ابن تحافظ على نوعه وحقوله.",
        code='''\
class Shape:
    def __init__(self, name: str, style: dict) -> None:
        self.name = name
        self.style = style

    def clone(self) -> "Shape":
        return Shape(self.name, dict(self.style))  #!


class Star(Shape):
    def __init__(self, points: int) -> None:
        super().__init__("Star", {"fill": "gold"})
        self.points = points
''',
        fix=[('''\
class Shape:
''', '''\
import copy


class Shape:
'''), ("return Shape(self.name, dict(self.style))", "return copy.deepcopy(self)")],
        alternatives=['''\
class Shape:
    def __init__(self, name, style):
        self.name = name
        self.style = style

    def clone(self):
        other = object.__new__(type(self))
        other.__dict__.update(self.__dict__)
        other.style = dict(self.style)
        return other


class Star(Shape):
    def __init__(self, points):
        super().__init__("Star", {"fill": "gold"})
        self.points = points
'''],
        demo='star = Star(5).clone()\nprint(type(star).__name__, hasattr(star, "points"))', shows="Shape False",
        explain=["اسم الصنف مكتوب داخل الأب، فكل ابن يفقد نوعه عند النسخ. القاموس منسوخ بشكل صحيح، وهذا يخدع من يفحص الاستقلال فقط.", "و `type(self)(self.name, ...)` لا تكفي هنا لأن مُنشئ `Star` له توقيع مختلف. `deepcopy` لا تستدعي المُنشئ أصلاً، فتتجاوز المشكلة."],
        rubric=["ملاحظة اسم الصنف الثابت", "حل يحفظ النوع والحقول", "تفسير فشل `type(self)(...)`"],
        tests=[t("الابن محفوظ", 's = Star(5); c = s.clone()\nequal((type(c).__name__, c.points, c.name), ("Star", 5, "Star"), "النسخة")\nc.style["fill"] = "red"\nequal(s.style["fill"], "gold", "الأصل")'), t("الأب ما زال يعمل", 's = Shape("A", {"x": 1}); c = s.clone(); c.style["x"] = 2\nequal((type(c).__name__, s.style), ("Shape", {"x": 1}), "الأب")')],
    ),
]
