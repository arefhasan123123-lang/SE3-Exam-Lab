"""أسئلة استنتاج الخرج.

* لا يُكتب الخرج هنا أبداً: tools/build.py ينفّذ الكود بـ Python ويحفظ الناتج الفعلي.
* العلامة  #@x  في نهاية سطر تسمّي السطر، وتستخدمها خطوات الشرح بدل كتابة رقمه يدوياً.
* variants: قيم بديلة لـ <<name>>. الأولى تظهر في التدريب، والبقية لتنويع الامتحان.
  الحقل derive يحسب القيم المشتقة المستخدمة في الشرح.
* raises=True: البرنامج يتوقف باستثناء، ويكتب الطالب اسمه في السطر الأخير.
"""

OUTPUTS = [
    dict(
        id="out-01", title="ثلاثة أسطر من رسالة واحدة", level=1, topics=["polymorphism"],
        code='''\
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    def describe(self) -> str:
        return f"{type(self).__name__}: {self.area():.2f}"  #@d

class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2  #@s

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height  #@r

shapes = [Rectangle(<<w>>, <<h>>), Square(<<s>>)]
for shape in shapes:
    print(shape.describe())  #@p
print(sum(shape.area() for shape in shapes))  #@t
''',
        variants=[dict(w=2, h=3.5, s=3), dict(w=3, h=4, s=2), dict(w=4, h=2.5, s=5)],
        derive=lambda v: dict(
            ra=v["w"] * v["h"], sa=v["s"] ** 2, total=v["w"] * v["h"] + v["s"] ** 2,
            kind=("كل القيم أعداد صحيحة `int`، فالمجموع `int` ويُطبع دون فاصلة عشرية"
                  if isinstance(v["h"], int) else
                  "مساحة المستطيل `float`، وجمع `float` مع `int` ينتج `float`، لذلك تظهر `.0`"),
        ),
        steps=[
            dict(at=["p", "d"], prints=[0], text="العنصر الأول مستطيل. `describe` معرّفة في الأب، لكن `type(self)` هو النوع الفعلي للكائن `Rectangle`، و `self.area()` تصل إلى `area` الخاصة بالمستطيل: <<w>> × <<h>> = <<ra>>."),
            dict(at=["p", "s"], prints=[1], text="العنصر الثاني مربع، والرسالة نفسها تصل الآن إلى تنفيذ آخر: <<s>> مرفوعة للقوة 2 = <<sa>>. التنسيق `:.2f` يُظهر منزلتين دائماً."),
            dict(at=["t"], prints=[2], text="هنا لا يوجد `:.2f`، فيُطبع المجموع كما هو: <<ra>> + <<sa>> = <<total>>. <<kind>>."),
        ],
        trap="التنسيق `:.2f` يخص النص الذي تبنيه `describe` فقط. لا تنقله إلى سطر `print` الأخير.",
    ),
    dict(
        id="out-02", title="الحارس عند الباب", level=1, topics=["dataclass", "exceptions"],
        code='''\
from dataclasses import dataclass

@dataclass(frozen=True)
class Square:
    side: float

    def __post_init__(self) -> None:
        if self.side <= 0:  #@c
            raise ValueError("side must be positive")

    def area(self) -> float:
        return self.side ** 2  #@a

for side in (<<values>>):
    try:
        square = Square(side)  #@n
        print(square.area())  #@p
    except ValueError as error:
        print(f"{side}: {error}")  #@e
''',
        variants=[dict(values="3, 0, 1.5, -2"), dict(values="4, -1, 2.5, 0")],
        derive=lambda v: (lambda x: dict(a=x[0], b=x[1], c=x[2], d=x[3], a2=x[0] ** 2, c2=x[2] ** 2))(
            [eval(p) for p in v["values"].split(",")]),
        steps=[
            dict(at=["n", "a", "p"], prints=[0], text="القيمة <<a>> تجتاز الفحص. الناتج `int` لأن `int ** int` يعطي `int`، والتلميح `side: float` لا يحوّل النوع. لذلك يُطبع <<a2>> وليس <<a2>>.0."),
            dict(at=["c", "e"], prints=[1], text="القيمة <<b>> تحقق `<= 0`، فيُرفع الاستثناء **أثناء** إنشاء الكائن. سطر `print(square.area())` لا يُنفَّذ، وتُطبع الرسالة."),
            dict(at=["p"], prints=[2], text="القيمة <<c>> مقبولة، والناتج `float`: <<c2>>."),
            dict(at=["c", "e"], prints=[3], text="القيمة <<d>> مرفوضة أيضاً. الحلقة تستمر لأن الاستثناء عولج داخلها."),
        ],
        trap="بعد الإنشاء الفاشل يبقى المتغير `square` محتفظاً بالمربع السابق، لأن الإسناد لم يحدث. لو طُبع خارج `try` لظهرت مساحة قديمة.",
    ),
    dict(
        id="out-03", title="يوم الاستحقاق نفسه", level=1, topics=["dates"], prelude="loan",
        code='''\
loan = Loan("ISBN-1", "S001", date(2026, 10, 1), date(2026, 10, 15))  #@l
for day in (<<days>>):
    today = date(2026, 10, day)
    print(day, loan.is_overdue(today), loan.fine(<<rate>>, today))  #@p
''',
        variants=[dict(days="14, 15, 16, 19", rate=0.5), dict(days="10, 15, 17, 20", rate=1), dict(days="15, 16, 18, 25", rate=0.25)],
        derive=lambda v: (lambda d: dict(
            before="، ".join(str(x) for x in d if x <= 15), after="، ".join(str(x) for x in d if x > 15),
            calc="، ثم ".join(f"{x} - 15 = {x - 15} والغرامة {round((x - 15) * v['rate'], 2)}" for x in d if x > 15),
            zero=("السعر هنا `int`، و `0 * 1` ينتج `0` صحيحاً، و `round(0, 2)` تبقيه `0`" if isinstance(v["rate"], int)
                  else f"القيمة `0 * {v['rate']}` هي `0.0` من نوع `float`، فتُطبع `0.0` وليس `0`"),
        ))([int(x) for x in v["days"].split(",")]),
        steps=[
            dict(at=["l"], text="المعاملان الأخيران هما `borrowed_on` ثم `due_on`، أي الاستحقاق في 15 تشرين الأول، و `returned_on` تبقى `None` فالإعارة نشطة."),
            dict(at=["p"], prints="before", text="حتى يوم الاستحقاق (<<before>>): الشرط `today > self.due_on` يستخدم «أكبر تماماً»، فيوم الاستحقاق نفسه ليس تأخيراً. <<zero>>."),
            dict(at=["p"], prints="after", text="بعد الاستحقاق: <<calc>>."),
        ],
        prints_rules=lambda v: dict(
            before=[i for i, x in enumerate(v["days"].split(",")) if int(x) <= 15],
            after=[i for i, x in enumerate(v["days"].split(",")) if int(x) > 15]),
        trap="`>` مقابل `>=` من أكثر التعديلات الصغيرة احتمالاً في سؤال ورقي. اختبر دائماً القيمة الحدّية.",
    ),
    dict(
        id="out-04", title="شكل واحد في رسمين", level=2, topics=["relations"],
        code='''\
class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2

class Drawing:
    def __init__(self, name):
        self.name = name
        self._shapes = []

    def add(self, shape):
        self._shapes.append(shape)  #@add

    def total_area(self):
        return sum(shape.area() for shape in self._shapes)

logo = Square(<<a>>)
first = Drawing("first")
second = Drawing("second")
first.add(logo)
first.add(Square(<<b>>))
second.add(logo)
second.add(logo)  #@twice

print(first.total_area(), second.total_area())  #@p1
logo.side = <<c>>  #@change
print(first.total_area(), second.total_area())  #@p2
del first  #@del
print(second.total_area())  #@p3
''',
        variants=[dict(a=2, b=3, c=5), dict(a=3, b=1, c=4), dict(a=1, b=4, c=3)],
        derive=lambda v: dict(a2=v["a"] ** 2, b2=v["b"] ** 2, c2=v["c"] ** 2, f1=v["a"] ** 2 + v["b"] ** 2,
                              s1=2 * v["a"] ** 2, f2=v["c"] ** 2 + v["b"] ** 2, s2=2 * v["c"] ** 2),
        steps=[
            dict(at=["add", "twice"], text="`append` تخزّن **مرجعاً** إلى الكائن ولا تنسخه. القائمة لا تمنع التكرار، فالكائن `logo` موجود مرتين في `second`."),
            dict(at=["p1"], prints=[0], text="الرسم الأول: <<a2>> + <<b2>> = <<f1>>. الثاني: <<a2>> + <<a2>> = <<s1>>."),
            dict(at=["change", "p2"], prints=[1], text="تغيير `logo.side` يظهر في كل مكان يشير إلى الكائن نفسه: الأول <<c2>> + <<b2>> = <<f2>>، والثاني <<c2>> + <<c2>> = <<s2>>."),
            dict(at=["del", "p3"], prints=[2], text="`del first` يحذف الاسم `first`، والأشكال لا تتبع حياة الرسم، فيبقى `second` كما هو. هذا هو معنى التجميع في الكود."),
        ],
        trap="أصناف المحاضرة معرّفة بـ `frozen=True`، فسطر `logo.side = ...` كان سيرفع استثناء هناك. الصنف هنا عادي عمداً.",
    ),
    dict(
        id="out-05", title="متى يعترض الصنف المجرد؟", level=2, topics=["abstraction"],
        code='''\
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self): ...

    @abstractmethod
    def perimeter(self): ...

class Line(Shape):  #@line
    def __init__(self, length):
        print("init")  #@init
        self.length = length

    def perimeter(self):
        return self.length

print("classes ready")  #@ready
try:
    line = Line(5)  #@try
    print(line.perimeter())
except TypeError as error:
    print(type(error).__name__, "area" in str(error), "perimeter" in str(error))  #@err

class Segment(Line):
    def area(self):  #@seg
        return 0

segment = Segment(<<n>>)  #@make
print(segment.perimeter(), isinstance(segment, Shape))  #@last
''',
        variants=[dict(n=5), dict(n=8)],
        steps=[
            dict(at=["line", "ready"], prints=[0], text="تعريف صنف ناقص **ليس خطأ**. `Line` تُعرَّف بنجاح رغم أنها لا تنفّذ `area`."),
            dict(at=["try", "err"], prints=[1], text="الاعتراض يحدث عند محاولة إنشاء كائن. رسالة `TypeError` تذكر الدالة الناقصة `area` فقط، لأن `perimeter` نُفّذت."),
            dict(at=["init", "make"], prints=[2], text="كلمة `init` لم تُطبع في المحاولة الأولى لأن الرفض سبق استدعاء `__init__`. أما `Segment` فأكملت العقد، فيُنشأ الكائن ويعمل `__init__` الموروث."),
            dict(at=["last"], prints=[3], text="`perimeter` موروثة من `Line`، والكائن من نوع `Shape` عبر سلسلة الوراثة."),
        ],
        trap="طباعة `init` في المحاولة الأولى هي الخطأ الأشهر هنا. فحص الدوال المجردة يحدث في `__new__`، قبل `__init__`.",
    ),
    dict(
        id="out-06", title="أربع محاولات استعارة", level=2, topics=["exceptions"], prelude="library",
        code='''\
library = Library()
library.add_book(Book("ISBN-1", "Clean Code", "Robert C. Martin", <<copies>>))
library.add_member(Member("S001", "Lina", MemberType.STUDENT, "lina@example.com"))
library.add_member(Member("S002", "Omar", MemberType.TEACHER, "omar@example.com"))

def attempt(member_id, isbn):
    try:
        library.borrow(member_id, isbn, date(2026, 10, 1))
        print("ok")
    except LibraryError as error:
        print(type(error).__name__)  #@lib
    except ValueError as error:
        print(error)  #@val

attempt("S001", "ISBN-1")  #@a1
attempt("S001", "ISBN-1")  #@a2
attempt("S002", "ISBN-1")  #@a3
attempt("S009", "ISBN-7")  #@a4
print(library.book("ISBN-1").available_copies, len(library.active_loans))  #@end
''',
        variants=[dict(copies=1), dict(copies=2)],
        derive=lambda v: dict(
            second=("النسخ المتاحة صفر أيضاً، لكن" if v["copies"] == 1 else "ما زالت هناك نسخة متاحة، ومع ذلك"),
            third=("العضو S002 ليس لديه إعارة، فيجتاز فحص التكرار ويصل إلى `borrow_copy` التي ترفع `BookUnavailable`" if v["copies"] == 1
                   else "العضو S002 ليس لديه إعارة، وتوجد نسخة ثانية، فتنجح الاستعارة"),
            final=("نسخة واحدة أُعيرت، وإعارة نشطة واحدة" if v["copies"] == 1 else "أُعيرت النسختان، وهناك إعارتان نشطتان")),
        steps=[
            dict(at=["a1"], prints=[0], text="العضو والكتاب موجودان، ولا إعارة سابقة، وتوجد نسخة: تنجح العملية."),
            dict(at=["a2", "lib"], prints=[1], text="<<second>> فحص `any(...)` للإعارة النشطة يسبق `borrow_copy()`، فيُرفع `AlreadyBorrowed`."),
            dict(at=["a3"], prints=[2], text="<<third>>."),
            dict(at=["a4", "val"], prints=[3], text="العضو والكتاب كلاهما غير موجود، لكن فحص العضو أولاً. هذا `ValueError` لا يرث من `LibraryError`، فيلتقطه الفرع الثاني ويطبع الرسالة."),
            dict(at=["end"], prints=[4], text="المحاولات الفاشلة لم تغيّر شيئاً: <<final>>."),
        ],
        trap="عندما يتحقق أكثر من سبب للرفض، الإجابة هي أول فحص في ترتيب الكود، وليست السبب «الأقوى».",
    ),
    dict(
        id="out-07", title="من يلتقط الاستثناء أولاً؟", level=2, topics=["exceptions"],
        code='''\
class LibraryError(Exception):
    pass

class BookUnavailable(LibraryError):
    def __init__(self, isbn):
        super().__init__(f"no copy: {isbn}")

def borrow(copies):
    if copies < 0:
        raise ValueError("bad copies")
    if copies == 0:
        raise BookUnavailable("ISBN-1")
    return copies - 1

for copies in (<<order>>):
    try:
        left = borrow(copies)
    except LibraryError as error:
        print("library:", error)  #@base
    except BookUnavailable as error:
        print("unavailable:", error)  #@child
    except Exception as error:
        print("other:", type(error).__name__)  #@other
    else:
        print("left:", left)  #@else
    finally:
        print("done", copies)  #@fin
''',
        variants=[dict(order="1, 0, -1"), dict(order="0, -5, 3")],
        derive=lambda v: (lambda o: dict(ok=next(x for x in o if x > 0), left=next(x for x in o if x > 0) - 1, neg=next(x for x in o if x < 0)))(
            [int(x) for x in v["order"].split(",")]),
        prints_rules=lambda v: (lambda o: dict(
            ok=[2 * next(i for i, x in enumerate(o) if x > 0), 2 * next(i for i, x in enumerate(o) if x > 0) + 1],
            zero=[2 * o.index(0), 2 * o.index(0) + 1],
            neg=[2 * next(i for i, x in enumerate(o) if x < 0), 2 * next(i for i, x in enumerate(o) if x < 0) + 1]))(
            [int(x) for x in v["order"].split(",")]),
        steps=[
            dict(at=["else", "fin"], prints="ok", text="عند القيمة <<ok>>: لا استثناء، فيعمل فرع `else` ويطبع <<left>>، ثم `finally`."),
            dict(at=["base", "fin"], prints="zero", text="عند القيمة 0: يُرفع `BookUnavailable`. يفحص Python فروع `except` من الأعلى، و `BookUnavailable` هو نوع من `LibraryError`، فيلتقطه الفرع الأول. الفرع المتخصص في السطر التالي لا يُنفَّذ أبداً."),
            dict(at=["other", "fin"], prints="neg", text="عند القيمة <<neg>>: `ValueError` ليس من عائلة `LibraryError`، فيصل إلى `except Exception`."),
        ],
        trap="ترتيب فروع `except` الصحيح: من الأكثر تحديداً إلى الأعم. و `finally` يُنفَّذ في الحالات الثلاث.",
    ),
    dict(
        id="out-08", title="صفر أم لا شيء؟", level=2, topics=["encapsulation", "dataclass"],
        code='''\
from dataclasses import dataclass

@dataclass
class Book:
    isbn: str
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:
        if self.available_copies is None:  #@none
            self.available_copies = self.total_copies
        if not (0 <= self.available_copies <= self.total_copies):  #@range
            raise ValueError("available_copies is out of range")

    @property
    def is_available(self) -> bool:
        return self.available_copies > 0  #@avail

for args in (<<cases>>):
    try:
        book = Book("ISBN-1", *args)  #@make
        print(book.available_copies, book.is_available)  #@p
    except ValueError as error:
        print(error)  #@e
''',
        variants=[dict(cases="(3,), (3, 0), (3, 4), (2, 2)"), dict(cases="(5, 0), (5,), (1, 2), (4, 1)")],
        derive=lambda v: (lambda c: dict(
            one=next(x for x in c if len(x) == 1)[0], over=next(x for x in c if len(x) == 2 and x[1] > x[0]),
            total0=next(x for x in c if len(x) == 2 and x[1] == 0)[0],
            last=c[-1], lastn=c[-1][-1]))(eval("[" + v["cases"] + "]")),
        prints_rules=lambda v: (lambda c: dict(
            one=[next(i for i, x in enumerate(c) if len(x) == 1)],
            zero=[next(i for i, x in enumerate(c) if len(x) == 2 and x[1] == 0)],
            over=[next(i for i, x in enumerate(c) if len(x) == 2 and x[1] > x[0])],
            last=[len(c) - 1]))(eval("[" + v["cases"] + "]")),
        steps=[
            dict(at=["make", "none"], prints="one", text="`Book(\"ISBN-1\", <<one>>)`: لم نمرر `available_copies` فبقيت `None`، وتُستبدل بالعدد الكلي <<one>>."),
            dict(at=["none", "avail"], prints="zero", text="مع القيمة 0: التعبير `0 is None` يساوي `False`، فيبقى الصفر كما هو. كتاب موجود لكن كل نسخه معارة."),
            dict(at=["range", "e"], prints="over", text="مع `<<over>>`: عدد المتاح أكبر من الكلي، فتُرفض الحالة."),
            dict(at=["p"], prints="last", text="مع `<<last>>`: القيمة <<lastn>> ضمن المجال فتبقى كما مُرّرت."),
        ],
        trap="لو كُتب الشرط `if not self.available_copies:` لتحوّل الصفر إلى العدد الكلي، لأن `0` قيمة «خاطئة» منطقياً مثل `None`.",
    ),
    dict(
        id="out-09", title="إطار بفتحة", level=2, topics=["polymorphism"],
        code='''\
class Shape:
    def area(self):
        raise NotImplementedError

    def describe(self):
        return f"{type(self).__name__}={self.area()}"  #@d

class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2

    def perimeter(self):
        return 4 * self.side  #@per

class Frame(Square):
    def __init__(self, side, hole):
        super().__init__(side)
        self.hole = hole

    def area(self):
        return super().area() - self.hole ** 2  #@a

frame = Frame(<<s>>, <<h>>)
square = Square(<<s>>)
print(frame.describe(), square.describe())  #@p1
print(frame.perimeter(), isinstance(frame, Square), type(frame) is Square)  #@p2
frame.side = <<n>>
print(frame.area())  #@p3
''',
        variants=[dict(s=5, h=3, n=6), dict(s=4, h=1, n=3), dict(s=6, h=2, n=5)],
        derive=lambda v: dict(s2=v["s"] ** 2, h2=v["h"] ** 2, fa=v["s"] ** 2 - v["h"] ** 2, per=4 * v["s"], n2=v["n"] ** 2, na=v["n"] ** 2 - v["h"] ** 2),
        steps=[
            dict(at=["d", "a", "p1"], prints=[0], text="`describe` في `Shape` تستدعي `self.area()`، والبحث يبدأ من النوع الفعلي `Frame`. هناك `super().area()` تعطي <<s2>> ونطرح <<h2>> فينتج <<fa>>. المربع العادي يعطي <<s2>>."),
            dict(at=["per", "p2"], prints=[1], text="`perimeter` لم يُعَد تعريفها في `Frame` فتُورث كما هي: 4 × <<s>> = <<per>>. الكائن هو نوع من `Square` فـ `isinstance` صحيحة، لكن نوعه المباشر `Frame` فالمقارنة بـ `is` خاطئة."),
            dict(at=["p3"], prints=[2], text="المساحة تُحسب عند الاستدعاء ولا تُخزَّن: <<n2>> - <<h2>> = <<na>>."),
        ],
        trap="وجود الدالة في الأب لا يعني أنها تستدعي دوال الأب. `self` هو الكائن الفعلي دائماً.",
    ),
    dict(
        id="out-10", title="مدة إعارة لكل مكتبة", level=2, topics=["encapsulation", "dates"],
        code='''\
from datetime import date, timedelta

class Library:
    LOAN_DAYS = 14

    def due(self, start):
        return start + timedelta(days=self.LOAN_DAYS)  #@due

class ExamLibrary(Library):
    LOAN_DAYS = 3  #@sub

start = date(2026, 10, <<d>>)
normal, exam = Library(), ExamLibrary()
print(normal.due(start), exam.due(start))  #@p1

normal.LOAN_DAYS = 7  #@inst
print(normal.due(start), Library().due(start))  #@p2

Library.LOAN_DAYS = 10  #@cls
print(normal.due(start), Library().due(start), exam.due(start))  #@p3
''',
        variants=[dict(d=25), dict(d=20)],
        derive=lambda v: (lambda f: dict(d14=f(14), d3=f(3), d7=f(7), d10=f(10)))(
            lambda n: __import__("datetime").date(2026, 10, v["d"]) + __import__("datetime").timedelta(days=n)),
        steps=[
            dict(at=["due", "sub", "p1"], prints=[0], text="`self.LOAN_DAYS` تبحث في الكائن، ثم في صنفه، ثم في الأب. الكائن العادي يجد 14 فالتاريخ `<<d14>>`، و `ExamLibrary` تجد قيمتها الخاصة 3 فالتاريخ `<<d3>>`. تذكّر أن تشرين الأول 31 يوماً."),
            dict(at=["inst", "p2"], prints=[1], text="الإسناد عبر الكائن ينشئ قيمة **على هذا الكائن وحده** تحجب قيمة الصنف: `normal` يستخدم 7، وأي كائن جديد ما زال يستخدم 14."),
            dict(at=["cls", "p3"], prints=[2], text="الإسناد عبر الصنف يغيّر القيمة لكل من لا يملك قيمة أقرب: `normal` محجوب بـ 7، والكائن الجديد يأخذ 10، و `ExamLibrary` تحتفظ بـ 3."),
        ],
        trap="لو كُتبت الدالة بـ `Library.LOAN_DAYS` بدل `self.LOAN_DAYS` لما أثّر التخصيص في الصنف الابن.",
    ),
    dict(
        id="out-11", title="بعد إعادة الكتاب متأخراً", level=3, topics=["dates", "exceptions"], prelude="library",
        code='''\
library = Library()
library.add_book(Book("ISBN-1", "Clean Code", "Robert C. Martin", 1))
library.add_member(Member("S001", "Lina", MemberType.STUDENT, "lina@example.com"))

loan = library.borrow("S001", "ISBN-1", date(2026, 10, 1))
check = date(2026, 10, <<d>>)
print(loan.is_overdue(check), loan.fine(0.5, check))  #@p1

library.return_book("S001", "ISBN-1", check)  #@ret
print(loan.is_overdue(check), loan.fine(0.5, check))  #@p2

again = library.borrow("S001", "ISBN-1", check)  #@again
print(again.due_on, again is loan, len(library.active_loans))  #@p3
''',
        variants=[dict(d=20), dict(d=23)],
        derive=lambda v: dict(late=v["d"] - 15, fine=round((v["d"] - 15) * 0.5, 2),
                              due=__import__("datetime").date(2026, 10, v["d"]) + __import__("datetime").timedelta(days=14)),
        steps=[
            dict(at=["p1"], prints=[0], text="الاستحقاق 15 تشرين الأول، والتأخير <<late>> أيام، والغرامة <<late>> × 0.5 = <<fine>>."),
            dict(at=["ret", "p2"], prints=[1], text="`return_book` تضع `returned_on` في الكائن نفسه الذي يشير إليه `loan`. الإعارة لم تعد نشطة، فـ `is_overdue` خاطئة، و `days_overdue` تعيد 0، والغرامة `0.0`."),
            dict(at=["again", "p3"], prints=[2], text="الإعارة القديمة غير نشطة والنسخة عادت، فيُسمح باستعارة جديدة. الاستحقاق الجديد <<due>>، وهو كائن `Loan` مختلف، والنشط منهما واحد."),
        ],
        trap="الغرامة تختفي بعد الإرجاع. هذا سلوك كود المحاضرة كما هو، وهو قصور تجده مشروحاً في قسم الإعارة وتمرين «غرامة لا تختفي».",
    ),
    dict(
        id="out-12", title="لقطة أم نافذة؟", level=3, topics=["encapsulation", "relations"], prelude="shapes",
        code='''\
drawing = Drawing("demo")
drawing.add(Square(<<a>>))
before = drawing.shapes  #@before
drawing.add(Rectangle(2, <<b>>))
print(len(before), len(drawing.shapes))  #@p1

try:
    drawing.shapes.append(Circle(1))  #@app
except AttributeError:
    print("no append")

alias = drawing._shapes  #@alias
alias.append(Square(1))
print(len(drawing.shapes), drawing.total_area())  #@p2

try:
    drawing.shapes = ()  #@set
except AttributeError:
    print("no setter")
''',
        variants=[dict(a=2, b=3), dict(a=3, b=5)],
        derive=lambda v: dict(a2=v["a"] ** 2, r=2 * v["b"], total=v["a"] ** 2 + 2 * v["b"] + 1),
        steps=[
            dict(at=["before", "p1"], prints=[0], text="`shapes` تعيد `tuple(self._shapes)`، أي نسخة جديدة في كل قراءة. `before` لقطة من لحظة وجود شكل واحد، والقراءة الثانية ترى شكلين."),
            dict(at=["app"], prints=[1], text="الـ `tuple` لا تملك `append`، فيُرفع `AttributeError` ولا تتأثر القائمة الداخلية."),
            dict(at=["alias", "p2"], prints=[2], text="الشرطة السفلية في `_shapes` اتفاق بين المبرمجين وليست قفلاً. `alias` هي القائمة الداخلية نفسها، فالإضافة نجحت: <<a2>> + <<r>> + 1 = <<total>>."),
            dict(at=["set"], prints=[3], text="خاصية `@property` دون setter ترفض الإسناد وترفع `AttributeError`."),
        ],
        trap="`tuple` تحمي القائمة من الإضافة والحذف فقط. لو كانت الأشكال نفسها قابلة للتغيير لأمكن تعديلها من خلالها.",
    ),
    dict(
        id="out-13", title="مساواة وهوية وتجزئة", level=3, topics=["dataclass"],
        code='''\
from dataclasses import dataclass

@dataclass(frozen=True)
class Square:
    side: float

@dataclass
class Box:
    side: float

a, b = Square(<<s>>), Square(<<s>>.0)
print(a == b, a is b, len({a, b, Square(<<t>>)}))  #@p1
print(Box(<<s>>) == Box(<<s>>), Square(<<s>>) == Box(<<s>>))  #@p2

try:
    a.side = 9  #@set
except AttributeError as error:
    print(type(error).__name__, a.side)  #@p3

try:
    print(len({Box(<<s>>)}))  #@hash
except TypeError:
    print("unhashable")
''',
        variants=[dict(s=4, t=2), dict(s=3, t=5)],
        steps=[
            dict(at=["p1"], prints=[0], text="`@dataclass` تولّد `__eq__` تقارن القيم، و `<<s>> == <<s>>.0` صحيحة. الكائنان مختلفان في الذاكرة فـ `is` خاطئة. ولأن `frozen=True` تولّد `__hash__` من القيم، فالمجموعة ترى `a` و `b` عنصراً واحداً."),
            dict(at=["p2"], prints=[1], text="كائنا `Box` متساويان بالقيمة. أما `Square` مع `Box` فالمقارنة المولَّدة تشترط أن يكون الصنف نفسه، فالنتيجة `False` رغم تطابق القيمة."),
            dict(at=["set", "p3"], prints=[2], text="الكتابة في كائن مجمّد ترفع `FrozenInstanceError`، وهو صنف يرث من `AttributeError` فيلتقطه هذا الفرع. القيمة لم تتغير، ونوعها `int` كما مُرّرت."),
            dict(at=["hash"], prints=[3], text="`@dataclass` العادية قابلة للتغيير وتملك `__eq__`، فيضبط Python قيمة `__hash__` على `None`، ولا يمكن وضعها في `set`."),
        ],
        trap="هذا السؤال هو أساس التحدي الخامس في المحاضرة: لماذا لا يصلح `Book` كما هو داخل `set`؟",
    ),
    dict(
        id="out-14", title="ضيف بلا دعوة", level=3, topics=["abstraction", "polymorphism"], raises=True,
        code='''\
from typing import Protocol

class Shape(Protocol):
    def area(self) -> float: ...

class Square:  #@sq
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2

class Note:
    def __init__(self, text):
        self.text = text

def total_area(shapes: list[Shape]) -> float:  #@hint
    total = 0
    for shape in shapes:
        total += shape.area()  #@call
        print("so far", total)
    return total

items = [Square(<<a>>), Square(<<b>>)]
print(total_area(items))  #@p1
items.append(Note("hello"))  #@app
print("added", len(items))
print(total_area(items))  #@p2
''',
        variants=[dict(a=2, b=3), dict(a=1, b=5)],
        derive=lambda v: dict(a2=v["a"] ** 2, t=v["a"] ** 2 + v["b"] ** 2),
        steps=[
            dict(at=["sq", "p1"], prints=[0, 1, 2], text="`Square` لا ترث من `Shape`، ومع ذلك تعمل لأنها تقدّم `area()`. الـ `Protocol` يطابق بالبنية لا بالوراثة. المجموع <<a2>> ثم <<t>>، ثم تُطبع القيمة المعادة."),
            dict(at=["app"], prints=[3], text="إضافة `Note` تنجح: التلميح `list[Shape]` لا يُفحص وقت التشغيل، والقائمة تقبل أي كائن."),
            dict(at=["call", "p2"], prints=[4, 5], text="الاستدعاء الثاني يبدأ من جديد ويطبع السطرين نفسيهما قبل الوصول إلى العنصر الثالث."),
            dict(at=["call"], prints=[6], text="`Note` لا تملك `area`، فيُرفع `AttributeError` هنا وليس عند الإضافة. سطر `print` الخارجي لا يُنفَّذ، ويتوقف البرنامج."),
        ],
        trap="لو كان `Shape` صنفاً مجرداً يُفرض بالوراثة وفُحص النوع داخل `add` لظهر الخطأ مبكراً. المرونة هنا ثمنها اكتشاف متأخر.",
    ),
    dict(
        id="out-15", title="اختباران لا يتشاركان شيئاً", level=3, topics=["testing"],
        code='''\
import unittest

class LoansTest(unittest.TestCase):
    def setUp(self):
        self.loans = []
        print("setUp")  #@setup

    def test_second_loan(self):
        self.loans.append("ISBN-2")
        print("second", len(self.loans))  #@second

    def test_first_loans(self):
        self.loans += [<<items>>]
        print("first", len(self.loans))  #@first

    def check_nothing(self):  #@check
        print("check")

suite = unittest.defaultTestLoader.loadTestsFromTestCase(LoansTest)
result = unittest.TestResult()
suite.run(result)
print(result.testsRun, result.wasSuccessful())  #@end
''',
        variants=[dict(items='"A", "B"'), dict(items='"A", "B", "C"')],
        derive=lambda v: dict(n=len(v["items"].split(","))),
        steps=[
            dict(at=["setup", "first"], prints=[0, 1], text="الاختبارات تُرتَّب **أبجدياً بالاسم** وليس بترتيب كتابتها، و `test_first_loans` تسبق `test_second_loan`. قبلها تعمل `setUp` فتبدأ القائمة فارغة ثم تصبح <<n>>."),
            dict(at=["setup", "second"], prints=[2, 3], text="كل اختبار يعمل على كائن جديد وتُستدعى له `setUp` مجدداً، فالقائمة فارغة من جديد والناتج 1 وليس <<n>> + 1."),
            dict(at=["check", "end"], prints=[4], text="`check_nothing` لا تبدأ بـ `test` فلا تُجمَع. عدد الاختبارات 2 وكلاهما ناجح."),
        ],
        trap="هذا سبب ظهور نتائج الاختبارات في المحاضرة بترتيب أبجدي يختلف عن ترتيبها في الملف.",
    ),
    dict(
        id="out-16", title="ما الذي حدث قبل الفشل؟", level=3, topics=["exceptions", "encapsulation"], prelude="library_core", raises=True,
        code='''\
book = Book("ISBN-1", "Clean Code", "Robert C. Martin", <<total>>)
loans = []

def borrow(member_id):
    book.borrow_copy()  #@copy
    loans.append(member_id)  #@rec
    print(member_id, book.available_copies)

try:
    for number in range(1, <<last>>):
        borrow(f"S00{number}")  #@loop
except LibraryError as error:
    print(error)  #@msg
finally:
    print(len(loans), book.is_available)  #@fin

book.return_copy()  #@r1
print(book.available_copies)
book.available_copies = <<total>>  #@set
book.return_copy()  #@r2
print("end")
''',
        variants=[dict(total=2, last=5), dict(total=1, last=4)],
        derive=lambda v: dict(
            bad=v["total"] + 1,
            good=("توجد نسختان، فتنجح المحاولتان الأولى والثانية" if v["total"] == 2 else "توجد نسخة واحدة، فتنجح المحاولة الأولى فقط"),
            saved=("إعارتان فقط" if v["total"] == 2 else "إعارة واحدة فقط")),
        prints_rules=lambda v: dict(good=list(range(v["total"])), msg=[v["total"]], fin=[v["total"] + 1], ret=[v["total"] + 2], end=[v["total"] + 3]),
        steps=[
            dict(at=["loop", "copy", "rec"], prints="good", text="<<good>>، وينقص عدد النسخ مع كل نجاح."),
            dict(at=["copy", "msg"], prints="msg", text="المحاولة رقم <<bad>>: `borrow_copy` ترفع `BookUnavailable` **قبل** إضافة العضو إلى `loans`. الاستثناء يخرج من الحلقة كلها، فلا تُجرَّب بقية الأرقام."),
            dict(at=["fin"], prints="fin", text="`finally` تعمل دائماً: في القائمة <<saved>>، ولا نسخ متاحة."),
            dict(at=["r1"], prints="ret", text="إعادة نسخة واحدة ترفع المتاح إلى 1."),
            dict(at=["set", "r2"], prints="end", text="الإسناد المباشر يضع المتاح مساوياً للكلي دون أي اعتراض لأن الحقل عام. بعدها `return_copy` ترى أن كل النسخ موجودة فترفع `ValueError` غير معالج، ولا تُطبع `end`."),
        ],
        trap="ترتيب «أنقص النسخة ثم سجّل الإعارة» يضمن عدم تسجيل إعارة لكتاب غير متاح. لو عُكس السطران لبقيت إعارة وهمية.",
    ),
]
