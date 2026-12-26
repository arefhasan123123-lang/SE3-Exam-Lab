"""تمارين كتابة وتعديل الأكواد.

التصحيح يعتمد على tests (سلوك) وليس على مطابقة النص. يضمن tools/build.py أن:
  * solution تجتاز كل الاختبارات،
  * starter تفشل في اختبار واحد على الأقل،
  * كل حل بديل في alternatives يجتاز الاختبارات أيضاً (قبول الحلول المختلفة).
الاختبارات التي ينجح فيها starter تُعلَّم آلياً guard: لا تمنح علامة، لكن كسرها يخصم.

داخل كود الاختبار تتوفر: equal(actual, expected, label) و raises(Exc, func, *args) و approx(a, b).
rubric: بنود المراجعة الذاتية عندما يتعذر تشغيل Python في المتصفح.
"""

LIB_SETUP = '''\
def make(copies=1, members=("S001", "S002")):
    library = Library()
    library.add_book(Book("ISBN-1", "Clean Code", "Robert C. Martin", copies))
    for member_id in members:
        library.add_member(Member(member_id, "Name", MemberType.STUDENT, "a@b.c"))
    return library
D = lambda day, month=10: date(2026, month, day)
'''

LIB_METHODS_HEAD = '''\
class Library:
    LOAN_DAYS = 14

    def __init__(self) -> None:
        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}
        self._loans: list[Loan] = []

    def add_book(self, book: Book) -> None:
        self._books[book.isbn] = book

    def add_member(self, member: Member) -> None:
        self._members[member.member_id] = member
'''

