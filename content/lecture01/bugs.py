"""أسئلة اكتشاف الأخطاء وتصحيحها.

  #!  في نهاية السطر: موضع الخطأ.
  #~  سطر آخر يُقبل كموضع صحيح (مثلاً سطر class عندما يكون الناقص هو المزخرف فوقه).

goal : ما يجب أن يفعله الكود (يظهر للطالب).
hint : العَرَض الذي يلاحظه من يشغّل الكود (يظهر عند الطلب في التدريب، ولا يظهر في الامتحان).
يتحقق tools/build.py أن الكود المعطوب يفشل في الاختبارات فعلاً وأن المصحح يجتازها.
"""

from ..helpers import t

BUGS = [
    # ------------------------------------------------------------------ 1
    dict(
        id="bug-01", title="مثلث مساحته صفر", category="الشروط والقيم", level=1,
        topics=["dataclass"], prelude="",
        goal="يجب أن يرفض `Triangle` أي ثلاثة أضلاع لا تشكل مثلثاً.",
        hint="`Triangle(1, 2, 3)` يُنشأ بنجاح ومساحته `0.0`.",
        code='''\
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Triangle:
    a: float
    b: float
    c: float

    def __post_init__(self) -> None:
        if any(s <= 0 for s in (self.a, self.b, self.c)):
            raise ValueError("all sides must be positive")
        if self.a + self.b < self.c or self.a + self.c < self.b or self.b + self.c < self.a:  #!
            raise ValueError("the three sides cannot form a triangle")

    def perimeter(self) -> float:
        return self.a + self.b + self.c

    def area(self) -> float:
        s = self.perimeter() / 2
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))
''',
        fix=[("        if self.a + self.b < self.c or self.a + self.c < self.b or self.b + self.c < self.a:",
              "        if self.a + self.b <= self.c or self.a + self.c <= self.b or self.b + self.c <= self.a:")],
        explain=[
            "المتباينة تشترط أن يكون مجموع ضلعين **أكبر تماماً** من الثالث. عند المساواة تقع النقاط على خط واحد.",
            "نحن نكتب شرط **الرفض**، وهو عكس شرط القبول: نفي `>` هو `<=` وليس `<`.",
        ],
        rubric=["تحديد سطر شرط المتباينة", "تحويل `<` إلى `<=` في المقارنات الثلاث", "ذكر حالة المساواة كمثال كاشف"],
        tests=[
            dict(name="يرفض حالة المساواة بأي ترتيب", code="for sides in ((1, 2, 3), (3, 1, 2), (2, 3, 1)):\n    raises(ValueError, Triangle, *sides)"),
            dict(name="يرفض المثلث المستحيل", code="raises(ValueError, Triangle, 1, 2, 5)\nraises(ValueError, Triangle, 0, 2, 2)"),
            dict(name="يقبل المثلثات الصحيحة", code='equal(Triangle(3, 4, 5).area(), 6.0, "مساحة 3-4-5")\nTriangle(2, 2, 3); Triangle(5, 5, 5)'),
        ],
    ),
    # ------------------------------------------------------------------ 2
    dict(
        id="bug-02", title="كتاب بلا مُنشئ", category="البرمجة الكائنية", level=1,
        topics=["dataclass"], prelude="",
        goal="السطر `Book(\"ISBN-1\", 3)` يجب أن ينشئ كتاباً فيه 3 نسخ متاحة. هذا الخطأ موجود فعلاً في الملف المطبوع للمحاضرة.",
        hint="`TypeError: Book() takes no arguments`.",
        code='''\
from dataclasses import dataclass


class Book:  #!
    isbn: str  #~
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:  #~
        if self.total_copies < 1:
            raise ValueError("total_copies must be at least 1")
        if self.available_copies is None:
            self.available_copies = self.total_copies

    @property
    def is_available(self) -> bool:
        return self.available_copies > 0
''',
        fix=[("class Book:", "@dataclass\nclass Book:")],
        alternatives=['''\
class Book:
    def __init__(self, isbn, total_copies, available_copies=None):
        if total_copies < 1:
            raise ValueError("total_copies must be at least 1")
        self.isbn = isbn
        self.total_copies = total_copies
        self.available_copies = total_copies if available_copies is None else available_copies

    @property
    def is_available(self):
        return self.available_copies > 0
'''],
        explain=[
            "كتابة `isbn: str` داخل الصنف مجرد تلميح نوع، ولا تنشئ حقلاً ولا مُنشئاً. من يحوّلها إلى `__init__` هو `@dataclass`.",
            "`__post_init__` ليست دالة خاصة في Python عموماً. يستدعيها فقط الـ `__init__` الذي تولّده `@dataclass`، فبدونها لا يعمل أي تحقق.",
        ],
        rubric=["ملاحظة غياب `@dataclass`", "إضافته فوق الصنف أو كتابة `__init__` كامل", "تفسير أن التلميحات لا تنشئ مُنشئاً"],
        tests=[
            dict(name="إنشاء الكتاب يعمل", code='b = Book("ISBN-1", 3)\nequal((b.isbn, b.total_copies, b.available_copies), ("ISBN-1", 3, 3), "حقول الكتاب")'),
            dict(name="التحقق يعمل عند الإنشاء", code='raises(ValueError, Book, "ISBN-1", 0)'),
            dict(name="القيمة الممررة تُحترم", code='equal(Book("ISBN-1", 3, 0).is_available, False, "is_available عند 0")'),
        ],
    ),
    # ------------------------------------------------------------------ 3
    dict(
        id="bug-03", title="غرامة في يوم الاستحقاق", category="الشروط والقيم", level=1,
        topics=["dates"], prelude="",
        goal="الإعارة تُعد متأخرة إذا كانت نشطة وتجاوز اليوم تاريخ الاستحقاق.",
        hint="الإعارة المستحقة في 15 تظهر متأخرة في يوم 15 نفسه.",
        code='''\
from dataclasses import dataclass
from datetime import date


@dataclass
class Loan:
    due_on: date
    returned_on: date | None = None

    @property
    def is_active(self) -> bool:
        return self.returned_on is None

    def is_overdue(self, today: date) -> bool:
        return self.is_active and today >= self.due_on  #!

    def days_overdue(self, today: date) -> int:
        if not self.is_overdue(today):
            return 0
        return (today - self.due_on).days
''',
        fix=[("today >= self.due_on", "today > self.due_on")],
        explain=[
            "كلمة «تجاوز» تعني أكبر تماماً. المستعير يملك يوم الاستحقاق كاملاً.",
            "الخطأ خفي لأن `days_overdue` تعيد 0 في ذلك اليوم، فالغرامة تبدو صحيحة، لكن `overdue_loans` ستُظهر إعارة ليست متأخرة.",
        ],
        rubric=["تحديد سطر المقارنة", "استبدال `>=` بـ `>`", "ذكر أن الغرامة لا تكشف الخطأ"],
        tests=[
            dict(name="يوم الاستحقاق ليس تأخيراً", code='equal(Loan(date(2026, 10, 15)).is_overdue(date(2026, 10, 15)), False, "يوم 15")'),
            dict(name="اليوم التالي تأخير", code='loan = Loan(date(2026, 10, 15))\nequal(loan.is_overdue(date(2026, 10, 16)), True, "يوم 16")\nequal(loan.days_overdue(date(2026, 10, 20)), 5, "أيام التأخير")'),
            dict(name="المُرجعة ليست متأخرة", code='equal(Loan(date(2026, 10, 15), date(2026, 10, 18)).is_overdue(date(2026, 10, 25)), False, "بعد الإرجاع")'),
        ],
    ),
    # ------------------------------------------------------------------ 4
    dict(
        id="bug-04", title="نسخة ضائعة", category="ترتيب التعليمات", level=2,
        topics=["exceptions"], prelude="library_core",
        goal="إذا طلب العضو كتاباً لديه إعارة نشطة عليه، يجب رفع `AlreadyBorrowed` **دون** أي تغيير في عدد النسخ.",
        hint="كتاب من نسختين: بعد طلب العضو نفسه مرتين يصبح المتاح 0 مع إعارة واحدة فقط.",
        code='''\
class Library:
    LOAN_DAYS = 14

    def __init__(self) -> None:
        self._books: dict[str, Book] = {}
        self._loans: list[Loan] = []

    def add_book(self, book: Book) -> None:
        self._books[book.isbn] = book

    def borrow(self, member_id: str, isbn: str, today: date) -> Loan:
        book = self._books[isbn]
        book.borrow_copy()  #!
        if any(  #~
            loan.is_active and loan.member_id == member_id and loan.book_isbn == isbn
            for loan in self._loans
        ):
            raise AlreadyBorrowed(member_id, isbn)
        loan = Loan(isbn, member_id, today, today + timedelta(days=self.LOAN_DAYS))
        self._loans.append(loan)
        return loan
''',
        fix=[("        book.borrow_copy()\n", ""),
             ("            raise AlreadyBorrowed(member_id, isbn)\n", "            raise AlreadyBorrowed(member_id, isbn)\n        book.borrow_copy()\n")],
        explain=[
            "`borrow_copy()` تغيّر الحالة. إذا رُفع استثناء بعدها يبقى التغيير، لأن Python لا يتراجع عن التعليمات السابقة.",
            "عند وجود نسخة واحدة يظهر عَرَض آخر: يُرفع `BookUnavailable` بدل `AlreadyBorrowed`، وهذا هو سؤال الأتمتة رقم 6 معكوساً.",
            "القاعدة: كل الفحوص أولاً، ثم التعديلات.",
        ],
        rubric=["تحديد أن `borrow_copy` قبل الفحص", "نقلها إلى ما بعد فحص التكرار", "شرح أن الاستثناء لا يلغي التعديل السابق"],
        tests=[
            dict(name="الرفض لا يستهلك نسخة", code='''\
lib = Library(); b = Book("I", "t", "a", 2); lib.add_book(b)
day = date(2026, 10, 1); lib.borrow("S001", "I", day)
raises(AlreadyBorrowed, lib.borrow, "S001", "I", day)
equal(b.available_copies, 1, "النسخ المتاحة بعد الرفض")'''),
            dict(name="الاستثناء الصحيح مع نسخة واحدة", code='''\
lib = Library(); lib.add_book(Book("I", "t", "a", 1))
day = date(2026, 10, 1); lib.borrow("S001", "I", day)
raises(AlreadyBorrowed, lib.borrow, "S001", "I", day)'''),
            dict(name="الاستعارة العادية تنقص نسخة", code='''\
lib = Library(); b = Book("I", "t", "a", 2); lib.add_book(b)
loan = lib.borrow("S001", "I", date(2026, 10, 1))
equal(b.available_copies, 1, "المتاح"); equal(loan.due_on, date(2026, 10, 15), "due_on")'''),
            dict(name="عضو آخر دون نسخ يحصل على BookUnavailable", code='''\
lib = Library(); lib.add_book(Book("I", "t", "a", 1))
day = date(2026, 10, 1); lib.borrow("S001", "I", day)
raises(BookUnavailable, lib.borrow, "S002", "I", day)
equal(len(lib._loans), 1, "عدد الإعارات بعد الرفض")'''),
        ],
    ),
    # ------------------------------------------------------------------ 5
    dict(
        id="bug-05", title="عقد لا يُلزم أحداً", category="الوراثة والتجريد", level=2,
        topics=["abstraction"], prelude="",
        goal="يجب أن يستحيل إنشاء `Shape` مباشرة، أو إنشاء شكل لم ينفّذ `area`.",
        hint="`Shape()` يعمل دون اعتراض، و `Blob().area()` تعيد `None`.",
        code='''\
from abc import ABC, abstractmethod


class Shape:  #!
    @abstractmethod
    def area(self) -> float: ...

    def describe(self) -> str:
        return f"{type(self).__name__}: {self.area():.2f}"


class Square(Shape):
    def __init__(self, side: float) -> None:
        self.side = side

    def area(self) -> float:
        return self.side**2


class Blob(Shape):
    pass
''',
        fix=[("class Shape:", "class Shape(ABC):")],
        alternatives=['''\
from abc import ABCMeta, abstractmethod


class Shape(metaclass=ABCMeta):
    @abstractmethod
    def area(self) -> float: ...

    def describe(self) -> str:
        return f"{type(self).__name__}: {self.area():.2f}"


class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side**2


class Blob(Shape):
    pass
'''],
        explain=[
            "`@abstractmethod` وحدها تضع علامة على الدالة فقط. من يقرأ العلامة ويمنع الإنشاء هو `ABC` (تحديداً الـ metaclass الذي يأتي معه).",
            "الدليل موجود في السطر الأول: `ABC` مستوردة ولا تُستخدم.",
        ],
        rubric=["تحديد سطر `class Shape`", "إضافة `(ABC)`", "شرح أن المزخرف وحده لا يمنع الإنشاء"],
        tests=[
            dict(name="لا يمكن إنشاء Shape", code="raises(TypeError, Shape)"),
            dict(name="لا يمكن إنشاء شكل ناقص", code="raises(TypeError, Blob)"),
            dict(name="Square ما زال يعمل", code='equal(Square(3).describe(), "Square: 9.00", "describe")'),
        ],
    ),
    # ------------------------------------------------------------------ 6
    dict(
        id="bug-06", title="حرف واحد يكسر العقد", category="الوراثة والتجريد", level=1,
        topics=["abstraction"], prelude="shape_base",
        goal="يجب أن يعمل السطر `Hexagon(2).describe()` ويطبع المساحة والمحيط.",
        hint="`TypeError: Can't instantiate abstract class Hexagon`.",
        code='''\
import math


class Hexagon(Shape):
    def __init__(self, side: float) -> None:
        if side <= 0:
            raise ValueError("side must be positive")
        self.side = side

    def area(self) -> float:
        return 3 * math.sqrt(3) / 2 * self.side**2

    def perimiter(self) -> float:  #!
        return 6 * self.side
''',
        fix=[("def perimiter(self)", "def perimeter(self)")],
        explain=[
            "الاسم `perimiter` دالة جديدة لا علاقة لها بالعقد، فتبقى `perimeter` المجردة بلا تنفيذ ويُرفض الإنشاء.",
            "هذه فائدة `ABC`: الخطأ الإملائي ظهر فوراً عند الإنشاء. لو كان `Shape` صنفاً عادياً لبقي مخفياً حتى يستدعي أحد `perimeter()`.",
        ],
        rubric=["ملاحظة اختلاف الاسم عن العقد", "تصحيح الاسم إلى `perimeter`", "ربط الرسالة بالدالة المجردة غير المنفّذة"],
        tests=[
            dict(name="الإنشاء والوصف يعملان", code='equal(Hexagon(2).describe(), "Hexagon: area=10.39, perimeter=12.00", "describe")'),
            dict(name="المحيط صحيح", code='equal(Hexagon(3).perimeter(), 18, "المحيط")'),
            dict(name="التحقق ما زال موجوداً", code="raises(ValueError, Hexagon, 0)"),
        ],
    ),
    # ------------------------------------------------------------------ 7
    dict(
        id="bug-07", title="رسمان بذاكرة واحدة", category="البرمجة الكائنية", level=2,
        topics=["encapsulation", "relations"], prelude="shapes",
        goal="لكل كائن `Drawing` أشكاله الخاصة.",
        hint="رسم جديد فارغ يعرض مساحة أشكال أُضيفت إلى رسم آخر.",
        code='''\
class Drawing:
    _shapes: list[Shape] = []  #!

    def __init__(self, name: str) -> None:
        self.name = name  #~

    def add(self, shape: Shape) -> None:
        self._shapes.append(shape)

    @property
    def shapes(self) -> tuple[Shape, ...]:
        return tuple(self._shapes)

    def total_area(self) -> float:
        return sum(shape.area() for shape in self._shapes)
''',
        fix=[("    _shapes: list[Shape] = []\n\n", ""),
             ("        self.name = name\n", "        self.name = name\n        self._shapes: list[Shape] = []\n")],
        explain=[
            "المتغير المعرّف في جسم الصنف يُنشأ مرة واحدة ويشترك فيه كل الكائنات. القراءة `self._shapes` لا تجد حقلاً في الكائن فتصل إلى قائمة الصنف.",
            "`append` **تعدّل** القائمة المشتركة ولا تُسند حقلاً جديداً. لهذا لم تظهر المشكلة مع `LOAN_DAYS = 14`: الأعداد لا تُعدَّل في مكانها.",
        ],
        rubric=["تحديد القائمة على مستوى الصنف", "نقلها إلى `__init__` عبر `self`", "شرح المشاركة بين الكائنات"],
        tests=[
            dict(name="الرسمان مستقلان", code='a, b = Drawing("a"), Drawing("b")\na.add(Square(2))\nequal(len(b.shapes), 0, "عدد أشكال الرسم الثاني")\nequal(b.total_area(), 0, "مساحة الرسم الثاني")'),
            dict(name="الإضافة ما زالت تعمل", code='a = Drawing("a"); a.add(Square(2)); a.add(Square(3))\nequal(a.total_area(), 13, "المساحة")\nequal(a.name, "a", "الاسم")'),
            dict(name="رسم بعد رسم يبدأ فارغاً", code='Drawing("x").add(Square(1))\nequal(Drawing("y").shapes, (), "رسم جديد")'),
        ],
    ),
    # ------------------------------------------------------------------ 8
    dict(
        id="bug-08", title="إعارة نشطة إلى الأبد", category="البرمجة الكائنية", level=3,
        topics=["encapsulation"], prelude="",
        goal="`active_loans` تعيد الإعارات التي لم تُرجع فقط.",
        hint="لا يظهر أي استثناء، لكن الإعارات المُرجعة تبقى في القائمة.",
        code='''\
class Loan:
    def __init__(self, isbn: str) -> None:
        self.isbn = isbn
        self.returned = False

    def is_active(self) -> bool:  #!
        return not self.returned


class Library:
    def __init__(self) -> None:
        self._loans: list[Loan] = []

    def borrow(self, isbn: str) -> Loan:
        loan = Loan(isbn)
        self._loans.append(loan)
        return loan

    @property
    def active_loans(self) -> tuple[Loan, ...]:
        return tuple(loan for loan in self._loans if loan.is_active)  #!
''',
        fix=[("    def is_active(self) -> bool:", "    @property\n    def is_active(self) -> bool:")],
        alternatives=['''\
class Loan:
    def __init__(self, isbn):
        self.isbn = isbn
        self.returned = False

    def is_active(self):
        return not self.returned


class Library:
    def __init__(self):
        self._loans = []

    def borrow(self, isbn):
        loan = Loan(isbn)
        self._loans.append(loan)
        return loan

    @property
    def active_loans(self):
        return tuple(loan for loan in self._loans if loan.is_active())
'''],
        explain=[
            "`loan.is_active` دون أقواس ودون `@property` هو **كائن الدالة** نفسه، وأي دالة قيمتها المنطقية `True`. الشرط صحيح دائماً.",
            "هناك إصلاحان مقبولان: إضافة `@property` كما في المحاضرة، أو كتابة الأقواس عند الاستدعاء. لا تجمع بينهما: `loan.is_active()` مع الخاصية ترفع `TypeError` لأن `bool` لا يُستدعى.",
        ],
        rubric=["ملاحظة أن الدالة لم تُستدعَ", "إضافة `@property` أو الأقواس", "شرح أن كائن الدالة قيمته `True`"],
        tests=[
            dict(name="المُرجعة تختفي من القائمة", code='lib = Library(); a = lib.borrow("A"); b = lib.borrow("B")\na.returned = True\nequal([l.isbn for l in lib.active_loans], ["B"], "الإعارات النشطة")'),
            dict(name="النشطة تبقى", code='lib = Library(); lib.borrow("A"); lib.borrow("B")\nequal(len(lib.active_loans), 2, "العدد")'),
            dict(name="قائمة فارغة بعد إرجاع الجميع", code='lib = Library(); lib.borrow("A").returned = True\nequal(lib.active_loans, (), "بعد إرجاع الجميع")'),
        ],
    ),
    # ------------------------------------------------------------------ 9
    dict(
        id="bug-09", title="البحث يستسلم مبكراً", category="أخطاء منطقية", level=2,
        topics=["exceptions"], prelude="library_core",
        goal="`return_book` تبحث عن إعارة العضو للكتاب وتعيدها، وترفع `LoanNotFound` فقط إذا لم توجد.",
        hint="إرجاع أول إعارة في القائمة يعمل، وإرجاع أي إعارة أخرى يرفع `LoanNotFound`.",
        code='''\
class LoanDesk:
    def __init__(self) -> None:
        self.loans: list[Loan] = []

    def lend(self, member_id: str, isbn: str, today: date) -> Loan:
        loan = Loan(isbn, member_id, today, today + timedelta(days=14))
        self.loans.append(loan)
        return loan

    def return_book(self, member_id: str, isbn: str, today: date) -> Loan:
        for loan in self.loans:
            if loan.is_active and loan.member_id == member_id and loan.book_isbn == isbn:
                loan.returned_on = today
                return loan
            raise LoanNotFound(member_id, isbn)  #!
''',
        fix=[("            raise LoanNotFound(member_id, isbn)", "        raise LoanNotFound(member_id, isbn)")],
        explain=[
            "المسافة البادئة تضع `raise` داخل الحلقة، فتُنفَّذ بعد فحص العنصر الأول مباشرة. مكانها الصحيح بمحاذاة `for`: لا نحكم بعدم الوجود إلا بعد انتهاء البحث.",
            "أثر جانبي ثانٍ: مع قائمة فارغة لا تدخل الحلقة أصلاً، فتعيد الدالة `None` بصمت بدل رفع الاستثناء.",
        ],
        rubric=["تحديد سطر `raise`", "إخراجه من الحلقة", "ذكر حالة القائمة الفارغة"],
        tests=[
            dict(name="إرجاع إعارة ليست الأولى", code='desk = LoanDesk(); day = date(2026, 10, 1)\ndesk.lend("S001", "A", day); second = desk.lend("S002", "B", day)\nassert desk.return_book("S002", "B", day) is second, "لم تُعَد الإعارة الثانية"\nequal(second.returned_on, day, "returned_on")'),
            dict(name="قائمة فارغة ترفع LoanNotFound", code='raises(LoanNotFound, LoanDesk().return_book, "S001", "A", date(2026, 10, 1))'),
            dict(name="إرجاع الأولى وعدم وجود الإعارة", code='desk = LoanDesk(); day = date(2026, 10, 1)\nfirst = desk.lend("S001", "A", day)\nassert desk.return_book("S001", "A", day) is first\nraises(LoanNotFound, desk.return_book, "S001", "A", day)'),
        ],
    ),
    # ------------------------------------------------------------------ 10
    dict(
        id="bug-10", title="رسالة استثناء غريبة", category="الاستثناءات", level=2,
        topics=["exceptions"], prelude="",
        goal="`str(error)` يجب أن تعطي الجملة: `member S001 already has an active loan for ISBN-1`.",
        hint="الرسالة المطبوعة هي `('S001', 'ISBN-1')`.",
        code='''\
class LibraryError(Exception):
    """Base class for library domain errors."""


class AlreadyBorrowed(LibraryError):
    def __init__(self, member_id: str, isbn: str) -> None:
        self.member_id = member_id
        self.message = f"member {member_id} already has an active loan for {isbn}"  #!
''',
        fix=[('        self.message = f"member {member_id} already has an active loan for {isbn}"',
              '        super().__init__(f"member {member_id} already has an active loan for {isbn}")')],
        alternatives=['''\
class LibraryError(Exception):
    pass


class AlreadyBorrowed(LibraryError):
    def __init__(self, member_id, isbn):
        self.member_id = member_id
        self.message = f"member {member_id} already has an active loan for {isbn}"

    def __str__(self):
        return self.message
'''],
        explain=[
            "`str(error)` تقرأ ما وصل إلى `Exception` وليس حقلاً اسمه `message`. الطريق إليها هو `super().__init__(الرسالة)`.",
            "لماذا ظهرت المعاملات؟ لأن `BaseException` يحفظ المعاملات الأصلية في `args` عند إنشاء الكائن، قبل تنفيذ `__init__` الخاصة بنا.",
        ],
        rubric=["ملاحظة غياب `super().__init__`", "تمرير الرسالة إلى الأب", "شرح مصدر `str(error)`"],
        tests=[
            dict(name="الرسالة صحيحة", code='equal(str(AlreadyBorrowed("S001", "ISBN-1")), "member S001 already has an active loan for ISBN-1", "str(error)")'),
            dict(name="ما زال من عائلة LibraryError", code='''\
def fail(): raise AlreadyBorrowed("S001", "ISBN-1")
error = raises(LibraryError, fail)
equal(error.member_id, "S001", "member_id")'''),
        ],
    ),
    # ------------------------------------------------------------------ 11
    dict(
        id="bug-11", title="المعالج الذي لا يعمل", category="الاستثناءات", level=2,
        topics=["exceptions"], prelude="library",
        goal="`try_borrow` تعيد `\"already\"` عند تكرار الإعارة، و `\"unavailable\"` عند نفاد النسخ، و `\"library error\"` لأي خطأ مكتبة آخر.",
        hint="النتيجة دائماً `library error`.",
        code='''\
def try_borrow(library: Library, member_id: str, isbn: str, today: date) -> str:
    try:
        library.borrow(member_id, isbn, today)
        return "ok"
    except LibraryError:  #!
        return "library error"
    except AlreadyBorrowed:  #~
        return "already"
    except BookUnavailable:  #~
        return "unavailable"
''',
        fix=[('''\
    except LibraryError:
        return "library error"
    except AlreadyBorrowed:
        return "already"
    except BookUnavailable:
        return "unavailable"
''', '''\
    except AlreadyBorrowed:
        return "already"
    except BookUnavailable:
        return "unavailable"
    except LibraryError:
        return "library error"
''')],
        explain=[
            "Python يختار **أول** فرع مطابق وليس الأدق. `AlreadyBorrowed` هي نوع من `LibraryError`، فالفرع العام في الأعلى يلتقط كل شيء.",
            "لا يعطيك Python أي تحذير عن الفروع التي لا يمكن الوصول إليها، لذلك راجع الترتيب بنفسك: من الابن إلى الأب.",
        ],
        rubric=["تحديد الفرع العام في الأعلى", "نقله إلى النهاية", "شرح قاعدة أول تطابق"],
        tests=[
            dict(name="تكرار الإعارة يعيد already", code='''\
lib = Library(); lib.add_book(Book("I", "t", "a", 2))
lib.add_member(Member("S001", "L", MemberType.STUDENT, "a@b.c"))
day = date(2026, 10, 1)
equal(try_borrow(lib, "S001", "I", day), "ok", "المرة الأولى")
equal(try_borrow(lib, "S001", "I", day), "already", "المرة الثانية")'''),
            dict(name="نفاد النسخ يعيد unavailable", code='''\
lib = Library(); lib.add_book(Book("I", "t", "a", 1))
for m in ("S001", "S002"): lib.add_member(Member(m, "L", MemberType.STUDENT, "a@b.c"))
day = date(2026, 10, 1); try_borrow(lib, "S001", "I", day)
equal(try_borrow(lib, "S002", "I", day), "unavailable", "العضو الثاني")'''),
            dict(name="خطأ مكتبة آخر يعيد library error", code='''\
class Strange:
    def borrow(self, *args): raise LibraryError("other")
equal(try_borrow(Strange(), "S001", "I", date(2026, 10, 1)), "library error", "خطأ عام")'''),
            dict(name="ValueError لا يُبتلع", code='''\
raises(ValueError, try_borrow, Library(), "S001", "I", date(2026, 10, 1))'''),
        ],
    ),
    # ------------------------------------------------------------------ 12
    dict(
        id="bug-12", title="دائرة خارج الحساب", category="أخطاء منطقية", level=2,
        topics=["polymorphism"], prelude="shapes",
        goal="`total_area` تجمع مساحات كل الأشكال، بما فيها أشكال تُضاف مستقبلاً.",
        hint="رسم فيه دائرة فقط مساحته الكلية 0.",
        code='''\
class Drawing:
    def __init__(self, name: str) -> None:
        self.name = name
        self._shapes: list[Shape] = []

    def add(self, shape: Shape) -> None:
        self._shapes.append(shape)

    def total_area(self) -> float:
        total = 0
        for shape in self._shapes:
            if isinstance(shape, Square):  #!
                total += shape.side**2
            elif isinstance(shape, Rectangle):  #!
                total += shape.width * shape.height
        return total
''',
        fix=[('''\
            if isinstance(shape, Square):
                total += shape.side**2
            elif isinstance(shape, Rectangle):
                total += shape.width * shape.height
''', '''\
            total += shape.area()
''')],
        explain=[
            "الأشكال غير المذكورة في السلسلة تُتجاهل بصمت. إضافة فرع للدائرة تعالج العَرَض فقط، وستعود المشكلة مع `Triangle` و `Pentagon`.",
            "كل شكل يعرف كيف يحسب مساحته. مهمة `Drawing` أن يطلبها عبر العقد `shape.area()`، لا أن يعيد حسابها.",
        ],
        rubric=["تحديد فحص النوع كسبب", "الاستبدال بـ `shape.area()`", "تفسير لماذا إضافة فرع جديد ليست حلاً"],
        tests=[
            dict(name="الدائرة والمثلث يدخلان في المجموع", code='d = Drawing("t"); d.add(Circle(2)); d.add(Triangle(3, 4, 5))\nvalue = d.total_area()\nassert approx(value, 18.566370614), f"المتوقع 18.566 والناتج {value}"'),
            dict(name="شكل جديد غير معروف", code='''\
class Dot(Shape):
    def area(self): return 7
    def perimeter(self): return 0
d = Drawing("t"); d.add(Dot()); d.add(Square(1))
equal(d.total_area(), 8, "المساحة مع شكل جديد")'''),
            dict(name="المربع والمستطيل كما كانا", code='d = Drawing("t"); d.add(Square(4)); d.add(Rectangle(3, 5))\nequal(d.total_area(), 31, "المساحة")\nequal(Drawing("e").total_area(), 0, "رسم فارغ")'),
        ],
    ),
    # ------------------------------------------------------------------ 13
    dict(
        id="bug-13", title="ابن نسي أباه", category="الوراثة والتجريد", level=2,
        topics=["polymorphism"], prelude="shapes",
        goal="`LimitedDrawing` رسم يقبل عدداً محدوداً من الأشكال، ويستفيد من كل دوال `Drawing`. يجب أن يبقى صحيحاً حتى لو أضاف `Drawing` حقلاً جديداً في مُنشئه لاحقاً.",
        hint="`AttributeError: 'LimitedDrawing' object has no attribute '_shapes'`.",
        code='''\
class LimitedDrawing(Drawing):
    def __init__(self, name: str, limit: int) -> None:  #~
        self.name = name  #!
        self.limit = limit

    def add(self, shape: Shape) -> None:
        if len(self.shapes) >= self.limit:
            raise ValueError("drawing is full")
        super().add(shape)
''',
        fix=[("        self.name = name\n", "        super().__init__(name)\n")],
        explain=[
            "تعريف `__init__` في الابن **يستبدل** مُنشئ الأب ولا يضيف إليه. القائمة `_shapes` ينشئها `Drawing.__init__`، ولم يُستدعَ.",
            "إضافة `self._shapes = []` في الابن تُسكت الخطأ، لكنها تكرر تفاصيل الأب، وتنكسر إذا أضاف `Drawing` حقلاً جديداً. `super().__init__(name)` هو الحل الصحيح.",
        ],
        rubric=["ملاحظة غياب استدعاء مُنشئ الأب", "إضافة `super().__init__(name)`", "تفسير أن الابن يستبدل المُنشئ"],
        tests=[
            dict(name="الإضافة والحساب يعملان", code='d = LimitedDrawing("t", 2); d.add(Square(2)); d.add(Square(3))\nequal(d.total_area(), 13, "المساحة")\nequal(d.name, "t", "الاسم")'),
            dict(name="الحد يُحترم", code='d = LimitedDrawing("t", 1); d.add(Square(2))\nraises(ValueError, d.add, Square(3))\nequal(len(d.shapes), 1, "عدد الأشكال بعد الرفض")'),
            dict(name="يبقى صحيحاً إذا أضاف الأب حقلاً", code='''\
original = Drawing.__init__
def extended(self, name):
    original(self, name)
    self.color = "black"
Drawing.__init__ = extended
d = LimitedDrawing("t", 1)
assert getattr(d, "color", None) == "black", "حقل جديد في مُنشئ Drawing لم يصل إلى LimitedDrawing: لم يُستدعَ مُنشئ الأب"'''),
            dict(name="رسمان مستقلان", code='a, b = LimitedDrawing("a", 5), LimitedDrawing("b", 5)\na.add(Square(1))\nequal(len(b.shapes), 0, "أشكال الرسم الثاني")'),
        ],
    ),
    # ------------------------------------------------------------------ 14
    dict(
        id="bug-14", title="صفر يتحول إلى ثلاثة", category="الشروط والقيم", level=3,
        topics=["encapsulation", "dataclass"], prelude="",
        goal="إذا لم تُمرَّر `available_copies` تأخذ قيمة `total_copies`. وإذا مُررت تُستخدم كما هي.",
        hint="`Book(\"I\", 3, 0)` يعرض 3 نسخ متاحة.",
        code='''\
from dataclasses import dataclass


@dataclass
class Book:
    isbn: str
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:
        if self.total_copies < 1:
            raise ValueError("total_copies must be at least 1")
        self.available_copies = self.available_copies or self.total_copies  #!
        if not (0 <= self.available_copies <= self.total_copies):
            raise ValueError("available_copies is out of range")
''',
        fix=[("        self.available_copies = self.available_copies or self.total_copies",
              "        if self.available_copies is None:\n            self.available_copies = self.total_copies")],
        explain=[
            "`x or y` تعيد `y` كلما كانت `x` خاطئة منطقياً، والصفر كذلك. القيمة 0 هنا معلومة حقيقية: كل النسخ معارة.",
            "النمط `today = today or date.today()` في المحاضرة آمن لأن كائن `date` صحيح منطقياً دائماً. النمط نفسه مع الأعداد والنصوص والقوائم خطير.",
        ],
        rubric=["تحديد سطر `or`", "استخدام `is None`", "شرح أن 0 قيمة خاطئة منطقياً"],
        tests=[
            dict(name="الصفر يبقى صفراً", code='equal(Book("I", 3, 0).available_copies, 0, "available_copies")'),
            dict(name="القيمة الافتراضية هي العدد الكلي", code='equal(Book("I", 3).available_copies, 3, "دون تمرير")\nequal(Book("I", 3, 2).available_copies, 2, "مع تمرير 2")'),
            dict(name="القيم خارج المجال مرفوضة", code='raises(ValueError, Book, "I", 3, 4)\nraises(ValueError, Book, "I", 3, -1)\nraises(ValueError, Book, "I", 0)'),
        ],
    ),
]

