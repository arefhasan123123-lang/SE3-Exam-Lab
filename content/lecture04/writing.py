"""كتابة وتعديل الأكواد — المحاضرة 4."""

from ..helpers import t

WRITING = [
    dict(
        id="l4-wr-01", title="عائلة منقّطة", kind="تطبيق نمط", level=1, topics=["abstract-factory"], prelude="families",
        prompt=["من «مهمة 1» في المحاضرة: أضف عائلة ثالثة دون تعديل أي سطر موجود."],
        requirements=["`DottedRectangle.draw()` تعيد `draw dotted rectangle`، و `DottedSquare.draw()` تعيد `draw dotted square`.", "`DottedFactory` مصنع كامل يعمل مع `render_shapes`."],
        hints=["ثلاثة أصناف: منتجان ومصنع. ما الصنف الأب لكل منها؟", "المنتجان يرثان `Shape`، والمصنع يرث `AbstractFactory` وينفّذ دالتيها معاً."],
        starter='''\
class DottedRectangle(Shape):
    # أكمل المنتج الأول
    pass


# أضف المنتج الثاني ثم المصنع
''',
        solution='''\
class DottedRectangle(Shape):
    def draw(self) -> str:
        return "draw dotted rectangle"


class DottedSquare(Shape):
    def draw(self) -> str:
        return "draw dotted square"


class DottedFactory(AbstractFactory):
    def create_rectangle(self) -> Shape:
        return DottedRectangle()

    def create_square(self) -> Shape:
        return DottedSquare()
''',
        explain=["عدد الملفات المعدَّلة صفر. هذا جواب «نقطة تحقق 1»: `render_shapes` لا تتغير، وهو مبدأ الفتح/الإغلاق عند إضافة **عائلة**.", "لو ورثت المصنع من `ShapeFactory` ونسيت دالة، لحصلت على مربع حاد دون أي خطأ. الوراثة من المجرد تكشف النقص فوراً."],
        rubric=["منتجان يرثان `Shape`", "مصنع يرث `AbstractFactory`", "تنفيذ الدالتين مع `return`", "عدم تعديل الموجود"],
        tests=[
            t("العائلة كاملة ومتوافقة", 'equal(render_shapes(DottedFactory()), ["draw dotted rectangle", "draw dotted square"], "render_shapes")'),
            t("العقود محترمة", 'f = DottedFactory()\nassert isinstance(f, AbstractFactory), "المصنع يجب أن يرث AbstractFactory"\nassert isinstance(f.create_rectangle(), DottedRectangle) and isinstance(f.create_square(), DottedSquare)\nassert isinstance(f.create_square(), Shape), "المنتج يجب أن يرث Shape"'),
        ],
    ),
    dict(
        id="l4-wr-02", title="منتج جديد في كل العائلات", kind="تطبيق عقد", level=2, topics=["producer"], prelude="families",
        prompt=["من «مهمة 2»: أضف المثلث إلى العقد وإلى العائلتين. لا يمكنك تعديل الأصناف القديمة هنا، فابنِ فوقها."],
        requirements=["`TriangleFactory(AbstractFactory)` يضيف الدالة المجردة `create_triangle`.", "`SharpTriangleFactory` و `RoundedTriangleFactory` تنتجان العائلة كاملة: مستطيل ومربع ومثلث.", "رسم المثلث: `draw triangle` و `draw rounded triangle`.", "لا يمكن إنشاء `TriangleFactory` نفسه."],
        hints=["كم صنفاً ستكتب؟ منتجان، وعقد، ومصنعان.", "يمكن للمصنع أن يرث من صنفين: `class SharpTriangleFactory(ShapeFactory, TriangleFactory)`."],
        starter='''\
class Triangle(Shape):
    def draw(self) -> str:
        return "draw triangle"


# أكمل المنتج الثاني والعقد والمصنعين
''',
        solution='''\
class Triangle(Shape):
    def draw(self) -> str:
        return "draw triangle"


class RoundedTriangle(Shape):
    def draw(self) -> str:
        return "draw rounded triangle"


class TriangleFactory(AbstractFactory):
    @abstractmethod
    def create_triangle(self) -> Shape: ...


class SharpTriangleFactory(ShapeFactory, TriangleFactory):
    def create_triangle(self) -> Shape:
        return Triangle()


class RoundedTriangleFactory(RoundedShapeFactory, TriangleFactory):
    def create_triangle(self) -> Shape:
        return RoundedTriangle()
''',
        alternatives=['''\
class Triangle(Shape):
    def draw(self): return "draw triangle"

class RoundedTriangle(Shape):
    def draw(self): return "draw rounded triangle"

class TriangleFactory(AbstractFactory):
    @abstractmethod
    def create_triangle(self): pass

class SharpTriangleFactory(TriangleFactory):
    def create_rectangle(self): return Rectangle()
    def create_square(self): return Square()
    def create_triangle(self): return Triangle()

class RoundedTriangleFactory(TriangleFactory):
    def create_rectangle(self): return RoundedRectangle()
    def create_square(self): return RoundedSquare()
    def create_triangle(self): return RoundedTriangle()
'''],
        explain=["قارن مع التمرين السابق: إضافة عائلة احتاجت مصنعاً واحداً، وإضافة منتج لمست كل العائلات.", "لو كان الكود لك لعدّلت `AbstractFactory` والمصنعين مباشرة: ثلاثة أصناف معدَّلة وصنفا منتج جديدان.", "القاعدة: إذا كان الاتجاه الغالب إضافة منتجات، فهذا النمط سيتعبك."],
        rubric=["الدالة مجردة في العقد", "العائلتان كاملتان", "كل مثلث من عائلته", "بقاء المستطيل والمربع"],
        tests=[
            t("العائلتان", 'for factory, word in ((SharpTriangleFactory(), ""), (RoundedTriangleFactory(), "rounded ")):\n    equal(render_shapes(factory) + [factory.create_triangle().draw()], [f"draw {word}rectangle", f"draw {word}square", f"draw {word}triangle"], type(factory).__name__)'),
            t("العقد مجرد", 'raises(TypeError, TriangleFactory)\nclass Partial(ShapeFactory, TriangleFactory): pass\nraises(TypeError, Partial)'),
        ],
    ),
    dict(
        id="l4-wr-03", title="نسخ يدوي دون deepcopy", kind="إكمال دالة", level=2, topics=["copying"], prelude="",
        prompt=["من «مهمة 3»: نفّذ `clone` بنفسك. الحقل `layers` قائمة قواميس، فالتداخل من مستويين."],
        requirements=["لا تستخدم `copy.deepcopy`.", "تعديل أي شيء في النسخة لا يصل إلى الأصل، والعكس.", "نوع النسخة هو نوع الكائن الأصلي حتى لو كان ابناً لـ `Drawing`."],
        hints=["`dict(d)` تنسخ قاموساً مستواه واحد، و `list(x)` تنسخ القائمة لا عناصرها.", "القائمة تحتاج قائمة جديدة **و** قاموساً جديداً لكل عنصر: `[dict(layer) for layer in self.layers]`.", "`type(self)(...)` تنشئ كائناً من نوع الكائن الحالي."],
        starter='''\
class Drawing:
    def __init__(self, title: str, style: dict, layers: list[dict]) -> None:
        self.title = title
        self.style = style
        self.layers = layers

    def clone(self) -> "Drawing":
        return Drawing(self.title, self.style, self.layers)
''',
        solution='''\
class Drawing:
    def __init__(self, title: str, style: dict, layers: list[dict]) -> None:
        self.title = title
        self.style = style
        self.layers = layers

    def clone(self) -> "Drawing":
        return type(self)(self.title, dict(self.style), [dict(layer) for layer in self.layers])
''',
        explain=["كل مستوى متداخل يحتاج نسخة خاصة به. `list(self.layers)` وحدها تترك القواميس مشتركة، وهو أشهر خطأ في هذا التمرين.", "الثمن: كل حقل جديد يجب تذكّره هنا. لذلك اختارت المحاضرة `deepcopy`.", "النصوص والأعداد لا تحتاج نسخاً لأنها غير قابلة للتعديل."],
        rubric=["نسخ القاموس", "نسخ القائمة وعناصرها", "الحفاظ على النوع", "اختبار التعديل في الاتجاهين"],
        tests=[
            t("استقلال كل المستويات", 'a = Drawing("A", {"fill": "red"}, [{"z": 1}]); b = a.clone()\nb.title = "B"; b.style["fill"] = "gold"; b.layers[0]["z"] = 9; b.layers.append({"z": 2})\nequal((a.title, a.style, a.layers), ("A", {"fill": "red"}, [{"z": 1}]), "الأصل بعد تعديل النسخة")'),
            t("النسخة مطابقة", 'a = Drawing("A", {"fill": "red"}, [{"z": 1}, {}]); b = a.clone()\nequal((b.title, b.style, b.layers), (a.title, a.style, a.layers), "النسخة")\nassert b is not a, "clone أعادت الكائن نفسه"'),
            t("نوع الابن محفوظ", 'class Poster(Drawing): pass\nassert type(Poster("P", {}, []).clone()) is Poster, "النسخة فقدت نوعها"'),
        ],
    ),
    dict(
        id="l4-wr-04", title="سجل عائلات بدل الشرط", kind="تحسين تصميم", level=2, topics=["producer"], prelude="families",
        prompt=["`get_factory(rounded: bool)` لا تتسع لعائلة ثالثة. اكتب `FamilyRegistry` تختار العائلة باسمها."],
        requirements=["`register(name, factory_class)` تضيف عائلة.", "`get(name)` تعيد **كائناً** من المصنع، وتتجاهل حالة الأحرف.", "الاسم المجهول يرفع `ValueError`.", "كل كائن `FamilyRegistry` له جدوله الخاص."],
        hints=["الجدول قاموس يُنشأ داخل `__init__`.", "خزّن الصنف، واستدعه في `get`.", "وحّد حالة الأحرف في الدالتين معاً."],
        starter='''\
class FamilyRegistry:
    def register(self, name: str, factory_class: type[AbstractFactory]) -> None:
        # أكمل
        pass

    def get(self, name: str) -> AbstractFactory:
        return RoundedShapeFactory() if name == "rounded" else ShapeFactory()
''',
        solution='''\
class FamilyRegistry:
    def __init__(self) -> None:
        self._families: dict[str, type[AbstractFactory]] = {}

    def register(self, name: str, factory_class: type[AbstractFactory]) -> None:
        self._families[name.lower()] = factory_class

    def get(self, name: str) -> AbstractFactory:
        try:
            factory_class = self._families[name.lower()]
        except KeyError as exc:
            raise ValueError(f"unknown family: {name}") from exc
        return factory_class()
''',
        explain=["الفرع `else` في الكود الأولي يعيد العائلة الحادة لأي اسم خاطئ، حتى `\"Rounded\"`. الرفض الصريح أفضل من التخمين.", "الجدول داخل `__init__` يمنع تلوث سجل بآخر.", "إضافة عائلة صارت سطر `register` عند تشغيل البرنامج، دون تعديل `FamilyRegistry`."],
        rubric=["جدول لكل كائن", "إعادة كائن لا صنف", "توحيد حالة الأحرف", "رفض المجهول"],
        tests=[
            t("الاختيار بالاسم", 'r = FamilyRegistry(); r.register("Sharp", ShapeFactory); r.register("rounded", RoundedShapeFactory)\nequal(render_shapes(r.get("SHARP")), ["draw rectangle", "draw square"], "sharp")\nequal(render_shapes(r.get("Rounded")), ["draw rounded rectangle", "draw rounded square"], "rounded")'),
            t("المجهول مرفوض", 'r = FamilyRegistry(); r.register("sharp", ShapeFactory)\nraises(ValueError, r.get, "dotted")\nraises(ValueError, r.get, "rounded")'),
            t("سجلان مستقلان", 'a, b = FamilyRegistry(), FamilyRegistry(); a.register("sharp", ShapeFactory)\nraises(ValueError, b.get, "sharp")'),
        ],
    ),
    dict(
        id="l4-wr-05", title="باب الدخول إلى السجل", kind="تغيير سلوك", level=1, topics=["registry"], prelude="prototype",
        prompt=["سؤال الأتمتة 51 كشف ثغرة: `register` تحفظ المرجع نفسه. أغلقها في `SafeCache` دون نسخ كود الأب."],
        requirements=["تعديل الكائن بعد تسجيله لا يغيّر ما يعيده `get`.", "التسجيل باسم موجود يرفع `ValueError` ولا يغيّر النموذج القديم.", "بقية السلوك موروث."],
        hints=["ما الدالة التي تعطيك نسخة عميقة جاهزة؟", "افحص الاسم أولاً، ثم استدعِ `super().register(name, shape.clone())`."],
        starter='''\
class SafeCache(ShapeCache):
    def register(self, name: str, shape: Shape) -> None:
        super().register(name, shape)
''',
        solution='''\
class SafeCache(ShapeCache):
    def register(self, name: str, shape: Shape) -> None:
        if name in self.names:
            raise ValueError(f"already registered: {name}")
        super().register(name, shape.clone())
''',
        explain=["الآن البابان محميان: نسخة عند الدخول ونسخة عند الخروج.", "`load` في الأب تكتب في القاموس مباشرة ولا تمر بـ `register`، لذلك لا يؤثر عليها الفحص. وبعدها يُرفض تسجيل `circle`."],
        rubric=["النسخ عند التسجيل", "رفض التكرار قبل الكتابة", "استخدام `super()`"],
        tests=[
            t("استقلال النموذج عن الأصل", 's = Shape("Star", 5, {"fill": "black"}); c = SafeCache(); c.register("star", s)\ns.style["fill"] = "white"; s.size = 1\nequal(c.get("star").describe(), "Star(size=5) style={\'fill\': \'black\'}", "get")'),
            t("الاسم المكرر", 'c = SafeCache(); c.load()\nraises(ValueError, c.register, "circle", Shape("X", 1))\nequal(c.get("circle").name, "Circle", "النموذج القديم")'),
            t("النسخ ما زالت مستقلة", 'c = SafeCache(); c.register("a", Shape("A", 1, {"k": "v"}))\nc.get("a").style["k"] = "changed"\nequal(c.get("a").style, {"k": "v"}, "style")'),
        ],
    ),
    dict(
        id="l4-wr-06", title="نسخة مع تعديلات", kind="إضافة دالة", level=2, topics=["copying"], prelude="prototype",
        prompt=["أضف `clone_with` إلى `FlexibleShape`: تنسخ ثم تطبق التعديلات المطلوبة."],
        requirements=["`clone_with(size=20)` تعيد نسخة بالحجم الجديد، والأصل كما هو.", "`style` الممرر **يُدمج** مع الموجود ولا يستبدله.", "اسم حقل غير موجود يرفع `AttributeError`."],
        hints=["استقبل التعديلات بـ `**changes`.", "ابدأ بـ `other = self.clone()` ثم عدّل `other`.", "`hasattr(self, name)` تكشف الاسم الخاطئ، و `other.style.update(...)` تدمج."],
        starter='''\
class FlexibleShape(Shape):
    def clone_with(self, **changes) -> "FlexibleShape":
        # اكتب جسم الدالة
        pass
''',
        solution='''\
class FlexibleShape(Shape):
    def clone_with(self, **changes) -> "FlexibleShape":
        for name in changes:
            if name not in ("name", "size", "style"):
                raise AttributeError(f"unknown field: {name}")
        other = self.clone()
        other.style.update(changes.pop("style", {}))
        for name, value in changes.items():
            setattr(other, name, value)
        return other
''',
        alternatives=['''\
class FlexibleShape(Shape):
    def clone_with(self, **changes):
        other = self.clone()
        for name, value in changes.items():
            if name not in vars(other):
                raise AttributeError(name)
            if name == "style":
                value = {**other.style, **value}
            setattr(other, name, value)
        return other
'''],
        explain=["نبدأ من نسخة عميقة، فكل تعديل بعدها آمن.", "`setattr` تقبل أي اسم دون اعتراض. لولا الفحص لأنشأ `clone_with(sise=5)` حقلاً جديداً خاطئاً بصمت.", "الدمج يعطي معنى «مثل الأصل، لكن...»، وهو ما يريده مستخدم Prototype غالباً."],
        rubric=["البدء من `clone`", "الدمج بدل الاستبدال", "رفض الحقل المجهول", "عدم لمس الأصل"],
        tests=[
            t("تعديل الحجم والاسم", 'a = FlexibleShape("A", 1, {"fill": "red"}); b = a.clone_with(size=20, name="B")\nequal((b.name, b.size, b.style, a.name, a.size), ("B", 20, {"fill": "red"}, "A", 1), "القيم")'),
            t("دمج style دون لمس الأصل", 'a = FlexibleShape("A", 1, {"fill": "red", "line": "thin"}); extra = {"fill": "gold"}; b = a.clone_with(style=extra)\nequal(b.style, {"fill": "gold", "line": "thin"}, "النسخة")\nequal((a.style, extra), ({"fill": "red", "line": "thin"}, {"fill": "gold"}), "الأصل والمعامل")'),
            t("حقل مجهول", 'raises(AttributeError, FlexibleShape("A", 1).clone_with, sise=5)'),
            t("دون تعديلات", 'a = FlexibleShape("A", 1, {"x": "y"}); b = a.clone_with()\nassert b == a and b is not a and b.style is not a.style, "نسخة مستقلة مطابقة"'),
        ],
    ),
    dict(
        id="l4-wr-07", title="نموذج يحمل اتصالاً", kind="تغيير سلوك", level=3, topics=["resources", "copying"], prelude="",
        prompt=["من «مهمة 4»: `Query` يحمل اتصالاً لا يُنسخ وقائمة شروط تُنسخ. اكتب `clone` بحيث يكون القرار واضحاً لكل حقل."],
        requirements=["`connection` مشترك بين النسخ (الكائن نفسه).", "`filters` مستقلة تماماً، وعناصرها قواميس.", "`history` تبدأ فارغة في كل نسخة.", "حقول الأبناء الإضافية تُنسخ أيضاً: ابن أضاف `tags` يحصل على نسخة مستقلة منها."],
        hints=["`copy.deepcopy(self)` ستحاول نسخ الاتصال وتفشل.", "`deepcopy` تقبل قاموس `memo`: ما تجده فيه تستخدمه كما هو دون نسخ.", "`copy.deepcopy(self, {id(self.connection): self.connection})` ثم أعد ضبط `history`."],
        starter='''\
import copy


class Connection:
    def __deepcopy__(self, memo):
        raise TypeError("a live connection cannot be copied")


class Query:
    def __init__(self, connection: Connection, filters: list[dict]) -> None:
        self.connection = connection
        self.filters = filters
        self.history: list[str] = []

    def clone(self) -> "Query":
        return copy.deepcopy(self)
''',
        solution='''\
import copy


class Connection:
    def __deepcopy__(self, memo):
        raise TypeError("a live connection cannot be copied")


class Query:
    def __init__(self, connection: Connection, filters: list[dict]) -> None:
        self.connection = connection
        self.filters = filters
        self.history: list[str] = []

    def clone(self) -> "Query":
        memo = {id(self.connection): self.connection}
        other = copy.deepcopy(self, memo)
        other.history = []
        return other
''',
        alternatives=['''\
import copy


class Connection:
    def __deepcopy__(self, memo):
        raise TypeError("a live connection cannot be copied")


class Query:
    def __init__(self, connection, filters):
        self.connection = connection
        self.filters = filters
        self.history = []

    def clone(self):
        other = copy.copy(self)
        for name, value in vars(self).items():
            if name != "connection":
                setattr(other, name, copy.deepcopy(value))
        other.history = []
        return other
'''],
        explain=["ثلاثة قرارات: يُشارَك، يُنسخ، يُصفَّر. اكتبها في الكود بدل أن تتركها لـ `deepcopy`.", "`memo` هي ذاكرة `deepcopy` الداخلية. عندما نضع فيها الاتصال مسبقاً تعتبره منسوخاً وتستخدمه كما هو.", "البديل يبدأ من نسخة سطحية ثم ينسخ كل حقل عدا الاتصال. الطريقتان تتعاملان مع حقول الأبناء تلقائياً."],
        rubric=["مشاركة الاتصال", "عمق `filters`", "تصفير `history`", "دعم حقول الأبناء"],
        tests=[
            t("الاتصال مشترك والشروط مستقلة", 'q = Query(Connection(), [{"a": 1}]); c = q.clone()\nassert c.connection is q.connection, "الاتصال يجب أن يبقى الكائن نفسه"\nc.filters[0]["a"] = 9; c.filters.append({})\nequal(q.filters, [{"a": 1}], "شروط الأصل")'),
            t("السجل يبدأ فارغاً", 'q = Query(Connection(), []); q.history.append("run"); c = q.clone(); c.history.append("x")\nequal((q.history, c.history), (["run"], ["x"]), "history")'),
            t("حقول الأبناء", '''\
class Tagged(Query):
    def __init__(self, connection, filters, tags):
        super().__init__(connection, filters)
        self.tags = tags
q = Tagged(Connection(), [], ["x"]); c = q.clone(); c.tags.append("y")
equal((type(c).__name__, q.tags, c.tags), ("Tagged", ["x"], ["x", "y"]), "الابن")'''),
        ],
    ),
    dict(
        id="l4-wr-08", title="نموذج بواجهتين", kind="تحسين تصميم", level=2, topics=["abstract-factory"], prelude="",
        prompt=["كل دالة تكرر الشرط `if dark`، وأحدهم نسيه في إحداها. أعد البناء بـ Abstract Factory."],
        requirements=["`Theme` مجرد فيه `create_button()` و `create_checkbox()`.", "`LightTheme` و `DarkTheme`، وكل منتج له `render()` تعيد مثل `light button` و `dark checkbox`.", "`render_form(theme)` تعيد `[زر, مربع]` ولا تحوي أي شرط."],
        hints=["ارسم جدولاً: صفان (فاتح وداكن) وعمودان (زر ومربع). كم منتجاً؟", "المنتجات يمكن أن تكون أربعة أصناف، أو صنفين يستقبلان اسم اللون.", "`render_form` تستدعي `theme.create_button().render()`."],
        starter='''\
from abc import ABC, abstractmethod


def render_form(dark: bool) -> list[str]:
    button = "dark button" if dark else "light button"
    checkbox = "light checkbox"
    return [button, checkbox]
''',
        solution='''\
from abc import ABC, abstractmethod


class Widget:
    def __init__(self, text: str) -> None:
        self.text = text

    def render(self) -> str:
        return self.text


class Theme(ABC):
    @abstractmethod
    def create_button(self) -> Widget: ...

    @abstractmethod
    def create_checkbox(self) -> Widget: ...


class LightTheme(Theme):
    def create_button(self) -> Widget:
        return Widget("light button")

    def create_checkbox(self) -> Widget:
        return Widget("light checkbox")


class DarkTheme(Theme):
    def create_button(self) -> Widget:
        return Widget("dark button")

    def create_checkbox(self) -> Widget:
        return Widget("dark checkbox")


def render_form(theme: Theme) -> list[str]:
    return [theme.create_button().render(), theme.create_checkbox().render()]
''',
        alternatives=['''\
from abc import ABC, abstractmethod

class LightButton:
    def render(self): return "light button"
class LightCheckbox:
    def render(self): return "light checkbox"
class DarkButton:
    def render(self): return "dark button"
class DarkCheckbox:
    def render(self): return "dark checkbox"

class Theme(ABC):
    @abstractmethod
    def create_button(self): pass
    @abstractmethod
    def create_checkbox(self): pass

class LightTheme(Theme):
    def create_button(self): return LightButton()
    def create_checkbox(self): return LightCheckbox()

class DarkTheme(Theme):
    def create_button(self): return DarkButton()
    def create_checkbox(self): return DarkCheckbox()

def render_form(theme):
    return [w.render() for w in (theme.create_button(), theme.create_checkbox())]
'''],
        explain=["الخطأ في الكود القديم (مربع فاتح دائماً) لا يمكن أن يتكرر هنا: من يكتب `DarkTheme` يرى المنتجين معاً في مكان واحد.", "الشرط لم يختفِ من البرنامج، بل انتقل إلى نقطة واحدة تختار `Theme` عند التشغيل."],
        rubric=["عقد مجرد بدالتين", "عائلتان كاملتان", "عميل بلا شروط", "منتجات بواجهة واحدة"],
        tests=[
            t("العائلتان", 'equal(render_form(LightTheme()), ["light button", "light checkbox"], "light")\nequal(render_form(DarkTheme()), ["dark button", "dark checkbox"], "dark")'),
            t("Theme مجرد", 'raises(TypeError, Theme)\nclass Half(Theme):\n    def create_button(self): return None\nraises(TypeError, Half)'),
            t("عائلة جديدة دون تعديل", '''\
class W:
    def __init__(self, s): self.s = s
    def render(self): return self.s
class Blue(Theme):
    def create_button(self): return W("blue button")
    def create_checkbox(self): return W("blue checkbox")
equal(render_form(Blue()), ["blue button", "blue checkbox"], "blue")'''),
        ],
    ),
    dict(
        id="l4-wr-09", title="فاحص توافق العائلة", kind="كتابة اختبار", level=3, topics=["abstract-factory"], prelude="families",
        prompt=["سؤال الأتمتة 47 يقول إن العقد الحقيقي هو الانتماء إلى العائلة. اكتب دالة تفحصه لأي مصنع."],
        requirements=["`strangers(factory, family)` تعيد أسماء دوال الإنشاء التي أنتجت شيئاً من خارج `family`، مرتبة أبجدياً.", "`family` صف من الأصناف المسموحة.", "تفحص كل دالة يبدأ اسمها بـ `create_`، حتى التي يضيفها مصنع جديد لاحقاً."],
        hints=["`dir(factory)` تعطي أسماء كل الدوال مرتبة، ومنها الموروثة.", "`getattr(factory, name)()` تستدعي الدالة باسمها.", "`isinstance(product, family)` تقبل صفاً من الأصناف."],
        starter='''\
def strangers(factory: AbstractFactory, family: tuple[type, ...]) -> list[str]:
    wrong = []
    if not isinstance(factory.create_rectangle(), family):
        wrong.append("create_rectangle")
    return wrong
''',
        solution='''\
def strangers(factory: AbstractFactory, family: tuple[type, ...]) -> list[str]:
    return [
        name
        for name in sorted(dir(factory))
        if name.startswith("create_") and not isinstance(getattr(factory, name)(), family)
    ]
''',
        alternatives=['''\
def strangers(factory, family):
    wrong = set()
    for cls in type(factory).__mro__:
        for name in vars(cls):
            if name[:7] == "create_" and not isinstance(getattr(factory, name)(), family):
                wrong.add(name)
    return sorted(wrong)
'''],
        explain=["الفحص اليدوي في الكود الأولي ينسى أي منتج يُضاف لاحقاً. المرور على الأسماء يجعل الاختبار يكبر مع العقد.", "هذا أقوى من فحص نص `draw()`: يعمل حتى لو تشابهت النصوص."],
        rubric=["المرور على كل دوال الإنشاء", "استدعاء بالاسم", "`isinstance` مع الصف", "الترتيب"],
        tests=[
            t("العائلات السليمة", 'equal(strangers(ShapeFactory(), (Rectangle, Square)), [], "sharp")\nequal(strangers(RoundedShapeFactory(), (RoundedRectangle, RoundedSquare)), [], "rounded")'),
            t("كل المنتجات غريبة", 'equal(strangers(ShapeFactory(), (RoundedRectangle, RoundedSquare)), ["create_rectangle", "create_square"], "sharp مع عائلة rounded")'),
            t("مصنع مخلوط ومنتج جديد", '''\
class Mixed(RoundedShapeFactory):
    def create_square(self): return Square()
    def create_arrow(self): return Rectangle()
    def cleanup(self): raise RuntimeError("must not be called")
equal(strangers(Mixed(), (RoundedRectangle, RoundedSquare)), ["create_arrow", "create_square"], "mixed")'''),
        ],
    ),
    dict(
        id="l4-wr-10", title="سجل يحمّل عند الحاجة", kind="تطبيق نمط", level=3, topics=["registry"], prelude="prototype",
        prompt=["بناء كل نموذج مكلف. اكتب `LazyCache` تبني النموذج أول مرة يُطلب، ثم توزع نسخاً منه."],
        requirements=["`LazyCache(builders)` تستقبل قاموساً: الاسم ← دالة بلا معاملات تعيد `Shape`.", "دالة البناء تُستدعى مرة واحدة على الأكثر لكل اسم، وليس عند إنشاء السجل.", "`get(name)` تعيد نسخة مستقلة، حتى في المرة الأولى.", "إذا فشل البناء يصل الاستثناء، والمحاولة التالية تبني من جديد. الاسم المجهول `KeyError`."],
        hints=["تحتاج قاموسين: البنّاؤون، والنماذج الجاهزة.", "المرة الأولى فخ: لا تُعِد الكائن الذي خزّنته الآن.", "خزّن بعد نجاح البناء، فلا يبقى أثر للفشل."],
        starter='''\
class LazyCache:
    def __init__(self, builders: dict) -> None:
        self._prototypes = {name: build() for name, build in builders.items()}

    def get(self, name: str) -> Shape:
        return self._prototypes[name].clone()
''',
        solution='''\
class LazyCache:
    def __init__(self, builders: dict) -> None:
        self._builders = dict(builders)
        self._prototypes: dict[str, Shape] = {}

    def get(self, name: str) -> Shape:
        if name not in self._prototypes:
            self._prototypes[name] = self._builders[name]()
        return self._prototypes[name].clone()
''',
        explain=["السطر `x = build(); self._prototypes[name] = x; return x` يسرّب النموذج الأصلي للعميل الأول فقط، وهو خطأ لا يظهر إلا عند العميل الثاني.", "إذا رفع البناء استثناءً فالإسناد لا يتم، فلا نحتاج `try`.", "سترى الفكرة نفسها باسم Virtual Proxy في المحاضرة 5."],
        rubric=["التأجيل إلى أول `get`", "البناء مرة واحدة", "نسخة في المرة الأولى أيضاً", "الفشل لا يُخزَّن"],
        tests=[
            t("بناء كسول ومرة واحدة", 'log = []\ndef build():\n    log.append(1)\n    return Shape("S", 1, {"a": "b"})\nc = LazyCache({"s": build})\nequal(len(log), 0, "البناء عند الإنشاء")\nc.get("s"); c.get("s")\nequal(len(log), 1, "عدد مرات البناء")'),
            t("العميل الأول لا يفسد النموذج", 'c = LazyCache({"s": lambda: Shape("S", 1, {"a": "b"})})\nfirst = c.get("s"); first.style["a"] = "changed"; first.size = 9\nequal((c.get("s").style, c.get("s").size), ({"a": "b"}, 1), "النسخة الثانية")'),
            t("الفشل لا يُخزَّن", 'tries = []\ndef flaky():\n    tries.append(1)\n    if len(tries) == 1: raise OSError("disk")\n    return Shape("S", 2)\nc = LazyCache({"s": flaky})\nraises(OSError, c.get, "s")\nequal(c.get("s").size, 2, "المحاولة الثانية")\nraises(KeyError, c.get, "unknown")'),
        ],
    ),
]