WRITING = [
    # ------------------------------------------------------------------ 1
    dict(
        id="wr-01", title="خماسي منتظم دون لمس Drawing", kind="إضافة صنف", level=1,
        topics=["polymorphism", "dataclass"], prelude="shapes",
        prompt=["هذا هو تمرين «نقطة تحقق 1» في المحاضرة. اكتب الصنف `Pentagon` لخماسي منتظم طول ضلعه `side`، بحيث يعمل داخل `Drawing` دون أي تعديل عليه."],
        requirements=[
            "يرث من `Shape` ويكون `@dataclass(frozen=True)` كبقية الأشكال.",
            "يرفض الضلع غير الموجب برفع `ValueError`.",
            "المحيط = 5 × الضلع.",
            "المساحة = `math.sqrt(25 + 10 * math.sqrt(5)) / 4 * side**2`.",
        ],
        starter='''\
@dataclass(frozen=True)
class Pentagon(Shape):
    side: float

    # أكمل الصنف هنا
''',
        solution='''\
@dataclass(frozen=True)
class Pentagon(Shape):
    side: float

    def __post_init__(self) -> None:
        if self.side <= 0:
            raise ValueError("side must be positive")

    def area(self) -> float:
        return math.sqrt(25 + 10 * math.sqrt(5)) / 4 * self.side**2

    def perimeter(self) -> float:
        return 5 * self.side
''',
        alternatives=['''\
class Pentagon(Shape):
    def __init__(self, side):
        if not side > 0:
            raise ValueError("bad side")
        self.side = side

    def perimeter(self):
        return self.side * 5

    def area(self):
        apothem = self.side / (2 * math.tan(math.pi / 5))
        return self.perimeter() * apothem / 2
'''],
        explain=[
            "العقد يطلب دالتين مجردتين. نسيان واحدة منهما يجعل `Pentagon(2)` يرفع `TypeError` حتى لو لم تستدعِ الدالة الناقصة.",
            "`describe` لا تُكتب من جديد لأنها موروثة وتستدعي `area` و `perimeter` الخاصتين بك.",
            "لم يتغير سطر واحد في `Drawing`. هذا هو مبدأ الفتح/الإغلاق (OCP): مفتوح للتوسعة بصنف جديد، مغلق أمام تعديل الكود الموجود.",
        ],
        rubric=["الوراثة من `Shape` موجودة", "رفض القيم `<= 0` عند الإنشاء", "دالتا `area` و `perimeter` بالاسمين الصحيحين", "المعادلتان صحيحتان"],
        tests=[
            dict(name="المحيط يساوي 5 × الضلع", code='equal(Pentagon(2).perimeter(), 10, "المحيط")'),
            dict(name="المساحة صحيحة", code='value = Pentagon(2).area()\nassert approx(value, 6.881909602), f"مساحة Pentagon(2) يجب أن تقارب 6.8819 والناتج {value}"'),
            dict(name="يرفض الضلع صفر والسالب", code="raises(ValueError, Pentagon, 0)\nraises(ValueError, Pentagon, -1)"),
            dict(name="يعمل داخل Drawing كما هو", code='''\
d = Drawing("t"); d.add(Pentagon(2)); d.add(Square(1))
assert isinstance(Pentagon(2), Shape), "Pentagon يجب أن يرث من Shape"
assert approx(d.total_area(), 7.881909602), f"المساحة الكلية {d.total_area()}"
equal(d.describe_all()[0], "Pentagon: area=6.88, perimeter=10.00", "الوصف")'''),
        ],
    ),
    # ------------------------------------------------------------------ 2
    dict(
        id="wr-02", title="أكبر شكل في الرسم", kind="إضافة دالة", level=1,
        topics=["polymorphism"], prelude="shapes",
        prompt=["أضف إلى `Drawing` دالة `largest()` تعيد الشكل ذا المساحة الأكبر، أو `None` إذا كان الرسم فارغاً."],
        requirements=["تعيد كائن الشكل نفسه وليس مساحته.", "لا تفحص نوع الشكل بـ `isinstance`.", "إذا تساوى شكلان، يُعاد الأسبق إضافةً."],
        starter='''\
class Drawing:
    def __init__(self, name: str) -> None:
        self.name = name
        self._shapes: list[Shape] = []

    def add(self, shape: Shape) -> None:
        self._shapes.append(shape)

    def total_area(self) -> float:
        return sum(shape.area() for shape in self._shapes)

    # أضف الدالة المطلوبة هنا
''',
        solution='''\
class Drawing:
    def __init__(self, name: str) -> None:
        self.name = name
        self._shapes: list[Shape] = []

    def add(self, shape: Shape) -> None:
        self._shapes.append(shape)

    def total_area(self) -> float:
        return sum(shape.area() for shape in self._shapes)

    def largest(self) -> Shape | None:
        if not self._shapes:
            return None
        return max(self._shapes, key=lambda shape: shape.area())
''',
        alternatives=['''\
class Drawing:
    def __init__(self, name):
        self.name = name
        self._shapes = []
    def add(self, shape):
        self._shapes.append(shape)
    def total_area(self):
        return sum(s.area() for s in self._shapes)
    def largest(self):
        best = None
        for shape in self._shapes:
            if best is None or shape.area() > best.area():
                best = shape
        return best
'''],
        explain=[
            "`max` على قائمة فارغة ترفع `ValueError`، لذلك نعالج الحالة الفارغة أولاً. البديل المكافئ: `max(..., default=None)`.",
            "المعامل `key` يحدد **بماذا** نقارن، بينما القيمة المعادة هي العنصر نفسه.",
            "`max` تعيد أول عنصر يحقق القيمة العظمى. وإذا كتبتها بحلقة فاستخدم `>` وليس `>=` للحفاظ على ذلك.",
        ],
        rubric=["معالجة الرسم الفارغ بإعادة `None`", "المقارنة بـ `area()` دون فحص النوع", "إعادة الشكل نفسه لا المساحة", "عند التساوي يبقى الأول"],
        tests=[
            dict(name="رسم فارغ يعيد None", code='equal(Drawing("t").largest(), None, "largest لرسم فارغ")'),
            dict(name="يعيد الشكل الأكبر بين أنواع مختلفة", code='d = Drawing("t")\nbig = Circle(3)\nfor s in (Square(4), big, Rectangle(3, 5)): d.add(s)\nassert d.largest() is big, f"المتوقع Circle(3) والناتج {d.largest()!r}"'),
            dict(name="عند التساوي يعيد الأسبق", code='d = Drawing("t")\nfirst, second = Rectangle(2, 8), Square(4)\nd.add(first); d.add(second)\nassert d.largest() is first, f"المتوقع الأول والناتج {d.largest()!r}"'),
            dict(name="يعمل مع شكل جديد غير معروف", code='''\
class Dot(Shape):
    def area(self): return 1000
    def perimeter(self): return 0
d = Drawing("t"); d.add(Square(2)); dot = Dot(); d.add(dot)
assert d.largest() is dot, "الدالة لا تتعامل مع نوع جديد من الأشكال"'''),
            dict(name="total_area ما زالت تعمل", code='d = Drawing("t"); d.add(Square(2)); d.add(Square(3))\nequal(d.total_area(), 13, "total_area")'),
        ],
    ),
    # ------------------------------------------------------------------ 3
    dict(
        id="wr-03", title="تكبير مستطيل لا يتغير", kind="إضافة دالة", level=1,
        topics=["dataclass", "encapsulation"], prelude="shape_base",
        prompt=["الصنف `Rectangle` مجمّد `frozen=True`، فلا يمكن تعديل أبعاده. أضف إليه دالة `scale(factor)` وخاصية `is_square`."],
        requirements=["`scale` تعيد مستطيلاً **جديداً** أبعاده مضروبة بالمعامل، ولا تغيّر الأصلي.", "معامل صفر أو سالب يرفع `ValueError`.", "`is_square` خاصية تُقرأ دون أقواس، وتعيد `True` إذا تساوى البعدان."],
        starter='''\
from dataclasses import dataclass


@dataclass(frozen=True)
class Rectangle(Shape):
    width: float
    height: float

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)

    # أضف الدالة والخاصية هنا
''',
        solution='''\
from dataclasses import dataclass


@dataclass(frozen=True)
class Rectangle(Shape):
    width: float
    height: float

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)

    def scale(self, factor: float) -> "Rectangle":
        return Rectangle(self.width * factor, self.height * factor)

    @property
    def is_square(self) -> bool:
        return self.width == self.height
''',
        alternatives=['''\
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Rectangle(Shape):
    width: float
    height: float
    def __post_init__(self):
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
    def area(self): return self.width * self.height
    def perimeter(self): return 2 * (self.width + self.height)
    def scale(self, factor):
        if factor <= 0:
            raise ValueError("factor must be positive")
        return replace(self, width=self.width * factor, height=self.height * factor)
    @property
    def is_square(self): return self.width == self.height
'''],
        explain=[
            "كتابة `self.width *= factor` ترفع `FrozenInstanceError`. النمط الصحيح مع الكائنات المجمّدة هو إعادة كائن جديد.",
            "لم نكتب فحصاً للمعامل: ضرب البعد بصفر أو سالب ينتج بعداً غير موجب، فيرفضه `__post_init__` للكائن الجديد. كتابة فحص صريح برسالة أوضح مقبولة أيضاً.",
            "نسيان `@property` فخ شائع: `rect.is_square` تصبح كائن دالة، وقيمتها المنطقية `True` دائماً.",
        ],
        rubric=["إنشاء كائن جديد بدل التعديل", "رفض المعامل غير الموجب", "`@property` فوق `is_square`", "المقارنة بين البعدين"],
        tests=[
            dict(name="scale تعيد مستطيلاً بأبعاد جديدة", code='r = Rectangle(2, 3).scale(2)\nequal((r.width, r.height), (4, 6), "الأبعاد بعد التكبير")\nassert isinstance(r, Rectangle), "يجب إعادة Rectangle"'),
            dict(name="الأصلي لا يتغير", code='r = Rectangle(2, 3); r.scale(5)\nequal((r.width, r.height), (2, 3), "أبعاد الأصلي")'),
            dict(name="المعامل غير الموجب مرفوض", code="r = Rectangle(2, 3)\nraises(ValueError, r.scale, 0)\nraises(ValueError, r.scale, -2)"),
            dict(name="is_square خاصية صحيحة", code='equal(Rectangle(4, 4).is_square, True, "is_square لمستطيل 4×4")\nequal(Rectangle(4, 5).is_square, False, "is_square لمستطيل 4×5")'),
            dict(name="المستطيل ما زال مجمّداً", code='r = Rectangle(2, 3)\nraises(AttributeError, setattr, r, "width", 9)'),
        ],
    ),
    # ------------------------------------------------------------------ 4
    dict(
        id="wr-04", title="المساحة حسب النوع", kind="إضافة دالة", level=2,
        topics=["polymorphism"], prelude="shapes",
        prompt=["أضف إلى `Drawing` دالة `area_by_type()` تعيد قاموساً: المفتاح اسم الصنف، والقيمة مجموع مساحات الأشكال من هذا الصنف."],
        requirements=["مثال: مربعان مساحتهما 4 و 9 ومستطيل مساحته 6 تعطي `{\"Square\": 13, \"Rectangle\": 6}`.", "يجب أن تعمل مع أي صنف يُضاف مستقبلاً دون تعديل.", "رسم فارغ يعيد قاموساً فارغاً."],
        starter='''\
class Drawing:
    def __init__(self, name: str) -> None:
        self.name = name
        self._shapes: list[Shape] = []

    def add(self, shape: Shape) -> None:
        self._shapes.append(shape)

    def area_by_type(self) -> dict[str, float]:
        # اكتب جسم الدالة
        pass
''',
        solution='''\
class Drawing:
    def __init__(self, name: str) -> None:
        self.name = name
        self._shapes: list[Shape] = []

    def add(self, shape: Shape) -> None:
        self._shapes.append(shape)

    def area_by_type(self) -> dict[str, float]:
        totals: dict[str, float] = {}
        for shape in self._shapes:
            name = type(shape).__name__
            totals[name] = totals.get(name, 0) + shape.area()
        return totals
''',
        alternatives=['''\
from collections import defaultdict

class Drawing:
    def __init__(self, name):
        self.name = name
        self._shapes = []
    def add(self, shape):
        self._shapes.append(shape)
    def area_by_type(self):
        totals = defaultdict(float)
        for shape in self._shapes:
            totals[shape.__class__.__name__] += shape.area()
        return dict(totals)
'''],
        explain=[
            "`type(shape).__name__` هي الأداة نفسها المستخدمة في `describe`، وتعطي اسم الصنف الفعلي كنص.",
            "`totals.get(name, 0)` تعيد 0 عند أول ظهور للاسم. كتابة `totals[name] += ...` مباشرة ترفع `KeyError`.",
            "سلسلة `if isinstance(...)` لكل نوع كانت ستعمل اليوم وتفشل عند إضافة `Pentagon`.",
        ],
        rubric=["الحصول على اسم الصنف من الكائن", "معالجة أول ظهور للمفتاح", "الجمع بـ `area()`", "عدم ذكر أسماء أصناف محددة"],
        tests=[
            dict(name="رسم فارغ يعيد {}", code='equal(Drawing("t").area_by_type(), {}, "رسم فارغ")'),
            dict(name="يجمع مساحات النوع الواحد", code='d = Drawing("t")\nfor s in (Square(2), Rectangle(2, 3), Square(3)): d.add(s)\nequal(d.area_by_type(), {"Square": 13, "Rectangle": 6}, "الناتج")'),
            dict(name="يعمل مع صنف جديد", code='''\
class Dot(Shape):
    def area(self): return 1
    def perimeter(self): return 0
d = Drawing("t"); d.add(Dot()); d.add(Dot())
equal(d.area_by_type(), {"Dot": 2}, "الناتج")'''),
            dict(name="استدعاؤها مرتين يعطي الناتج نفسه", code='d = Drawing("t"); d.add(Square(2))\nd.area_by_type()\nequal(d.area_by_type(), {"Square": 4}, "الاستدعاء الثاني")'),
        ],
    ),
    # ------------------------------------------------------------------ 5
    dict(
        id="wr-05", title="سقف للغرامة ويوم سماح", kind="تعديل شرط", level=2,
        topics=["dates"], prelude="loan",
        prompt=["عدّل `Loan` بحيث تتغير سياسة الغرامة. اكتب الصنف الابن `FairLoan` وأعد تعريف `fine` فيه."],
        requirements=[
            "إذا كان التأخير يومين أو أقل فلا غرامة إطلاقاً.",
            "إذا زاد عن يومين تُحسب الغرامة عن **كل** أيام التأخير.",
            "لا تتجاوز الغرامة `MAX_FINE` المعرّفة على مستوى الصنف وقيمتها 10.0.",
            "استخدم `days_overdue` ولا تكرر حساب التواريخ.",
        ],
        starter='''\
class FairLoan(Loan):
    GRACE_DAYS = 2
    MAX_FINE = 10.0

    def fine(self, daily_rate: float = 0.5, today: date | None = None) -> float:
        return round(self.days_overdue(today) * daily_rate, 2)
''',
        solution='''\
class FairLoan(Loan):
    GRACE_DAYS = 2
    MAX_FINE = 10.0

    def fine(self, daily_rate: float = 0.5, today: date | None = None) -> float:
        days = self.days_overdue(today)
        if days <= self.GRACE_DAYS:
            return 0.0
        return min(round(days * daily_rate, 2), self.MAX_FINE)
''',
        alternatives=['''\
class FairLoan(Loan):
    GRACE_DAYS = 2
    MAX_FINE = 10.0

    def fine(self, daily_rate=0.5, today=None):
        amount = 0.0
        if self.days_overdue(today) > FairLoan.GRACE_DAYS:
            amount = super().fine(daily_rate, today)
        if amount > self.MAX_FINE:
            amount = self.MAX_FINE
        return amount
'''],
        explain=[
            "الحد الفاصل هو `<=`: عبارة «يومين أو أقل» تشمل اليوم الثاني. القراءة الدقيقة للنص نصف الحل.",
            "بعد تجاوز فترة السماح تُحسب كل الأيام، فلا نطرح `GRACE_DAYS`. خمسة أيام تعطي 2.5 وليس 1.5.",
            "`min(value, limit)` تعبّر عن «لا يتجاوز»، وهي أقصر وأوضح من شرط إضافي.",
        ],
        rubric=["شرط فترة السماح بالحد الصحيح", "حساب كل الأيام بعد السماح", "تطبيق السقف", "استخدام `days_overdue`"],
        tests=[
            dict(name="اليوم الثاني من التأخير معفى", code='loan = FairLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nequal(loan.fine(0.5, date(2026, 10, 16)), 0, "تأخير يوم")\nequal(loan.fine(0.5, date(2026, 10, 17)), 0, "تأخير يومين")'),
            dict(name="اليوم الثالث يُحسب كاملاً", code='loan = FairLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nequal(loan.fine(0.5, date(2026, 10, 18)), 1.5, "تأخير 3 أيام")\nequal(loan.fine(0.5, date(2026, 10, 20)), 2.5, "تأخير 5 أيام")'),
            dict(name="الغرامة لا تتجاوز 10", code='loan = FairLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nequal(loan.fine(0.5, date(2026, 12, 15)), 10.0, "تأخير 61 يوماً")\nequal(loan.fine(0.5, date(2026, 11, 4)), 10.0, "تأخير 20 يوماً")'),
            dict(name="لا غرامة قبل الاستحقاق", code='loan = FairLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nequal(loan.fine(0.5, date(2026, 10, 10)), 0, "قبل الاستحقاق")'),
        ],
    ),
    # ------------------------------------------------------------------ 6
    dict(
        id="wr-06", title="غرامة لا تختفي", kind="تغيير سلوك", level=2,
        topics=["dates"], prelude="",
        prompt=["في كود المحاضرة تصبح الغرامة صفراً بمجرد إعادة الكتاب، حتى لو أُعيد متأخراً. عدّل `days_overdue` بحيث يتوقف العدّ عند تاريخ الإرجاع بدل أن يختفي."],
        requirements=["إعارة أُعيدت متأخرة: التأخير = تاريخ الإرجاع - الاستحقاق، مهما كان `today`.", "إعارة أُعيدت في موعدها: صفر.", "إعارة لم تُرجع: السلوك الحالي نفسه.", "لا تغيّر `is_overdue`: يجب أن تبقى خاطئة بعد الإرجاع."],
        starter='''\
from dataclasses import dataclass
from datetime import date


@dataclass
class Loan:
    book_isbn: str
    member_id: str
    borrowed_on: date
    due_on: date
    returned_on: date | None = None

    @property
    def is_active(self) -> bool:
        return self.returned_on is None

    def is_overdue(self, today: date | None = None) -> bool:
        today = today or date.today()
        return self.is_active and today > self.due_on

    def days_overdue(self, today: date | None = None) -> int:
        today = today or date.today()
        if not self.is_overdue(today):
            return 0
        return (today - self.due_on).days

    def fine(self, daily_rate: float = 0.5, today: date | None = None) -> float:
        return round(self.days_overdue(today) * daily_rate, 2)
''',
        solution='''\
from dataclasses import dataclass
from datetime import date


@dataclass
class Loan:
    book_isbn: str
    member_id: str
    borrowed_on: date
    due_on: date
    returned_on: date | None = None

    @property
    def is_active(self) -> bool:
        return self.returned_on is None

    def is_overdue(self, today: date | None = None) -> bool:
        today = today or date.today()
        return self.is_active and today > self.due_on

    def days_overdue(self, today: date | None = None) -> int:
        end = self.returned_on or today or date.today()
        return max((end - self.due_on).days, 0)

    def fine(self, daily_rate: float = 0.5, today: date | None = None) -> float:
        return round(self.days_overdue(today) * daily_rate, 2)
''',
        alternatives=['''\
from dataclasses import dataclass
from datetime import date

@dataclass
class Loan:
    book_isbn: str
    member_id: str
    borrowed_on: date
    due_on: date
    returned_on: date | None = None

    @property
    def is_active(self):
        return self.returned_on is None

    def is_overdue(self, today=None):
        today = today or date.today()
        return self.is_active and today > self.due_on

    def days_overdue(self, today=None):
        if self.is_active:
            last = today if today is not None else date.today()
        else:
            last = self.returned_on
        if last <= self.due_on:
            return 0
        return (last - self.due_on).days

    def fine(self, daily_rate=0.5, today=None):
        return round(self.days_overdue(today) * daily_rate, 2)
'''],
        explain=[
            "السبب أن `days_overdue` تعتمد على `is_overdue`، وهذه تشترط أن تكون الإعارة نشطة. نفصل السؤالين: «هل هي متأخرة الآن؟» و«كم يوماً تأخرت؟».",
            "`self.returned_on or today or date.today()` تختار أول قيمة موجودة: تاريخ الإرجاع إن وُجد، ثم التاريخ الممرر، ثم اليوم.",
            "`max(..., 0)` تمنع الأيام السالبة عندما يُعاد الكتاب مبكراً.",
            "في أسئلة الدكتور التزم بسلوك الكود المعروض. هذا التمرين تعديل مطلوب صراحة، وليس وصفاً لكود المحاضرة.",
        ],
        rubric=["استخدام `returned_on` كنهاية للعدّ", "عدم ظهور أيام سالبة", "بقاء حالة الإعارة النشطة كما هي", "عدم تعديل `is_overdue`"],
        tests=[
            dict(name="إرجاع متأخر يثبّت الغرامة", code='loan = Loan("I", "S", date(2026, 10, 1), date(2026, 10, 15), date(2026, 10, 20))\nequal(loan.days_overdue(date(2026, 12, 1)), 5, "أيام التأخير")\nequal(loan.fine(0.5, date(2026, 12, 1)), 2.5, "الغرامة")'),
            dict(name="إرجاع في الموعد أو قبله: صفر", code='loan = Loan("I", "S", date(2026, 10, 1), date(2026, 10, 15), date(2026, 10, 15))\nequal(loan.days_overdue(date(2026, 12, 1)), 0, "إرجاع يوم الاستحقاق")\nloan.returned_on = date(2026, 10, 10)\nequal(loan.days_overdue(date(2026, 12, 1)), 0, "إرجاع مبكر")'),
            dict(name="الإعارة النشطة كما كانت", code='loan = Loan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nequal(loan.days_overdue(date(2026, 10, 10)), 0, "قبل الاستحقاق")\nequal(loan.days_overdue(date(2026, 10, 20)), 5, "بعد الاستحقاق")'),
            dict(name="is_overdue لم تتغير", code='loan = Loan("I", "S", date(2026, 10, 1), date(2026, 10, 15), date(2026, 10, 20))\nequal(loan.is_overdue(date(2026, 12, 1)), False, "is_overdue بعد الإرجاع")\nloan.returned_on = None\nequal(loan.is_overdue(date(2026, 10, 16)), True, "is_overdue لإعارة نشطة")'),
        ],
    ),
    # ------------------------------------------------------------------ 7
    dict(
        id="wr-07", title="تمديد الإعارة", kind="إضافة دالة وتحقق", level=2,
        topics=["dates", "exceptions"], prelude="loan",
        prompt=["أضف التمديد إلى الإعارة عبر الصنف الابن `RenewableLoan`. اكتب الدالة `renew(days, today)`."],
        requirements=[
            "تؤخر `due_on` بعدد الأيام المطلوب.",
            "ترفع `ValueError` إذا كانت الإعارة قد أُعيدت.",
            "ترفع `ValueError` إذا كانت متأخرة في تاريخ `today`.",
            "ترفع `ValueError` إذا كان `days` أصغر من 1.",
            "عند الرفض لا يتغير `due_on`.",
        ],
        starter='''\
from datetime import timedelta


class RenewableLoan(Loan):
    def renew(self, days: int, today: date) -> None:
        # اكتب جسم الدالة
        pass
''',
        solution='''\
from datetime import timedelta


class RenewableLoan(Loan):
    def renew(self, days: int, today: date) -> None:
        if days < 1:
            raise ValueError("days must be at least 1")
        if not self.is_active:
            raise ValueError("loan is already returned")
        if self.is_overdue(today):
            raise ValueError("cannot renew an overdue loan")
        self.due_on += timedelta(days=days)
''',
        alternatives=['''\
import datetime

class RenewableLoan(Loan):
    def renew(self, days, today):
        if self.returned_on is not None or today > self.due_on or days <= 0:
            raise ValueError("renewal refused")
        self.due_on = self.due_on + datetime.timedelta(days)
'''],
        explain=[
            "كل الفحوص قبل أول تعديل. هذا ما يضمن أن الدالة إما تنجح كاملة أو تترك الكائن كما كان.",
            "`is_active` خاصية فتُكتب دون أقواس، أما `is_overdue` فدالة تحتاج تاريخاً.",
            "جمع `date` مع عدد صحيح يرفع `TypeError`، لذلك نستخدم `timedelta(days=days)`.",
            "التمديد في يوم الاستحقاق نفسه مسموح، لأن `is_overdue` تستخدم `>`.",
        ],
        rubric=["ثلاثة فحوص قبل التعديل", "رفع `ValueError` وليس الطباعة", "استخدام `timedelta`", "السماح بالتمديد يوم الاستحقاق"],
        tests=[
            dict(name="التمديد يؤخر الاستحقاق", code='loan = RenewableLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nloan.renew(7, date(2026, 10, 10))\nequal(loan.due_on, date(2026, 10, 22), "due_on")'),
            dict(name="مسموح يوم الاستحقاق نفسه", code='loan = RenewableLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nloan.renew(1, date(2026, 10, 15))\nequal(loan.due_on, date(2026, 10, 16), "due_on")'),
            dict(name="يرفض الإعارة المتأخرة دون تغييرها", code='loan = RenewableLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nraises(ValueError, loan.renew, 7, date(2026, 10, 16))\nequal(loan.due_on, date(2026, 10, 15), "due_on بعد الرفض")'),
            dict(name="يرفض الإعارة المُرجعة", code='loan = RenewableLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15), date(2026, 10, 5))\nraises(ValueError, loan.renew, 7, date(2026, 10, 6))'),
            dict(name="يرفض الأيام غير الموجبة", code='loan = RenewableLoan("I", "S", date(2026, 10, 1), date(2026, 10, 15))\nraises(ValueError, loan.renew, 0, date(2026, 10, 2))\nraises(ValueError, loan.renew, -3, date(2026, 10, 2))\nequal(loan.due_on, date(2026, 10, 15), "due_on بعد الرفض")'),
        ],
    ),
    # ------------------------------------------------------------------ 8
    dict(
        id="wr-08", title="حد أقصى للإعارات النشطة", kind="إضافة تحقق", level=3,
        topics=["exceptions"], prelude="library_core",
        prompt=["أضف قاعدة جديدة إلى `Library`: لا يمكن للعضو أن يملك أكثر من `MAX_ACTIVE` إعارات نشطة في الوقت نفسه. عرّف الاستثناء المناسب وعدّل `borrow`."],
        requirements=[
            "الاستثناء `LoanLimitReached` يرث من `LibraryError`.",
            "الإعارات المُرجعة لا تُحسب.",
            "إذا طلب العضو كتاباً لديه إعارة نشطة عليه يبقى الاستثناء `AlreadyBorrowed` حتى لو بلغ الحد.",
            "عند الرفض لا ينقص عدد النسخ المتاحة.",
        ],
        starter=LIB_METHODS_HEAD.replace("    LOAN_DAYS = 14\n", "    LOAN_DAYS = 14\n    MAX_ACTIVE = 2\n") + '''\

    def borrow(self, member_id: str, isbn: str, today: date) -> Loan:
        if member_id not in self._members:
            raise ValueError(f"unknown member: {member_id}")
        if isbn not in self._books:
            raise ValueError(f"unknown book: {isbn}")
        if any(
            loan.is_active and loan.member_id == member_id and loan.book_isbn == isbn
            for loan in self._loans
        ):
            raise AlreadyBorrowed(member_id, isbn)
        self._books[isbn].borrow_copy()
        loan = Loan(isbn, member_id, today, today + timedelta(days=self.LOAN_DAYS))
        self._loans.append(loan)
        return loan
''',
        solution='''\
class LoanLimitReached(LibraryError):
    def __init__(self, member_id: str, limit: int) -> None:
        super().__init__(f"member {member_id} reached the limit of {limit} active loans")


''' + LIB_METHODS_HEAD.replace("    LOAN_DAYS = 14\n", "    LOAN_DAYS = 14\n    MAX_ACTIVE = 2\n") + '''\

    def borrow(self, member_id: str, isbn: str, today: date) -> Loan:
        if member_id not in self._members:
            raise ValueError(f"unknown member: {member_id}")
        if isbn not in self._books:
            raise ValueError(f"unknown book: {isbn}")
        if any(
            loan.is_active and loan.member_id == member_id and loan.book_isbn == isbn
            for loan in self._loans
        ):
            raise AlreadyBorrowed(member_id, isbn)
        active = sum(loan.is_active and loan.member_id == member_id for loan in self._loans)
        if active >= self.MAX_ACTIVE:
            raise LoanLimitReached(member_id, self.MAX_ACTIVE)
        self._books[isbn].borrow_copy()
        loan = Loan(isbn, member_id, today, today + timedelta(days=self.LOAN_DAYS))
        self._loans.append(loan)
        return loan
''',
        alternatives=['''\
class LoanLimitReached(LibraryError):
    pass

''' + LIB_METHODS_HEAD.replace("    LOAN_DAYS = 14\n", "    LOAN_DAYS = 14\n    MAX_ACTIVE = 2\n") + '''\

    def borrow(self, member_id, isbn, today):
        if member_id not in self._members:
            raise ValueError("unknown member")
        if isbn not in self._books:
            raise ValueError("unknown book")
        mine = [l for l in self._loans if l.member_id == member_id and l.is_active]
        for l in mine:
            if l.book_isbn == isbn:
                raise AlreadyBorrowed(member_id, isbn)
        if len(mine) == self.MAX_ACTIVE:
            raise LoanLimitReached("limit")
        self._books[isbn].borrow_copy()
        loan = Loan(isbn, member_id, today, today + timedelta(days=self.LOAN_DAYS))
        self._loans.append(loan)
        return loan
'''],
        explain=[
            "مكان الفحص هو الجواب: بعد `AlreadyBorrowed` كي تبقى الرسالة الأدق أولاً، وقبل `borrow_copy()` كي لا تنقص نسخة ثم نرفض.",
            "الشرط `>=` لأننا نفحص **قبل** إضافة الإعارة الجديدة. استخدام `>` يسمح بإعارة إضافية.",
            "`sum` على قيم منطقية تعدّ الصحيحة منها، لأن `True` تُحسب 1.",
            "الوراثة من `LibraryError` تجعل كل كود يلتقط أخطاء المكتبة يتعامل مع القاعدة الجديدة دون تعديل.",
        ],
        rubric=["تعريف الاستثناء وارثاً من `LibraryError`", "عدّ النشطة فقط ولهذا العضو فقط", "استخدام `>=`", "وضع الفحص بعد `AlreadyBorrowed` وقبل `borrow_copy`"],
        tests=[
            dict(name="يرفض الإعارة الثالثة", code='''\
lib = Library(); lib.add_member(Member("S001", "L", MemberType.STUDENT, "a@b.c"))
for i in "ABC": lib.add_book(Book(i, "t", "a", 1))
day = date(2026, 10, 1)
lib.borrow("S001", "A", day); lib.borrow("S001", "B", day)
error = raises(LoanLimitReached, lib.borrow, "S001", "C", day)
assert isinstance(error, LibraryError), "LoanLimitReached يجب أن يرث من LibraryError"'''),
            dict(name="الرفض لا يستهلك نسخة", code='''\
lib = Library(); lib.add_member(Member("S001", "L", MemberType.STUDENT, "a@b.c"))
c = Book("C", "t", "a", 1)
for b in (Book("A", "t", "a", 1), Book("B", "t", "a", 1), c): lib.add_book(b)
day = date(2026, 10, 1)
lib.borrow("S001", "A", day); lib.borrow("S001", "B", day)
raises(LoanLimitReached, lib.borrow, "S001", "C", day)
equal(c.available_copies, 1, "النسخ المتاحة بعد الرفض")'''),
            dict(name="المُرجعة لا تُحسب، والحد لكل عضو", code='''\
lib = Library()
for m in ("S001", "S002"): lib.add_member(Member(m, "L", MemberType.STUDENT, "a@b.c"))
for i in "ABCD": lib.add_book(Book(i, "t", "a", 2))
day = date(2026, 10, 1)
first = lib.borrow("S001", "A", day); lib.borrow("S001", "B", day)
lib.borrow("S002", "A", day)
first.returned_on = day
lib.borrow("S001", "C", day)
raises(LoanLimitReached, lib.borrow, "S001", "D", day)'''),
            dict(name="AlreadyBorrowed لها الأولوية", code='''\
lib = Library(); lib.add_member(Member("S001", "L", MemberType.STUDENT, "a@b.c"))
for i in "AB": lib.add_book(Book(i, "t", "a", 2))
day = date(2026, 10, 1)
lib.borrow("S001", "A", day); lib.borrow("S001", "B", day)
raises(AlreadyBorrowed, lib.borrow, "S001", "A", day)'''),
        ],
    ),
    # ------------------------------------------------------------------ 9
    dict(
        id="wr-09", title="نسخ لا تُعدَّل من الخارج", kind="تغيير سلوك", level=2,
        topics=["encapsulation"], prelude="",
        prompt=["يقول جدول المحاضرة إن `Book.available_copies` لا تُعدّل من الخارج، لكن الحقل في الكود عام. أعد كتابة `Book` كصنف عادي يحقق هذا الوعد."],
        requirements=[
            "المُنشئ `Book(isbn, total_copies)` يرفض `total_copies` أصغر من 1 برفع `ValueError`.",
            "`available_copies` تُقرأ فقط، ومحاولة الكتابة عليها ترفع `AttributeError`.",
            "`borrow_copy()` تنقص نسخة، وترفع `ValueError` إذا لم تبق نسخ.",
            "`return_copy()` تعيد نسخة، وترفع `ValueError` إذا كانت كل النسخ موجودة.",
        ],
        starter='''\
class Book:
    def __init__(self, isbn: str, total_copies: int) -> None:
        self.isbn = isbn
        self.total_copies = total_copies
        self.available_copies = total_copies

    def borrow_copy(self) -> None:
        self.available_copies -= 1

    def return_copy(self) -> None:
        self.available_copies += 1
''',
        solution='''\
class Book:
    def __init__(self, isbn: str, total_copies: int) -> None:
        if total_copies < 1:
            raise ValueError("total_copies must be at least 1")
        self.isbn = isbn
        self.total_copies = total_copies
        self._available = total_copies

    @property
    def available_copies(self) -> int:
        return self._available

    def borrow_copy(self) -> None:
        if self._available == 0:
            raise ValueError("no available copy")
        self._available -= 1

    def return_copy(self) -> None:
        if self._available >= self.total_copies:
            raise ValueError("all copies are already in the library")
        self._available += 1
''',
        alternatives=['''\
class Book:
    def __init__(self, isbn, total_copies):
        if total_copies <= 0:
            raise ValueError("bad total")
        self.isbn = isbn
        self.total_copies = total_copies
        self.__borrowed = 0

    @property
    def available_copies(self):
        return self.total_copies - self.__borrowed

    def borrow_copy(self):
        if self.available_copies < 1:
            raise ValueError("none left")
        self.__borrowed += 1

    def return_copy(self):
        if not self.__borrowed:
            raise ValueError("nothing to return")
        self.__borrowed -= 1
'''],
        explain=[
            "`@property` دون setter تجعل القراءة ممكنة والكتابة ترفع `AttributeError`، والقيمة الحقيقية في حقل داخلي.",
            "داخل الصنف نعدّل `self._available`. كتابة `self.available_copies -= 1` بعد إضافة الخاصية تفشل حتى من داخل الصنف، وهذا أكثر خطأ يقع فيه الطلاب هنا.",
            "كل تغيير يمر الآن عبر دالتين تحميان القاعدة `0 <= available <= total`.",
        ],
        rubric=["حقل داخلي + `@property`", "الفحص في `borrow_copy` و `return_copy` قبل التعديل", "التحقق في المُنشئ", "التعديل على الحقل الداخلي لا الخاصية"],
        tests=[
            dict(name="القراءة تعمل والكتابة ممنوعة", code='b = Book("I", 2)\nequal(b.available_copies, 2, "available_copies")\nraises(AttributeError, setattr, b, "available_copies", 99)\nequal(b.available_copies, 2, "بعد محاولة الكتابة")'),
            dict(name="الاستعارة والإرجاع يغيّران العدد", code='b = Book("I", 2)\nb.borrow_copy(); equal(b.available_copies, 1, "بعد الاستعارة")\nb.return_copy(); equal(b.available_copies, 2, "بعد الإرجاع")'),
            dict(name="لا استعارة عند نفاد النسخ", code='b = Book("I", 1); b.borrow_copy()\nraises(ValueError, b.borrow_copy)\nequal(b.available_copies, 0, "العدد بعد الرفض")'),
            dict(name="لا إرجاع فوق العدد الكلي", code='b = Book("I", 1)\nraises(ValueError, b.return_copy)\nequal(b.available_copies, 1, "العدد بعد الرفض")'),
            dict(name="المُنشئ يرفض العدد غير الصالح", code='raises(ValueError, Book, "I", 0)\nraises(ValueError, Book, "I", -2)'),
        ],
    ),
    # ------------------------------------------------------------------ 10
    dict(
        id="wr-10", title="كتاب داخل مجموعة", kind="إضافة دالة", level=3,
        topics=["dataclass"], prelude="",
        prompt=["من «مهمة 5» في المحاضرة: اجعل `Book` قابلاً للاستخدام في `set` بمقارنة `isbn` فقط، مع بقاء عدد النسخ قابلاً للتغيير."],
        requirements=["كتابان لهما `isbn` نفسه متساويان مهما اختلفت بقية الحقول.", "الكتاب يبقى موجوداً في المجموعة بعد تغيّر `available_copies`.", "المقارنة مع كائن ليس `Book` تعطي `False` دون استثناء."],
        starter='''\
from dataclasses import dataclass


@dataclass
class Book:
    isbn: str
    title: str
    available_copies: int
''',
        solution='''\
from dataclasses import dataclass


@dataclass(eq=False)
class Book:
    isbn: str
    title: str
    available_copies: int

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Book):
            return NotImplemented
        return self.isbn == other.isbn

    def __hash__(self) -> int:
        return hash(self.isbn)
''',
        alternatives=['''\
from dataclasses import dataclass, field

@dataclass(unsafe_hash=True)
class Book:
    isbn: str
    title: str = field(compare=False)
    available_copies: int = field(compare=False)
''', '''\
class Book:
    def __init__(self, isbn, title, available_copies):
        self.isbn, self.title, self.available_copies = isbn, title, available_copies
    def __eq__(self, other):
        return isinstance(other, Book) and self.isbn == other.isbn
    def __hash__(self):
        return hash(self.isbn)
'''],
        explain=[
            "القاعدة: إذا كان `a == b` فيجب أن يكون `hash(a) == hash(b)`. لذلك يعتمد الاثنان على الحقل نفسه.",
            "`@dataclass` العادية تجعل الكائن غير قابل للتجزئة، و `frozen=True` تحل ذلك لكنها تمنع تعديل عدد النسخ.",
            "الخطر الذي تسأل عنه المحاضرة: لو دخل `available_copies` في التجزئة ثم تغيّر، لبحثت المجموعة في مكان خاطئ وقالت إن الكتاب غير موجود. والخطر نفسه يبقى إذا غيّر أحدهم `isbn` بعد الإضافة، فعامله كحقل ثابت.",
            "`NotImplemented` تطلب من Python تجربة الطرف الآخر، ثم تعود النتيجة `False`.",
        ],
        rubric=["`__eq__` بـ `isbn` فقط", "`__hash__` بالحقل نفسه", "فحص نوع الطرف الآخر", "بقاء الكائن قابلاً للتغيير"],
        tests=[
            dict(name="المجموعة تعتبر ISBN نفسه كتاباً واحداً", code='equal(len({Book("I", "A", 1), Book("I", "B", 5)}), 1, "حجم المجموعة")\nequal(len({Book("I", "A", 1), Book("J", "A", 1)}), 2, "كتابان مختلفان")'),
            dict(name="المساواة بـ ISBN فقط", code='equal(Book("I", "A", 1) == Book("I", "B", 9), True, "ISBN نفسه")\nequal(Book("I", "A", 1) == Book("J", "A", 1), False, "ISBN مختلف")'),
            dict(name="يبقى موجوداً بعد تغيير النسخ", code='b = Book("I", "A", 1); s = {b}\nb.available_copies = 0\nassert b in s, "الكتاب ضاع من المجموعة بعد تغيير available_copies"'),
            dict(name="المقارنة مع نوع آخر", code='equal(Book("I", "A", 1) == "I", False, "المقارنة مع نص")'),
        ],
    ),
    # ------------------------------------------------------------------ 11
    dict(
        id="wr-11", title="سياسات الغرامة بدل if/elif", kind="تغيير سلوك", level=3,
        topics=["abstraction", "polymorphism"], prelude="",
        prompt=["من «مهمة 3» في المحاضرة: استبدل الشرط بتعدد الأشكال. اكتب الصنف المجرد `FinePolicy` وصنفين له، ثم عدّل `total_fine` لتستقبل السياسة نفسها."],
        requirements=[
            "`FinePolicy` صنف مجرد فيه الدالة المجردة `fine(days)`.",
            "`StudentPolicy`: نصف وحدة عن كل يوم.",
            "`TeacherPolicy`: أول 3 أيام مجانية، ثم ربع وحدة عن كل يوم بعدها.",
            "`total_fine(policy, days_list)` تجمع الغرامات دون أي `if` عن نوع السياسة.",
        ],
        starter='''\
from abc import ABC, abstractmethod


def total_fine(member_type, days_list):
    total = 0
    for days in days_list:
        if member_type == "student":
            total += days * 0.5
        elif member_type == "teacher":
            total += max(days - 3, 0) * 0.25
    return total
''',
        solution='''\
from abc import ABC, abstractmethod


class FinePolicy(ABC):
    @abstractmethod
    def fine(self, days: int) -> float:
        """Return the fine for the given number of late days."""


class StudentPolicy(FinePolicy):
    def fine(self, days: int) -> float:
        return days * 0.5


class TeacherPolicy(FinePolicy):
    def fine(self, days: int) -> float:
        return max(days - 3, 0) * 0.25


def total_fine(policy: FinePolicy, days_list: list[int]) -> float:
    return sum(policy.fine(days) for days in days_list)
''',
        alternatives=['''\
from abc import ABC, abstractmethod

class FinePolicy(ABC):
    @abstractmethod
    def fine(self, days):
        raise NotImplementedError

class StudentPolicy(FinePolicy):
    def fine(self, days):
        return days / 2

class TeacherPolicy(FinePolicy):
    def fine(self, days):
        if days <= 3:
            return 0
        return (days - 3) / 4

def total_fine(policy, days_list):
    total = 0
    for days in days_list:
        total += policy.fine(days)
    return total
'''],
        explain=[
            "كل فرع من `if/elif` تحوّل إلى صنف مستقل، والعميل `total_fine` صار يعرف العقد فقط.",
            "إضافة نوع عضو جديد تصبح صنفاً جديداً دون فتح `total_fine`. في النسخة القديمة كان النوع المجهول يمر بصمت ويعطي صفراً.",
            "جواب سؤال المحاضرة «أيهما أسهل في الاختبار؟»: السياسات، لأن كل صنف يُختبر وحده دون تجهيز بقية الحالات.",
        ],
        rubric=["`FinePolicy` ترث `ABC` ودالتها مجردة", "كل سياسة في صنفها", "حساب الأيام المجانية دون قيم سالبة", "`total_fine` خالية من فحص النوع"],
        tests=[
            dict(name="FinePolicy مجردة", code="raises(TypeError, FinePolicy)"),
            dict(name="سياسة الطالب", code='equal(StudentPolicy().fine(5), 2.5, "5 أيام")\nequal(StudentPolicy().fine(0), 0, "دون تأخير")\nassert isinstance(StudentPolicy(), FinePolicy), "StudentPolicy يجب أن ترث من FinePolicy"'),
            dict(name="سياسة المدرّس", code='equal(TeacherPolicy().fine(2), 0, "يومان")\nequal(TeacherPolicy().fine(3), 0, "3 أيام")\nequal(TeacherPolicy().fine(7), 1.0, "7 أيام")'),
            dict(name="total_fine مع سياسة جديدة لم تعرفها", code='''\
class Flat(FinePolicy):
    def fine(self, days): return 1
equal(total_fine(Flat(), [1, 9, 4]), 3, "سياسة ثابتة")
equal(total_fine(StudentPolicy(), [2, 4]), 3.0, "سياسة الطالب")'''),
        ],
    ),
    # ------------------------------------------------------------------ 12
    dict(
        id="wr-12", title="قائمة انتظار للكتاب", kind="إضافة دالة", level=3,
        topics=["exceptions", "relations"], prelude="library",
        prompt=["من «مهمة 2» في المحاضرة، بصيغة مختصرة. أضف الحجز إلى المكتبة عبر الصنف الابن `ReservingLibrary`."],
        requirements=[
            "`reserve(member_id, isbn)` تضيف العضو إلى نهاية انتظار الكتاب، وترفع `ValueError` إذا كان الكتاب متاحاً الآن أو كان العضو في الانتظار أصلاً.",
            "`return_book` تنفّذ الإرجاع العادي، ثم إذا كان هناك منتظرون تنقل **أولهم** من الانتظار إلى القائمة `self.notified`.",
            "`return_book` ما زالت تعيد كائن `Loan`.",
            "لكل كتاب قائمة انتظار مستقلة.",
        ],
        starter='''\
class ReservingLibrary(Library):
    def __init__(self) -> None:
        super().__init__()
        self._waiting: dict[str, list[str]] = {}
        self.notified: list[str] = []

    def reserve(self, member_id: str, isbn: str) -> None:
        # اكتب جسم الدالة
        pass

    def return_book(self, member_id: str, isbn: str, today: date | None = None) -> Loan:
        # أضف إبلاغ أول منتظر
        return super().return_book(member_id, isbn, today)
''',
        solution='''\
class ReservingLibrary(Library):
    def __init__(self) -> None:
        super().__init__()
        self._waiting: dict[str, list[str]] = {}
        self.notified: list[str] = []

    def reserve(self, member_id: str, isbn: str) -> None:
        if self._books[isbn].is_available:
            raise ValueError("book is available, borrow it directly")
        queue = self._waiting.setdefault(isbn, [])
        if member_id in queue:
            raise ValueError("member is already waiting")
        queue.append(member_id)

    def return_book(self, member_id: str, isbn: str, today: date | None = None) -> Loan:
        loan = super().return_book(member_id, isbn, today)
        queue = self._waiting.get(isbn, [])
        if queue:
            self.notified.append(queue.pop(0))
        return loan
''',
        alternatives=['''\
from collections import defaultdict, deque

class ReservingLibrary(Library):
    def __init__(self):
        super().__init__()
        self._waiting = defaultdict(deque)
        self.notified = []

    def reserve(self, member_id, isbn):
        if self.book(isbn).available_copies > 0 or member_id in self._waiting[isbn]:
            raise ValueError("cannot reserve")
        self._waiting[isbn].append(member_id)

    def return_book(self, member_id, isbn, today=None):
        result = super().return_book(member_id, isbn, today)
        if self._waiting[isbn]:
            self.notified.append(self._waiting[isbn].popleft())
        return result
'''],
        explain=[
            "`super().return_book(...)` أولاً: إذا لم توجد إعارة يُرفع `LoanNotFound` ولا يُبلَّغ أحد خطأً.",
            "`pop(0)` تأخذ الأول وتحذفه من الانتظار. `pop()` دون معامل تأخذ الأخير، فتنقلب العدالة.",
            "نحفظ الناتج في `loan` ونعيده في النهاية. نسيان `return loan` يجعل الدالة تعيد `None` ويكسر عقد الأب.",
            "`setdefault` تنشئ القائمة عند أول حجز فقط، وتعيد الموجودة في المرات التالية.",
        ],
        rubric=["فحص توفر الكتاب وتكرار الحجز", "استدعاء `super()` قبل الإبلاغ", "أخذ أول منتظر وحذفه", "إعادة `Loan`"],
        tests=[
            dict(name="حجز ثم إبلاغ بالترتيب", code=LIB_SETUP.replace("Library()", "ReservingLibrary()").replace('members=("S001", "S002")', 'members=("S001", "S002", "S003")') + '''\
lib = make(); lib.borrow("S001", "ISBN-1", D(1))
lib.reserve("S002", "ISBN-1"); lib.reserve("S003", "ISBN-1")
equal(lib.notified, [], "قبل الإرجاع")
lib.return_book("S001", "ISBN-1", D(2)); equal(lib.notified, ["S002"], "بعد الإرجاع الأول")
lib.borrow("S002", "ISBN-1", D(3)); lib.return_book("S002", "ISBN-1", D(4))
equal(lib.notified, ["S002", "S003"], "بعد الإرجاع الثاني")'''),
            dict(name="يرفض حجز كتاب متاح أو حجزاً مكرراً", code=LIB_SETUP.replace("Library()", "ReservingLibrary()") + '''\
lib = make(); raises(ValueError, lib.reserve, "S002", "ISBN-1")
lib.borrow("S001", "ISBN-1", D(1)); lib.reserve("S002", "ISBN-1")
raises(ValueError, lib.reserve, "S002", "ISBN-1")'''),
            dict(name="الإرجاع دون منتظرين يعمل ويعيد Loan", code=LIB_SETUP.replace("Library()", "ReservingLibrary()") + '''\
lib = make(); loan = lib.borrow("S001", "ISBN-1", D(1))
assert lib.return_book("S001", "ISBN-1", D(2)) is loan, "return_book يجب أن تعيد كائن Loan نفسه"
equal(lib.notified, [], "notified")'''),
            dict(name="إرجاع كتاب غير معار لا يبلّغ أحداً", code=LIB_SETUP.replace("Library()", "ReservingLibrary()") + '''\
lib = make(); lib.borrow("S001", "ISBN-1", D(1))
raises(LoanNotFound, lib.return_book, "S002", "ISBN-1", D(2))
equal(lib.notified, [], "notified")'''),
            dict(name="انتظار كل كتاب مستقل", code=LIB_SETUP.replace("Library()", "ReservingLibrary()") + '''\
lib = make(); lib.add_book(Book("ISBN-2", "T", "A", 1))
lib.borrow("S001", "ISBN-1", D(1)); lib.borrow("S001", "ISBN-2", D(1))
lib.reserve("S002", "ISBN-1")
lib.return_book("S001", "ISBN-2", D(2)); equal(lib.notified, [], "إرجاع كتاب آخر")
lib.return_book("S001", "ISBN-1", D(2)); equal(lib.notified, ["S002"], "إرجاع الكتاب المحجوز")'''),
        ],
    ),
    # ------------------------------------------------------------------ 13
    dict(
        id="wr-13", title="اكتب اختباراً يكشف الخطأ", kind="كتابة اختبار", level=3,
        topics=["testing", "dates"], prelude="loan",
        prompt=[
            "اكتب صنف اختبار `LoanTest` يحمي سلوك `Loan`. لا يكفي أن ينجح اختبارك مع الكود الصحيح: سنشغّله أيضاً على نسخ معطوبة من `Loan` ويجب أن **يفشل** معها.",
        ],
        requirements=[
            "اختبار يثبت أن يوم الاستحقاق نفسه ليس تأخيراً.",
            "اختبار يثبت قيمة الغرامة بعد عدة أيام تأخير.",
            "اختبار يثبت أن الإعارة المُرجعة ليست متأخرة.",
            "استخدم تواريخ ثابتة، ولا تستدعِ `date.today()`.",
        ],
        starter='''\
import unittest


class LoanTest(unittest.TestCase):
    def setUp(self) -> None:
        self.loan = Loan("ISBN-1", "S001", date(2026, 10, 1), date(2026, 10, 15))

    def test_example(self) -> None:
        self.assertTrue(self.loan.is_active)

    # أضف اختباراتك هنا
''',
        solution='''\
import unittest


class LoanTest(unittest.TestCase):
    def setUp(self) -> None:
        self.loan = Loan("ISBN-1", "S001", date(2026, 10, 1), date(2026, 10, 15))

    def test_due_day_is_not_overdue(self) -> None:
        self.assertFalse(self.loan.is_overdue(date(2026, 10, 15)))
        self.assertTrue(self.loan.is_overdue(date(2026, 10, 16)))

    def test_fine_counts_late_days(self) -> None:
        self.assertEqual(self.loan.fine(0.5, date(2026, 10, 20)), 2.5)

    def test_returned_loan_is_not_overdue(self) -> None:
        self.loan.returned_on = date(2026, 10, 18)
        self.assertFalse(self.loan.is_overdue(date(2026, 10, 25)))
''',
        alternatives=['''\
import unittest

class LoanTest(unittest.TestCase):
    def new(self, returned=None):
        return Loan("X", "S", date(2026, 1, 1), date(2026, 1, 15), returned)

    def test_all(self):
        self.assertEqual(self.new().days_overdue(date(2026, 1, 15)), 0)
        self.assertIs(self.new().is_overdue(date(2026, 1, 15)), False)
        self.assertEqual(self.new().fine(1, date(2026, 1, 18)), 3)
        self.assertIs(self.new(date(2026, 1, 20)).is_overdue(date(2026, 2, 1)), False)
'''],
        explain=[
            "الاختبار المفيد يصيب **الحد** بين حالتين: 15 ليس تأخيراً و 16 تأخير. اختبار يوم 25 وحده لا يكشف استبدال `>` بـ `>=`.",
            "`setUp` تعمل قبل كل اختبار وتنشئ إعارة جديدة، فتعديل `returned_on` في اختبار لا يؤثر في غيره.",
            "أسماء الدوال يجب أن تبدأ بـ `test`، وإلا لن يشغّلها `unittest` وستظن أنها ناجحة.",
        ],
        rubric=["أسماء تبدأ بـ `test`", "اختبار القيمة الحدّية", "تواريخ ثابتة", "كل اختبار يفحص سلوكاً واضحاً"],
        tests=[
            dict(name="الاختبارات تنجح مع Loan الصحيح", code='''\
import unittest
def run():
    result = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromTestCase(LoanTest).run(result)
    return result
result = run()
assert result.testsRun > 0, "لا يوجد أي اختبار يبدأ اسمه بـ test"
assert result.wasSuccessful(), "أحد اختباراتك يفشل مع الكود الصحيح: " + (result.failures + result.errors)[0][1].strip().splitlines()[-1]'''),
            dict(name="تكشف استبدال > بـ >=", code='''\
import unittest
class Broken(Loan):
    def is_overdue(self, today=None):
        return self.is_active and today >= self.due_on
globals()["Loan"] = Broken
import sys; sys.modules["student"].Loan = Broken
result = unittest.TestResult()
unittest.defaultTestLoader.loadTestsFromTestCase(LoanTest).run(result)
assert not result.wasSuccessful(), "اختباراتك نجحت رغم أن النسخة المعطوبة تعتبر يوم الاستحقاق تأخيراً"'''),
            dict(name="تكشف العدّ من تاريخ الإعارة", code='''\
import unittest, sys
class Broken(Loan):
    def days_overdue(self, today=None):
        return (today - self.borrowed_on).days if self.is_overdue(today) else 0
sys.modules["student"].Loan = Broken
result = unittest.TestResult()
unittest.defaultTestLoader.loadTestsFromTestCase(LoanTest).run(result)
assert not result.wasSuccessful(), "اختباراتك نجحت رغم أن النسخة المعطوبة تحسب الغرامة من تاريخ الإعارة"'''),
            dict(name="تكشف تجاهل الإرجاع", code='''\
import unittest, sys
class Broken(Loan):
    def is_overdue(self, today=None):
        return today > self.due_on
sys.modules["student"].Loan = Broken
result = unittest.TestResult()
unittest.defaultTestLoader.loadTestsFromTestCase(LoanTest).run(result)
assert not result.wasSuccessful(), "اختباراتك نجحت رغم أن النسخة المعطوبة تتجاهل إرجاع الكتاب"'''),
        ],
    ),
]