BUGS.append(dict(
    id="bug-15", title="نقطتان مفقودتان", category="أخطاء الصياغة", level=1, topics=["dataclass"], prelude="",
    goal="يُحمَّل الملف، ويرفض العضو الذي بريده بلا `@`.",
    hint="اقرأ السطر الذي تشير إليه الرسالة من آخره.",
    code='''\
from dataclasses import dataclass


@dataclass(frozen=True)
class Member:
    member_id: str
    email: str

    def __post_init__(self) -> None:
        if "@" not in self.email  #!
            raise ValueError("invalid email")
''',
    fix=[('if "@" not in self.email\n', 'if "@" not in self.email:\n')],
    explain=["كل سطر يفتح كتلة (`if` و `for` و `def` و `class` و `try`) ينتهي بنقطتين.", "`SyntaxError` تعني أن الملف لم يبدأ أصلاً، فلن يُطبع أي سطر سابق. وفي أسئلة الورقة اذكر نوع الخطأ والسطر معاً."],
    rubric=["تحديد السطر", "إضافة النقطتين", "تسمية النوع `SyntaxError`"],
    tests=[
        t("العضو السليم", 'equal(Member("S001", "a@b.c").email, "a@b.c", "email")'),
        t("البريد الخاطئ", 'raises(ValueError, Member, "S001", "ab.c")'),
    ],
))