# تلميحات متدرجة: من الفكرة إلى شكل السطر، دون كشف الحل كاملاً
HINTS = {
    "wr-01": ["ما الدالتان اللتان يطلبهما العقد `Shape`؟ يجب أن تكتبهما معاً.", "التحقق من الضلع مكانه `__post_init__`، كما في `Square`.", "لا تكتب `describe`: هي موروثة وتستدعي دالتيك."],
    "wr-02": ["ابدأ بالحالة الفارغة قبل أي مقارنة.", "`max` تقبل معاملاً اسمه `key` يحدد بماذا نقارن.", "بالحلقة: احتفظ بأفضل شكل، وقارن بـ `>` لا `>=`."],
    "wr-03": ["الكائن مجمّد، فلا يمكن تعديل `self.width`. ماذا يمكن أن تعيد بدل ذلك؟", "`return Rectangle(...)` بأبعاد جديدة، و `__post_init__` يرفض غير الموجب.", "`is_square` تُقرأ دون أقواس، فتحتاج `@property`."],
    "wr-04": ["اسم الصنف كنص: `type(shape).__name__`.", "أول ظهور للاسم يحتاج قيمة ابتدائية: `totals.get(name, 0)`."],
    "wr-05": ["خزّن `self.days_overdue(today)` في متغير، ولا تحسب التواريخ من جديد.", "«يومين أو أقل» تعني `<=`.", "السقف: `min(القيمة, self.MAX_FINE)`."],
    "wr-06": ["السؤالان مختلفان: هل هي متأخرة الآن؟ وكم يوماً تأخرت؟", "نهاية العدّ هي `returned_on` إن وُجدت، وإلا `today`.", "`max(..., 0)` تمنع الأيام السالبة."],
    "wr-07": ["اكتب كل الفحوص أولاً، والتعديل في آخر سطر.", "`is_active` خاصية بلا أقواس، و `is_overdue(today)` دالة.", "جمع الأيام إلى تاريخ يحتاج `timedelta(days=days)`."],
    "wr-08": ["كم إعارة نشطة لهذا العضو وحده؟ مرّ على `self._loans` وعدّها.", "نفحص قبل الإضافة، فالمقارنة `>=`.", "ضع الفحص بعد `AlreadyBorrowed` وقبل `borrow_copy()`."],
    "wr-09": ["خزّن القيمة في `self._available`، واعرضها بخاصية بلا setter.", "داخل الصنف عدّل `self._available` لا `self.available_copies`.", "افحص قبل التعديل في الدالتين."],
    "wr-10": ["تحتاج دالتين خاصتين: واحدة للمساواة وواحدة للتجزئة.", "`hash(self.isbn)` تكفي، بشرط أن تقارن `__eq__` بالحقل نفسه.", "إذا لم يكن الطرف الآخر `Book` فأعد `NotImplemented`."],
    "wr-11": ["`FinePolicy(ABC)` فيها دالة واحدة تحت `@abstractmethod`.", "كل فرع من الشرط القديم يصبح صنفاً.", "الأيام المجانية: `max(days - 3, 0)`."],
    "wr-12": ["قاموس من `isbn` إلى قائمة، و `__init__` تستدعي `super().__init__()` أولاً.", "في `return_book` نفّذ الإرجاع الأصلي أولاً واحفظ ناتجه.", "الأول في الانتظار: `pop(0)`."],
    "wr-13": ["ما اليوم الذي يفصل بين «ليس متأخراً» و «متأخر»؟ اختبره واختبر اليوم الذي بعده.", "أنشئ الإعارة في `setUp` بتواريخ ثابتة.", "اسم كل دالة يبدأ بـ `test`، وفيها `self.assert...`."],
}
for exercise in WRITING:
    exercise["hints"] = HINTS[exercise["id"]]