# مثال قصير لكل خطأ: يُعرض ناتجه قبل التصحيح وبعده
DAY = "day = date(2026, 10, 1)\n"
DEMOS = {
    "bug-01": ('try:\n    print(Triangle(1, 2, 3).area())\nexcept ValueError as error:\n    print(error)', "0.0"),
    "bug-02": ('print(Book("ISBN-1", 3).is_available)', "TypeError: Book() takes no arguments"),
    "bug-03": ('loan = Loan(date(2026, 10, 15))\nprint(loan.is_overdue(date(2026, 10, 15)))', "True"),
    "bug-04": ('library, book = Library(), Book("I", "t", "a", 2)\nlibrary.add_book(book)\n' + DAY + 'library.borrow("S001", "I", day)\ntry:\n    library.borrow("S001", "I", day)\nexcept AlreadyBorrowed:\n    print("refused,", book.available_copies, "left")', "refused, 0 left"),
    "bug-05": ('try:\n    print(Blob().area())\nexcept TypeError as error:\n    print("TypeError")', "None"),
    "bug-06": ('print(Hexagon(2).describe())', "TypeError"),
    "bug-07": ('a, b = Drawing("a"), Drawing("b")\na.add(Square(2))\nprint(len(b.shapes))', "1"),
    "bug-08": ('library = Library()\nlibrary.borrow("A").returned = True\nprint(len(library.active_loans))', "1"),
    "bug-09": ('desk = LoanDesk()\n' + DAY + 'desk.lend("S001", "A", day)\ndesk.lend("S002", "B", day)\nprint(desk.return_book("S002", "B", day).book_isbn)', "LoanNotFound"),
    "bug-10": ('print(AlreadyBorrowed("S001", "ISBN-1"))', "('S001', 'ISBN-1')"),
    "bug-11": ('library = Library()\nlibrary.add_book(Book("I", "t", "a", 2))\nlibrary.add_member(Member("S001", "L", MemberType.STUDENT, "a@b.c"))\n' + DAY + 'print(try_borrow(library, "S001", "I", day))\nprint(try_borrow(library, "S001", "I", day))', "ok\nlibrary error"),
    "bug-12": ('drawing = Drawing("t")\ndrawing.add(Circle(2))\nprint(round(drawing.total_area(), 2))', "0"),
    "bug-13": ('drawing = LimitedDrawing("t", 2)\ndrawing.add(Square(2))\nprint(drawing.total_area())', "AttributeError"),
    "bug-14": ('print(Book("I", 3, 0).available_copies)', "3"),
    "bug-15": ('print(Member("S001", "a@b.c").email)', "SyntaxError: expected ':'"),
}
for bug in BUGS:
    bug["demo"], bug["shows"] = DEMOS[bug["id"]]
