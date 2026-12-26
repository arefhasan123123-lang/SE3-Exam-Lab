"""الشرح التفاعلي للمحاضرة الأولى.

كل كتلة قاموس فيه type. الأنواع المتاحة:
  p, h, list, table        : نص. التنسيق داخل النص: `كود` و **عريض**.
  analogy                  : تشبيه من الحياة + pairs تربط كل طرف بمقابله في الكود.
  code                     : كود يُنفَّذ أثناء البناء ويُعرض خرجه الحقيقي (run=False لمنع ذلك).
  trace                    : تتبّع سطراً بسطر. watch تعابير يحسبها البناء فعلياً لحظة الوصول للسطر.
  whatif                   : «ماذا لو عدّلنا؟» كل بند كود يُنفَّذ ويُعرض ناتجه الحقيقي.
  callout kind=trap|why|note|exam
  erratum                  : خطأ في الملف الأصلي: الأصل، ثم التصحيح، ثم السبب.
  check                    : سؤال سريع داخل الدرس.
  practice                 : روابط إلى أسئلة مرتبطة.
"""

from .common import LOAN_CLASS


def p(text): return dict(type="p", text=text)
def h(text): return dict(type="h", text=text)
def bullets(*items): return dict(type="list", items=list(items))
def callout(kind, text, title=None): return dict(type="callout", kind=kind, text=text, title=title)
def table(head, *rows, ltr=()): return dict(type="table", head=list(head), rows=[list(r) for r in rows], ltr=list(ltr))
def practice(*ids): return dict(type="practice", ids=list(ids))


STUDY = [
    # ================================================================== 1
    dict(
        id="map", title="خريطة المحاضرة: من يفعل ماذا؟", minutes=6, topics=["relations"],
        goal="أن تصف كل صنف في المحاضرة بجملة واحدة، وتعرف أين تبحث عندما يُعرض عليك كود.",
        blocks=[
            dict(type="analogy", title="مطعم مزدحم",
                 text="تطلب من النادل، والنادل يسلّم الورقة للمطبخ، والمحاسب يحسب الفاتورة. لا يدخل الزبون إلى المطبخ، ولا يحسب الطباخ الفاتورة. لو تغيّر الطباخ غداً فلن تلاحظ، لأنك تتعامل مع النادل فقط. البرنامج الجيد يوزّع العمل بالطريقة نفسها: كل صنف له مسؤولية واحدة واضحة، ومدخل واحد تطلب منه.",
                 pairs=[["النادل الذي تطلب منه", "`Library` و `Drawing`"], ["ورقة الطلب", "`Loan`"], ["الطباخ الذي لا تراه", "تنفيذ `area()` داخل كل شكل"]]),
            p("المحاضرة تبني نظامين صغيرين. الأول تدريب على الفكرة، والثاني يطبقها على مثال أقرب للواقع."),
            table(["الصنف", "مسؤوليته في جملة واحدة", "أين تبحث عن الفخ"],
                  ["`Shape`", "عقد: كل شكل يعرف مساحته ومحيطه", "ما الذي لم يُنفَّذ؟"],
                  ["`Square` و `Rectangle` و `Circle` و `Triangle`", "أشكال حقيقية ترفض القيم المستحيلة", "شرط التحقق في `__post_init__`"],
                  ["`Drawing`", "يجمع أشكالاً ويسألها دون أن يعرف أنواعها", "من أنشأ الشكل؟"],
                  ["`Book`", "يعرف عدد نسخه ويمنع تجاوز الحدود", "القيمة 0 و `None`"],
                  ["`Member`", "بيانات عضو ثابتة لا تتغير", "`frozen=True`"],
                  ["`Loan`", "سجل استعارة: متى بدأت ومتى تنتهي وهل انتهت", "`>` أم `>=`، وهل أُرجعت؟"],
                  ["`Library`", "ينسّق: يفحص القواعد ثم يغيّر الحالة", "ترتيب الفحوص"]),
            callout("why", "القاعدة العملية من المحاضرة: إذا لم تستطع شرح العلاقة بين صنفين بجملة واحدة، فالمسؤوليات غامضة. استخدم الجملة نفسها في الامتحان لتبرير إجابتك في أسئلة التصميم."),
            h("كيف تقرأ أي كود في ورقة الامتحان"),
            bullets("**ابدأ من الأسفل**: ما الأسطر التي تُنفَّذ فعلاً؟ تعريف الصنف لا يطبع شيئاً.",
                    "**سجّل الحالة** على الهامش: قيمة كل حقل بعد كل سطر يغيّره.",
                    "**اسأل عن النوع الفعلي** للكائن عند كل استدعاء، وليس نوع المتغير في التلميح.",
                    "**راقب الاستثناء**: ما الذي لن يُنفَّذ بعده؟"),
            dict(type="check", question="أي جملة تصف مسؤولية `Library` بدقة؟",
                 options=["تحسب غرامة كل إعارة", "تفحص قواعد الاستعارة ثم تنسّق التغيير بين الكتاب والإعارة", "تخزن بيانات الكتاب فقط"],
                 answer=1, feedback=["حساب الغرامة مسؤولية `Loan` لأنها تملك التواريخ.", "صحيح. الكتاب يحمي عدد نسخه، والإعارة تحسب تأخيرها، و `Library` تنسّق بينهما.", "البيانات في `Book`. لو كانت `Library` مخزناً فقط لضاعت قواعد الاستعارة بين المستخدمين."]),
        ],
    ),
    # ================================================================== 2
    dict(
        id="encapsulation", title="التغليف: لا أحد يفتح الصندوق", minutes=10, topics=["encapsulation"],
        goal="أن تميّز بين حقل محمي فعلاً وحقل محمي بالاتفاق، وتتوقع أثر كل منهما.",
        blocks=[
            dict(type="analogy", title="الصراف الآلي",
                 text="رصيدك موجود داخل النظام، لكنك لا تكتب الرقم بيدك. تضغط «سحب»، فيفحص الجهاز الرصيد ثم ينقصه. لو سُمح لك بكتابة الرصيد مباشرة لضاع معنى الفحص كله.",
                 pairs=[["الرصيد المخزّن", "الحقل الداخلي `_shapes`"], ["شاشة عرض الرصيد", "الخاصية `shapes`"], ["زر السحب مع الفحص", "دالة مثل `borrow_copy()`"]]),
            p("في `Drawing` القائمة الحقيقية هي `_shapes`. الخارج يقرأ عبر `shapes` التي تعيد `tuple`، أي نسخة للقراءة لا يمكن الإضافة إليها."),
            dict(type="code", title="حالة داخلية وواجهة للقراءة", source="shapes.py، صفحة 7", prelude="shape_base", code='''\
class Drawing:
    def __init__(self, name):
        self.name = name
        self._shapes = []          # الحالة الداخلية

    def add(self, shape):
        self._shapes.append(shape) # الطريق الوحيد المقصود للإضافة

    @property
    def shapes(self):
        return tuple(self._shapes) # نسخة للقراءة

drawing = Drawing("demo")
drawing.add("circle")
print(drawing.shapes)              # تُقرأ دون أقواس
print(type(drawing.shapes).__name__)
''', note="استخدمنا نصاً بدل شكل حقيقي لأن التركيز هنا على الحماية لا على المساحة."),
            dict(type="whatif", title="ماذا يحدث لو...", items=[
                dict(change="حاولنا الإضافة عبر الخاصية", prelude="shapes", code='''\
drawing = Drawing("demo")
try:
    drawing.shapes.append(Square(1))
except AttributeError as error:
    print("AttributeError:", error)
print(len(drawing.shapes))''', text="`tuple` لا تملك `append`. الكائن الداخلي لم يتأثر."),
                dict(change="أعادت الخاصية القائمة نفسها بدل `tuple`", code='''\
class Drawing:
    def __init__(self):
        self._shapes = []

    @property
    def shapes(self):
        return self._shapes

drawing = Drawing()
drawing.shapes.append("intruder")
print(drawing.shapes)''', text="الحماية اختفت دون أي رسالة خطأ. من يملك القائمة يملك تعديلها."),
                dict(change="كتبنا `drawing._shapes` من الخارج", prelude="shapes", code='''\
drawing = Drawing("demo")
drawing._shapes.append(Square(3))
print(drawing.total_area())''', text="تعمل! الشرطة السفلية رسالة إلى المبرمج: «هذا داخلي»، وPython لا يمنعك."),
            ]),
            dict(type="erratum", title="جدول المحاضرة يعد بحماية غير موجودة", page="3 و 8",
                 text="يذكر جدول أعمدة البرمجة الكائنية أن `Book.available_copies` لا تُعدّل من الخارج، لكن الكود يعرّفها كحقل عام في `@dataclass`. التحقق في `__post_init__` يعمل عند الإنشاء فقط.",
                 prelude="library_core",
                 original='''\
book = Book("ISBN-1", "Clean Code", "Robert C. Martin", 1)
book.available_copies = 99
print(book.available_copies, book.is_available)''',
                 corrected='''\
class SafeBook:
    def __init__(self, isbn, total_copies):
        self.isbn = isbn
        self.total_copies = total_copies
        self._available = total_copies

    @property
    def available_copies(self):
        return self._available

book = SafeBook("ISBN-1", 1)
try:
    book.available_copies = 99
except AttributeError:
    print("rejected, still", book.available_copies)''',
                 why="الوعد في الجدول تصميم صحيح، لكن كود المحاضرة يعتمد على انضباط المستخدم. إذا سُئلت «ماذا يطبع هذا الكود؟» فأجب وفق الكود لا وفق الجدول."),
            callout("trap", "الخاصية `@property` تُقرأ دون أقواس. كتابة `book.is_available()` ترفع `TypeError: 'bool' object is not callable`. والعكس أخطر: نسيان `@property` يجعل `if book.is_available:` صحيحاً دائماً، لأن كائن الدالة قيمته المنطقية `True`."),
            dict(type="check", question="بعد تنفيذ `view = drawing.shapes` ثم `drawing.add(Square(1))`، ما قيمة `len(view)` إذا كان الرسم فارغاً في البداية؟",
                 options=["0", "1", "يُرفع استثناء"], answer=0,
                 feedback=["صحيح. `view` لقطة أُخذت قبل الإضافة، وكل قراءة للخاصية تنشئ `tuple` جديدة.", "`view` لا تتحدّث تلقائياً لأنها نسخة مستقلة عن القائمة.", "القراءة والإضافة كلتاهما مسموحة."]),
            practice("out-12", "wr-09", "bug-07", "bug-08"),
        ],
    ),
    # ================================================================== 3
    dict(
        id="dataclass", title="كائن صالح منذ الولادة", minutes=12, topics=["dataclass"],
        goal="أن تشرح ما تولّده `@dataclass`، ومتى يعمل `__post_init__`، وماذا يمنع `frozen`.",
        blocks=[
            dict(type="analogy", title="موظف بوابة القاعة",
                 text="بوابة الامتحان تفحص البطاقة قبل الدخول. لا أحد يفحص بطاقتك كلما رفعت يدك داخل القاعة، لأن من في الداخل اجتاز الفحص مسبقاً. الفحص عند الإنشاء يعمل بالطريقة نفسها: بعده تثق كل دوال الكائن بأن بياناته سليمة.",
                 pairs=[["البوابة", "`__post_init__`"], ["رفض الدخول", "`raise ValueError`"], ["من في الداخل", "كائن موجود = كائن صالح"]]),
            p("`@dataclass` تقرأ الحقول المكتوبة مع أنواعها وتولّد لك `__init__` و `__repr__` و `__eq__`. وعند وجود `__post_init__` يستدعيها المُنشئ المولَّد في آخر خطوة، بعد إسناد الحقول."),
            dict(type="trace", title="من الاستدعاء إلى الرفض", code='''\
from dataclasses import dataclass

@dataclass(frozen=True)
class Square:
    side: float

    def __post_init__(self) -> None:
        if self.side <= 0:  #@if
            raise ValueError("side must be positive")  #@raise

    def area(self) -> float:
        return self.side**2  #@area

for side in (4, 0):  #@for
    try:
        square = Square(side)  #@new
        print(square.area())  #@print
    except ValueError as error:
        print(error)  #@err
''', steps=[
                dict(at="new", hit=1, watch=["side"], text="الاستدعاء `Square(4)` يدخل المُنشئ الذي ولّدته `@dataclass`، فيضع `self.side = 4` ثم يستدعي `__post_init__`."),
                dict(at="if", hit=1, watch=["self.side", "self.side <= 0"], text="الحقل موجود الآن ويمكن فحصه. الشرط خاطئ، فتنتهي الدالة ويكتمل الكائن."),
                dict(at="area", hit=1, watch=["self.side", "self.side**2"], text="`area` لا تفحص شيئاً. وجود الكائن يكفي دليلاً على أن الضلع موجب."),
                dict(at="new", hit=2, watch=["side", "square"], text="المحاولة الثانية. المتغير `square` ما زال يشير إلى المربع القديم حتى ينجح الإسناد."),
                dict(at="if", hit=2, watch=["self.side", "self.side <= 0"], text="الشرط صحيح هذه المرة، فننتقل إلى السطر التالي."),
                dict(at="raise", hit=1, watch=[], text="يُرفع الاستثناء قبل اكتمال الإنشاء، فلا يحصل المتغير على كائن معطوب، ويُتخطى سطر `print(square.area())`."),
                dict(at="err", hit=1, watch=["str(error)", "square"], text="المعالج يطبع الرسالة. لاحظ أن `square` ما زال `Square(side=4)`."),
            ]),
            h("ماذا يضيف `frozen=True`؟"),
            p("الفحص عند الإنشاء يحمي الكائن لحظة ولادته فقط. إذا كان الحقل قابلاً للتغيير بعد ذلك، يمكن لأي سطر أن يكتب `square.side = -4`. التجميد يغلق هذا الباب."),
            dict(type="whatif", title="ماذا لو عدّلنا التعريف؟", items=[
                dict(change="الكتابة في كائن مجمّد", prelude="shapes", code='''\
square = Square(4)
try:
    square.side = -4
except AttributeError as error:
    print(type(error).__name__, "-", error)
print(square)''', text="`FrozenInstanceError` ترث من `AttributeError`. الكائن بقي سليماً."),
                dict(change="حذف `frozen=True`", code='''\
from dataclasses import dataclass

@dataclass
class Square:
    side: float

    def __post_init__(self):
        if self.side <= 0:
            raise ValueError("side must be positive")

square = Square(4)
square.side = -4
print(square, 4 * square.side)''', text="محيط سالب دون أي اعتراض. `__post_init__` لا تعمل عند التعديل."),
                dict(change="كتابة `< 0` بدل `<= 0`", code='''\
from dataclasses import dataclass

@dataclass(frozen=True)
class Square:
    side: float

    def __post_init__(self):
        if self.side < 0:
            raise ValueError("side must be positive")

print(Square(0))''', text="الصفر ليس «موجباً»، لكنه عبر البوابة. القيمة الحدّية هي أول ما يُختبر."),
                dict(change="تمرير نص بدل عدد", prelude="shapes", code='''\
try:
    Square("4")
except TypeError as error:
    print("TypeError:", error)''', text="التلميح `side: float` لا يفحص النوع. الخطأ جاء من المقارنة `\"4\" <= 0`."),
            ]),
            dict(type="erratum", title="`Book` مطبوع دون `@dataclass`", page="8",
                 text="في كود `library.py` المطبوع يبدأ التعريف بـ `class Book:` مباشرة، بينما `Member` و `Loan` بعده يحملان المزخرف. الاختبارات في صفحة 12 تستدعي `Book(\"ISBN-1\", \"Clean Code\", \"Robert C. Martin\", 1)`، وهذا مستحيل مع الكود كما طُبع.",
                 prelude="",
                 original='''\
class Book:
    isbn: str
    title: str
    author: str
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:
        if self.available_copies is None:
            self.available_copies = self.total_copies

book = Book("ISBN-1", "Clean Code", "Robert C. Martin", 1)
print(book.available_copies)''',
                 corrected='''\
from dataclasses import dataclass

@dataclass
class Book:
    isbn: str
    title: str
    author: str
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:
        if self.available_copies is None:
            self.available_copies = self.total_copies

book = Book("ISBN-1", "Clean Code", "Robert C. Martin", 1)
print(book.available_copies)''',
                 why="بدون المزخرف لا يوجد مُنشئ يستقبل القيم، ولا أحد يستدعي `__post_init__`. لاحظ أن المزخرف هنا دون `frozen` لأن `available_copies` تتغير مع كل استعارة. المزخرف موجود في ملف الكود المرافق، والخطأ في النسخة المطبوعة وحدها. وهو سؤال مثالي في قسم تصحيح الأخطاء."),
            callout("trap", "`@dataclass` القابلة للتغيير تجعل الكائن **غير صالح** للاستخدام في `set` أو كمفتاح قاموس، بينما `frozen=True` تجعله صالحاً. السبب أنها تولّد `__eq__` وتعطّل `__hash__` ما دام الكائن قابلاً للتغيير."),
            dict(type="check", question="ما ناتج `Square(2) == Square(2.0)` مع تعريف المحاضرة؟",
                 options=["`False` لأنهما كائنان مختلفان", "`True` لأن المقارنة المولَّدة تقارن القيم", "`TypeError` لاختلاف النوع"], answer=1,
                 feedback=["هذا جواب `is`. أما `==` فتستخدم `__eq__` التي ولّدتها `@dataclass`.", "صحيح. الصنف نفسه، و `2 == 2.0` صحيحة في Python.", "المقارنة بين `int` و `float` مسموحة."]),
            practice("out-02", "out-13", "bug-01", "bug-02", "wr-03"),
        ],
    ),
    # ================================================================== 4
    dict(
        id="abstraction", title="التجريد: عقد قبل التنفيذ", minutes=12, topics=["abstraction"],
        goal="أن تحدد متى يرفض Python إنشاء الكائن ولماذا، وتفرّق بين `ABC` و `Protocol`.",
        blocks=[
            dict(type="analogy", title="مقبس الكهرباء",
                 text="المقبس في الجدار لا يعرف إن كنت ستوصل شاحناً أو مروحة. هو يفرض شكلاً محدداً فقط، وكل جهاز يلتزم به يعمل. جهاز بقابس ناقص لن يدخل أصلاً، فتعرف المشكلة فوراً بدل أن تكتشفها بعد ساعة.",
                 pairs=[["شكل المقبس", "`Shape` مع `@abstractmethod`"], ["الجهاز المتوافق", "`Square` الذي ينفّذ كل الدوال"], ["القابس الناقص", "صنف نسي دالة، فيُرفض إنشاؤه"]]),
            dict(type="code", title="عقد مجرد + سلوك مشترك", source="صفحة 3", code='''\
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def perimeter(self) -> float: ...

    def describe(self) -> str:
        return f"{type(self).__name__}: {self.area():.2f}"

try:
    Shape()
except TypeError as error:
    print(type(error).__name__)
print(sorted(Shape.__abstractmethods__))
''', note="النقاط الثلاث `...` جسم فارغ مقصود. القيمة `__abstractmethods__` هي قائمة الديون التي على الابن تسديدها."),
            p("`describe` دالة عادية داخل صنف مجرد، وتستدعي `self.area()` التي لا تنفيذ لها هنا. هذا يعمل لأن `describe` لن تُستدعى إلا على كائن ابن أكمل العقد. الأب يكتب الخطة العامة، والابن يملأ الفراغ."),
            dict(type="whatif", title="ماذا لو أزلنا جزءاً من العقد؟", items=[
                dict(change="ابن نفّذ دالة واحدة من اثنتين", prelude="shape_base", code='''\
class Line(Shape):
    def perimeter(self):
        return 5

print("class is fine")
try:
    Line()
except TypeError:
    print("object is not")''', text="التعريف ينجح والإنشاء يفشل. الفحص يحدث عند إنشاء الكائن."),
                dict(change="حذف `(ABC)` وإبقاء `@abstractmethod`", code='''\
from abc import ABC, abstractmethod

class Shape:
    @abstractmethod
    def area(self): ...

print(Shape().area())''', text="لا حماية إطلاقاً. المزخرف يضع علامة، و `ABC` هو من يقرؤها."),
                dict(change="حذف `@abstractmethod` وإبقاء `(ABC)`", code='''\
from abc import ABC

class Shape(ABC):
    def area(self): ...

print(Shape().area())''', text="النتيجة نفسها: لا توجد دوال معلَّمة، فلا يوجد ما يمنع الإنشاء. تحتاج الاثنين معاً."),
                dict(change="دالة مجردة لها جسم", code='''\
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        return 0

class Dot(Shape):
    def area(self):
        return super().area() + 1

print(Dot().area())''', text="«مجردة» تعني «يجب إعادة تعريفها» ولا تعني «فارغة». يمكن للابن استخدام جسمها عبر `super()`."),
            ]),
            h("الواجهة عبر Protocol"),
            p("أحياناً لا نريد أن نجبر أحداً على الوراثة منا. `Protocol` يصف الدوال المطلوبة، وأي صنف يملكها يُعد متوافقاً حتى لو لم يسمع بالواجهة."),
            dict(type="code", title="توافق بالبنية لا بالنسب", code='''\
from typing import Protocol

class HasArea(Protocol):
    def area(self) -> float: ...

class Garden:                 # لا يرث من أي شيء
    def area(self) -> float:
        return 120.0

def show(item: HasArea) -> None:
    print(item.area())

show(Garden())
'''),
            table(["السؤال", "`ABC`", "`Protocol`"],
                  ["هل يجب أن أرث؟", "نعم", "لا"],
                  ["متى يظهر النقص؟", "عند إنشاء الكائن", "عند استدعاء الدالة الناقصة، أو قبل التشغيل بأداة فحص أنواع"],
                  ["هل يقدّم سلوكاً مشتركاً جاهزاً؟", "نعم مثل `describe`", "ليس هذا هدفه"],
                  ["متى أختاره؟", "عائلة أصناف أملكها وأريد إلزامها", "عميل يحتاج دالة أو اثنتين من أي كائن"]),
            dict(type="erratum", title="صف Realization في جدول العلاقات", page="4", kind="note",
                 text="يضع الجدول `class X(Protocol)` و `class X(ABC)` كأثر لعلاقة التحقيق. هذه الصيغة **تعرّف** الواجهة نفسها. الذي يحقق الواجهة هو الصنف الآخر.",
                 original='''\
from typing import Protocol

class X(Protocol):            # تعريف الواجهة
    def area(self) -> float: ...

print(X.__name__, "is the contract")''',
                 corrected='''\
from abc import ABC, abstractmethod

class X(ABC):                 # العقد
    @abstractmethod
    def area(self) -> float: ...

class Y(X):                   # صنف يحقق العقد
    def area(self) -> float:
        return 1.0

print(isinstance(Y(), X))''',
                 why="التعبير الأدق: `Square` يحقق `Shape`. في أسئلة الأتمتة اختر «تحقيق (Realization)» عندما ترى صنفاً ملموساً ينفّذ عقداً."),
            callout("trap", "الصنف الابن الذي لا ينفّذ كل الدوال يصبح مجرداً هو أيضاً، دون أي رسالة عند تعريفه. وإذا أكملها حفيده، يعمل الحفيد بشكل طبيعي."),
            dict(type="check", question="صنف `Blob(Shape)` جسمه `pass`. متى يظهر الخطأ؟",
                 options=["عند تنفيذ سطر `class Blob(Shape):`", "عند تنفيذ `Blob()`", "عند استدعاء `Blob().describe()` فقط"], answer=1,
                 feedback=["تعريف الصنف الناقص مسموح، لأنه قد يكون مرحلة وسيطة.", "صحيح. `TypeError` عند محاولة الإنشاء، وقبل تنفيذ `__init__`.", "لن تصل إلى `describe` لأن الكائن لا يُنشأ أصلاً."]),
            practice("out-05", "out-14", "bug-05", "bug-06", "wr-11"),
        ],
    ),
    # ================================================================== 5
    dict(
        id="polymorphism", title="الوراثة وتعدد الأشكال", minutes=14, topics=["polymorphism"],
        goal="أن تتبّع أي تنفيذ سيُستدعى، وتبرر لماذا لا يحتاج `Drawing` إلى معرفة الأنواع.",
        blocks=[
            dict(type="analogy", title="زر التشغيل",
                 text="تضغط زر التشغيل نفسه على التلفاز والمكيف والغسالة. أنت ترسل رسالة واحدة، وكل جهاز ينفّذها بطريقته. لا تحتاج أن تفتح الجهاز لتسأله عن نوعه قبل الضغط.",
                 pairs=[["الضغط على الزر", "`shape.area()`"], ["استجابة كل جهاز", "`area` المعرّفة في صنف الكائن"], ["أنت", "`Drawing` الذي لا يسأل عن النوع"]]),
            dict(type="trace", title="كيف تُحسب المساحة الكلية؟", code='''\
import math

class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side**2  #@sq

class Circle:
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return math.pi * self.radius**2  #@ci

shapes = [Square(4), Circle(2)]
total = 0
for shape in shapes:  #@loop
    total += shape.area()  #@add
print(f"{total:.2f}")  #@out
''', steps=[
                dict(at="add", hit=1, watch=["type(shape).__name__", "total"], text="السطر واحد لكل الأشكال. يسأل Python: ما النوع الفعلي لهذا الكائن؟"),
                dict(at="sq", hit=1, watch=["self.side", "self.side**2"], text="النوع `Square`، فتُنفَّذ `area` الخاصة به."),
                dict(at="add", hit=2, watch=["type(shape).__name__", "total"], text="الدورة الثانية: السطر نفسه، والمجموع أصبح 16، لكن الكائن مختلف."),
                dict(at="ci", hit=1, watch=["self.radius", "round(math.pi * self.radius**2, 4)"], text="هذه المرة تُنفَّذ `area` الدائرة. لم يُكتب `if` واحد."),
                dict(at="out", hit=1, watch=["round(total, 4)"], text="التقريب إلى منزلتين يحدث في الطباعة فقط، والقيمة المخزنة تبقى كاملة الدقة."),
            ]),
            callout("why", "«العميل يعتمد على العقد لا على النوع الملموس» هي جملة الإجابة في سؤال الأتمتة رقم 7. العميل = من يستخدم (`Drawing`). العقد = ما وُعد به (`area`). النوع الملموس = `Square` أو غيره."),
            h("النتيجة العملية: التوسعة دون تعديل"),
            p("المحاضرة تطلب إضافة `Pentagon` دون لمس `Drawing`. هذا هو مبدأ الفتح/الإغلاق (OCP): الكود مفتوح للإضافة، مغلق أمام التعديل."),
            dict(type="code", title="شكل جديد يدخل دون استئذان", prelude="shapes", code='''\
@dataclass(frozen=True)
class Pentagon(Shape):
    side: float

    def area(self) -> float:
        return math.sqrt(25 + 10 * math.sqrt(5)) / 4 * self.side**2

    def perimeter(self) -> float:
        return 5 * self.side

drawing = Drawing("demo")
drawing.add(Square(4))
drawing.add(Pentagon(2))
for line in drawing.describe_all():
    print(line)
''', note="`describe` موروثة، ومع ذلك طبعت `Pentagon` ومساحته لأنها تعتمد على `type(self)` و `self.area()`. أضف أنت فحص الضلع الموجب في تمرين الكتابة الأول."),
            dict(type="whatif", title="ماذا لو خالفنا الفكرة؟", items=[
                dict(change="استخدمنا `isinstance` بدل الاستدعاء الموحد", prelude="shapes", code='''\
def total_area(shapes):
    total = 0
    for shape in shapes:
        if isinstance(shape, Square):
            total += shape.side**2
        elif isinstance(shape, Rectangle):
            total += shape.width * shape.height
    return total

print(total_area([Square(4), Circle(2)]))''', text="الدائرة اختفت من المجموع دون أي خطأ. كل شكل جديد يحتاج تعديلاً هنا، ومن ينسى لن يُنبَّه."),
                dict(change="أعاد الابن تعريف دالة يستخدمها الأب", prelude="shapes", code='''\
class HollowSquare(Square):
    def area(self):
        return super().area() - 1

print(HollowSquare(3).describe())''', text="`describe` كُتبت في `Shape` قبل وجود هذا الصنف، ومع ذلك استخدمت `area` الجديدة. البحث يبدأ دائماً من نوع الكائن الفعلي."),
            ]),
            callout("trap", "في الملف نسختان من `describe`. نسخة صفحة 3 تطبع المساحة فقط: `Square: 16.00`، ونسخة `shapes.py` في صفحة 6 تطبع `Square: area=16.00, perimeter=16.00`. اقرأ التعريف المعروض في السؤال ولا تعتمد على ذاكرتك."),
            callout("exam", "خطأ شائع من المحاضرة: وراثة `Shape` فقط للحصول على `describe` ليست سبباً كافياً. اختبر الوراثة بجملة «هو نوع من». `Drawing` ليس نوعاً من `Shape`، حتى لو احتاج دالة وصف."),
            dict(type="check", question="ما ناتج `print(Drawing(\"x\").total_area())` لرسم فارغ؟",
                 options=["`0`", "`0.0`", "`None`"], answer=0,
                 feedback=["صحيح. `sum` على مجموعة فارغة تعيد العدد الصحيح `0`، بغض النظر عن التلميح `-> float`.", "التلميح `-> float` لا يحوّل القيمة. `sum` تبدأ من `0` الصحيح.", "`sum` تعيد دائماً قيمة، والبداية الافتراضية هي `0`."]),
            practice("out-01", "out-09", "wr-01", "wr-02", "bug-12", "bug-13"),
        ],
    ),
    # ================================================================== 6
    dict(
        id="relations", title="العلاقات كما تظهر في الكود", minutes=10, topics=["relations"],
        goal="أن تسمّي العلاقة بين صنفين من قراءة أسطر الكود فقط.",
        blocks=[
            p("بنك الأتمتة يسأل عن اسم العلاقة انطلاقاً من الكود، لذلك لا تحتاج إلى أي رسم. تحتاج سؤالين فقط: **من أنشأ الجزء؟** و **هل يُحفظ في حقل؟**"),
            dict(type="analogy", title="قائمة أغانٍ وفاتورة",
                 text="تحذف قائمة التشغيل فتبقى الأغاني في مكتبتك، وقد تكون الأغنية نفسها في ثلاث قوائم. أما سطر «2 × قهوة» في الفاتورة فأنشأته الفاتورة نفسها، ولا معنى له إذا أُلغيت.",
                 pairs=[["أغنية في قائمة تشغيل", "تجميع: `Drawing` و `Shape`"], ["سطر داخل فاتورة", "تركيب: `Library` و `Loan`"], ["آلة حاسبة استعرتها لدقيقة", "اعتماد: معامل دالة لا يُحفظ"]]),
            dict(type="code", title="ثلاث علاقات في صنف واحد", code='''\
class Song:
    def __init__(self, title):
        self.title = title

class Log:
    def __init__(self):
        self.lines = []

class Playlist:
    def __init__(self):
        self.songs = []
        self.log = Log()          # تركيب: القائمة أنشأت السجل بنفسها

    def add(self, song):
        self.songs.append(song)   # تجميع: جاءت من الخارج وحُفظت

    def export(self, printer):
        printer(len(self.songs))  # اعتماد: استُخدمت ولم تُحفظ

song = Song("Fairuz")
morning, evening = Playlist(), Playlist()
morning.add(song)
evening.add(song)
print(morning.songs[0] is evening.songs[0], morning.log is evening.log)
morning.export(print)
'''),
            table(["العلاقة", "العلامة في الكود", "مثال من المحاضرة"],
                  ["تجميع (Aggregation)", "الجزء يصل كمعامل ثم يُحفظ", "`self._shapes.append(shape)`"],
                  ["تركيب (Composition)", "الكل ينشئ الجزء داخله ويحفظه", "`loan = Loan(...)` داخل `borrow` ثم `self._loans.append(loan)`"],
                  ["ارتباط (Association)", "صنف يعرف آخر عبر حقل أو معرّف", "`Loan.member_id`"],
                  ["اعتماد (Dependency)", "استخدام مؤقت دون حفظ", "معامل أو متغير محلي"],
                  ["وراثة (Inheritance)", "`class Child(Parent)`", "`class BookUnavailable(LibraryError)`"],
                  ["تحقيق (Realization)", "صنف ينفّذ عقداً مجرداً", "`Square` ينفّذ `area` و `perimeter`"]),
            callout("exam", "فخ مقصود في السؤال 8: التوقيع `add(self, shape: Shape)` يبدو كاعتماد لأن الشكل معامل. السطر التالي `self._shapes.append(shape)` يحسم الإجابة، فقد حُفظ. اقرأ جسم الدالة قبل أن تجيب."),
            dict(type="erratum", title="هل تملك `Library` الكتب فعلاً؟", page="4 و 10", kind="note",
                 text="يقول شكل 3 وتوثيق الصنف إن `Library` تملك الكتب والإعارات (تركيب). هذا واضح في الإعارات، لكن الكتب تصل جاهزة عبر `add_book(book)`، وتعريف المحاضرة نفسها للتركيب هو «الكل ينشئ الجزء ويدير حياته».",
                 prelude="library",
                 original='''\
book = Book("ISBN-1", "Clean Code", "Robert C. Martin", 2)
north, south = Library(), Library()
north.add_book(book)
south.add_book(book)
print(north.book("ISBN-1") is south.book("ISBN-1"))''',
                 corrected='''\
library = Library()
library.add_book(Book("ISBN-1", "Clean Code", "Robert C. Martin", 2))
library.add_member(Member("S001", "Lina", MemberType.STUDENT, "lina@example.com"))
loan = library.borrow("S001", "ISBN-1", date(2026, 10, 1))
print(loan is library.active_loans[0])   # أنشأتها المكتبة بنفسها''',
                 why="وفق أثر الكود: الإعارات تركيب صريح، والكتب أقرب إلى التجميع لأن الكائن نفسه يمكن أن يدخل مكتبتين. إذا سُئلت عن `Loan` فالإجابة تركيب دون تردد. وإذا سُئلت عن `Book` فاذكر أن نص المحاضرة يعدّها ملكية، وبرّر إجابتك بمن أنشأ الكائن."),
            h("لماذا يحمل Loan معرّفات بدل كائنات؟"),
            p("يحفظ `Loan` القيمتين `book_isbn` و `member_id` فقط. المكسب: لا يتأثر بأي تغيير في `Book` أو `Member`، ويسهل حفظه لاحقاً. الثمن: لا شيء يضمن أن المعرّف يشير إلى كتاب موجود، لذلك تتحقق `Library` بنفسها قبل الإنشاء. المراجع المباشرة أفضل عندما تحتاج بيانات الكتاب باستمرار ضمن الذاكرة نفسها."),
            dict(type="check", question="صنف `Report` فيه: `def render(self, loan): return loan.fine()`. ما علاقته بـ `Loan`؟",
                 options=["تجميع", "اعتماد", "تركيب"], answer=1,
                 feedback=["التجميع يتطلب حفظ الكائن في حقل، وهنا لا يُحفظ.", "صحيح. استخدام مؤقت لمعامل ينتهي بانتهاء الدالة.", "`Report` لم ينشئ الإعارة ولم يحفظها."]),
            practice("mcq-08", "mcq-10", "out-04", "wr-12"),
        ],
    ),
    # ================================================================== 7
    dict(
        id="book", title="نموذج المكتبة: Book و Member", minutes=10, topics=["encapsulation", "dataclass"],
        goal="أن تربط كل متطلب بسطر الكود الذي يحققه، وتفسّر التعامل مع `None`.",
        blocks=[
            table(["المتطلب", "السطر الذي يحققه"],
                  ["لكل كتاب ISBN", "`if not self.isbn.strip(): raise ValueError(...)`"],
                  ["عدد نسخ كلي ومتاح", "`0 <= self.available_copies <= self.total_copies`"],
                  ["لا استعارة لكتاب غير متاح", "`if not self.is_available: raise BookUnavailable(...)`"],
                  ["لا إعادة لكتاب غير مستعار", "`if self.available_copies >= self.total_copies: raise ValueError(...)`"], ltr=[1]),
            dict(type="analogy", title="رف الكتب وبطاقة العدّ",
                 text="على الرف بطاقة تقول «3 نسخ». كلما خرجت نسخة أنقص أمين المكتبة الرقم، وكلما عادت زاده. لا يمكن أن يصبح الرقم سالباً، ولا أن يتجاوز عدد النسخ التي تملكها المكتبة. البطاقة لا تعرف من استعار، فهذا في سجل آخر.",
                 pairs=[["بطاقة العدّ", "`available_copies`"], ["عدد النسخ المملوكة", "`total_copies`"], ["سجل المستعيرين", "`Loan`، وليس `Book`"]]),
            dict(type="trace", title="كيف تُملأ القيمة الناقصة؟", code='''\
from dataclasses import dataclass

@dataclass
class Book:
    isbn: str
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:
        if self.available_copies is None:  #@none
            self.available_copies = self.total_copies  #@fill
        if not (0 <= self.available_copies <= self.total_copies):  #@range
            raise ValueError("available_copies is out of range")

new = Book("ISBN-1", 3)  #@a
print(new.available_copies)  #@pa
busy = Book("ISBN-2", 3, 0)  #@b
print(busy.available_copies)  #@pb
''', steps=[
                dict(at="none", hit=1, watch=["self.isbn", "self.available_copies", "self.available_copies is None"], text="لم نمرر القيمة الثالثة، فأخذت القيمة الافتراضية `None` ومعناها «لم يُحدَّد»."),
                dict(at="fill", hit=1, watch=["self.total_copies"], text="كتاب جديد: كل نسخه على الرف. القيمة الافتراضية لا يمكن كتابتها مباشرة كـ `total_copies` في سطر الحقل لأنها تعتمد على حقل آخر، ولذلك استُخدمت `None` كإشارة."),
                dict(at="range", hit=1, watch=["self.available_copies", "0 <= self.available_copies <= self.total_copies"], text="الفحص يأتي **بعد** ملء القيمة. لو سبقها لرُفع `TypeError` عند مقارنة `0 <= None`."),
                dict(at="none", hit=2, watch=["self.isbn", "self.available_copies", "self.available_copies is None"], text="هذه المرة القيمة 0 ممررة صراحة. الصفر ليس `None`، فلا يُستبدل."),
                dict(at="range", hit=2, watch=["self.available_copies", "0 <= self.available_copies <= self.total_copies"], text="الصفر داخل المجال: كتاب مملوك وكل نسخه معارة."),
            ]),
            dict(type="erratum", title="أسطر ناقصة من `library.py` المطبوع", page="8 و 9",
                 text="الكود المطبوع يستخدم `dataclass` و `date` و `timedelta` و `MemberType` دون استيرادها أو تعريفها، بينما يستوردها ملف الاختبار من `library`. تشغيل الأسطر كما هي يتوقف فوراً.",
                 original='''\
@dataclass(frozen=True)
class Member:
    member_id: str
    name: str
    member_type: MemberType
    email: str''',
                 corrected='''\
from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum

class MemberType(Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    PUBLIC = "public"

@dataclass(frozen=True)
class Member:
    member_id: str
    name: str
    member_type: MemberType
    email: str

print(Member("S001", "Lina", MemberType.STUDENT, "lina@example.com"))''',
                 why="هذه الأسطر موجودة في ملف الكود المرافق للجلسة، وسقطت من النسخة المطبوعة فقط. `MemberType` هناك `Enum` بثلاث قيم: طالب ومدرّس وعام."),
            dict(type="whatif", title="حدود Book وMember", items=[
                dict(change="إعادة نسخة لم تُستعر", prelude="library_core", code='''\
book = Book("ISBN-1", "Clean Code", "Robert C. Martin", 2)
try:
    book.return_copy()
except ValueError as error:
    print(error)''', text="الكتاب يحمي الحد الأعلى بنفسه، حتى لو نسيت `Library` الفحص."),
                dict(change="اسم من مسافات فقط", prelude="library_core", code='''\
try:
    Member("S001", "   ", MemberType.STUDENT, "lina@example.com")
except ValueError as error:
    print(error)''', text="`strip()` تحذف المسافات فيبقى نص فارغ، وقيمته المنطقية `False`."),
                dict(change="بريد شكله غريب", prelude="library_core", code='''\
print(Member("S001", "Lina", MemberType.STUDENT, "@").email)''', text="الفحص يبحث عن `@` فقط. التحقق هنا بسيط عمداً، ولا تفترض في الامتحان أنه أذكى مما هو مكتوب."),
            ]),
            callout("trap", "`if self.available_copies is None` و `if not self.available_copies` ليستا متكافئتين. الثانية تعامل 0 كأنه غير موجود، فتعيد كل النسخ إلى الرف."),
            dict(type="check", question="ما قيمة `available_copies` بعد `Book(\"I\", \"T\", \"A\", 2)` ثم `borrow_copy()` مرتين؟ وماذا تفعل الثالثة؟",
                 options=["0، والثالثة ترفع `BookUnavailable`", "0، والثالثة تجعلها -1", "0، والثالثة ترفع `ValueError`"], answer=0,
                 feedback=["صحيح. الفحص `is_available` يسبق الإنقاص، فلا نصل إلى قيمة سالبة.", "سطر الإنقاص لا يُنفَّذ لأن `raise` سبقه.", "`ValueError` ترفعها `return_copy`. أما `borrow_copy` فترفع الاستثناء المخصص `BookUnavailable`."]),
            practice("out-08", "out-16", "bug-14", "wr-09"),
        ],
    ),
    # ================================================================== 8
    dict(
        id="loan", title="الإعارة: تواريخ وغرامات", minutes=12, topics=["dates"],
        goal="أن تحسب الاستحقاق والتأخير والغرامة على الورق دون خطأ بمقدار يوم.",
        blocks=[
            dict(type="analogy", title="تاريخ انتهاء الصلاحية",
                 text="علبة الحليب مكتوب عليها 15. في يوم 15 ما زالت صالحة، وفي يوم 16 انتهت. وإذا شربتها يوم 14 فلا معنى للسؤال عن صلاحيتها بعد ذلك. الإعارة تتبع المنطق نفسه تماماً.",
                 pairs=[["التاريخ على العلبة", "`due_on`"], ["يوم 15 ما زالت صالحة", "`today > self.due_on` وليس `>=`"], ["شربتها وانتهى الأمر", "`returned_on` ليست `None`"]]),
            dict(type="trace", title="من الاستعارة إلى الغرامة", code="from dataclasses import dataclass\nfrom datetime import date, timedelta\n\n" + '''\
@dataclass
class Loan:
    due_on: date
    returned_on: date | None = None

    @property
    def is_active(self) -> bool:
        return self.returned_on is None

    def is_overdue(self, today: date) -> bool:
        return self.is_active and today > self.due_on  #@over

    def days_overdue(self, today: date) -> int:
        if not self.is_overdue(today):  #@chk
            return 0
        return (today - self.due_on).days  #@days

    def fine(self, rate: float, today: date) -> float:
        return round(self.days_overdue(today) * rate, 2)  #@fine

start = date(2026, 10, 1)
loan = Loan(due_on=start + timedelta(days=14))  #@make
print(loan.fine(0.5, date(2026, 10, 20)))  #@p1
loan.returned_on = date(2026, 10, 20)  #@ret
print(loan.fine(0.5, date(2026, 10, 20)))  #@p2
''', steps=[
                dict(at="make", hit=1, watch=["start", "start + timedelta(days=14)"], text="1 + 14 = 15. لا نعدّ يوم الاستعارة نفسه، فالاستحقاق 15 تشرين الأول وليس 14."),
                dict(at="over", hit=1, watch=["self.is_active", "today > self.due_on"], text="الشرطان صحيحان: الإعارة نشطة، و 20 بعد 15."),
                dict(at="days", hit=1, watch=["today - self.due_on", "(today - self.due_on).days"], text="طرح تاريخين ينتج `timedelta`، ونأخذ منها `.days` للحصول على عدد صحيح."),
                dict(at="p2", hit=1, watch=["loan.returned_on", "loan.is_active"], text="بعد الإرجاع تغيّرت حالة الكائن نفسه، ونعيد السؤال بالتاريخ ذاته."),
                dict(at="over", hit=2, watch=["self.is_active"], text="`and` تتوقف عند أول قيمة خاطئة، فلا تُقارن التواريخ أصلاً، والنتيجة `False`، ومنها تأخير 0 وغرامة `0.0`."),
            ]),
            h("خط زمني للحفظ"),
            table(["اليوم", "`is_overdue`", "`days_overdue`", "`fine(0.5)`"],
                  ["14 تشرين الأول", "`False`", "`0`", "`0.0`"],
                  ["15 (الاستحقاق)", "`False`", "`0`", "`0.0`"],
                  ["16", "`True`", "`1`", "`0.5`"],
                  ["20", "`True`", "`5`", "`2.5`"],
                  ["20 بعد الإرجاع", "`False`", "`0`", "`0.0`"]),
            callout("trap", "الناتج `0.0` وليس `0`: ضرب `0` بـ `0.5` ينتج `float`. أما مع سعر صحيح مثل `fine(1, ...)` فالناتج `0` أو `5` دون فاصلة."),
            dict(type="erratum", title="الغرامة تختفي عند الإرجاع", page="8 و 9",
                 text="المتطلب المكتوب: «تُحسب الغرامة عن كل يوم تأخير». لكن الكود يحسبها للإعارات النشطة فقط، فمن يعيد كتابه متأخراً ثم نسأل عن غرامته يحصل على صفر.",
                 prelude="loan",
                 original='''\
loan = Loan("ISBN-1", "S001", date(2026, 10, 1), date(2026, 10, 15))
print("before return:", loan.fine(0.5, date(2026, 10, 20)))
loan.returned_on = date(2026, 10, 20)
print("after return: ", loan.fine(0.5, date(2026, 10, 20)))''',
                 corrected='''\
class FixedLoan(Loan):
    def days_overdue(self, today=None):
        end = self.returned_on or today or date.today()
        return max((end - self.due_on).days, 0)

loan = FixedLoan("ISBN-1", "S001", date(2026, 10, 1), date(2026, 10, 15))
loan.returned_on = date(2026, 10, 20)
print("after return: ", loan.fine(0.5, date(2026, 12, 1)))
print("still overdue?", loan.is_overdue(date(2026, 12, 1)))''',
                 why="السؤالان مختلفان: «هل الكتاب متأخر الآن؟» جوابه لا بعد الإرجاع، أما «كم تأخر؟» فمعلومة تاريخية يجب أن تبقى. **في الامتحان التزم بالكود المعروض**: سؤال الأتمتة رقم 5 مبني على السلوك الأصلي وإجابته الرسمية `False`."),
            callout("note", "`today = today or date.today()` آمنة هنا لأن أي كائن `date` قيمته المنطقية `True`. لا تنقل هذا النمط إلى الأعداد: `rate = rate or 0.5` تحوّل السعر 0 إلى نصف.", "لماذا or آمنة مع التواريخ؟"),
            dict(type="check", question="استُعير كتاب في 20 تشرين الأول (31 يوماً). متى يصبح متأخراً لأول مرة؟",
                 options=["3 تشرين الثاني", "4 تشرين الثاني", "2 تشرين الثاني"], answer=1,
                 feedback=["هذا يوم الاستحقاق: 20 + 14 = 34، و 34 - 31 = 3. وفي يوم الاستحقاق لا يوجد تأخير.", "صحيح. الاستحقاق 3 تشرين الثاني، وأول يوم تأخير هو اليوم التالي.", "احسب من جديد: بقي في الشهر 11 يوماً بعد يوم 20، و 14 - 11 = 3."]),
            practice("out-03", "out-10", "out-11", "bug-03", "wr-05", "wr-06", "wr-07"),
        ],
    ),
    # ================================================================== 9
    dict(
        id="borrow", title="استعارة وإرجاع: الترتيب هو الجواب", minutes=14, topics=["exceptions"],
        goal="أن تحدد الاستثناء الذي سيُرفع أولاً، وتثبت أن الفشل لا يترك أثراً.",
        blocks=[
            dict(type="analogy", title="شراء تذكرة",
                 text="الموظف يتأكد من هويتك، ثم من وجود الرحلة، ثم من أنك لم تحجز المقعد من قبل، ثم يخصم المقعد ويطبع التذكرة. لو خصم المقعد أولاً ثم اكتشف أن هويتك خاطئة لضاع المقعد على الجميع.",
                 pairs=[["التأكد من الهوية والرحلة", "`if member is None` ثم `if book is None`"], ["حجز سابق؟", "`raise AlreadyBorrowed`"], ["خصم المقعد", "`book.borrow_copy()`"], ["طباعة التذكرة", "`Loan(...)` ثم `append`"]]),
            p("كل ما يُفحص يأتي أولاً، وكل ما يتغيّر يأتي بعده. إذا فشل أي فحص تكون الحالة كما كانت تماماً."),
            table(["الترتيب", "الفحص أو الفعل", "ما يُرفع عند الفشل"],
                  ["1", "العضو معروف؟", "`ValueError`"],
                  ["2", "الكتاب معروف؟", "`ValueError`"],
                  ["3", "لا توجد إعارة نشطة للعضو على الكتاب نفسه؟", "`AlreadyBorrowed`"],
                  ["4", "توجد نسخة متاحة؟ ثم إنقاصها", "`BookUnavailable`"],
                  ["5", "إنشاء `Loan` وحفظها", "لا شيء"]),
            dict(type="trace", title="طلب مكرر على نسخة وحيدة", code='''\
class AlreadyBorrowed(Exception): pass
class BookUnavailable(Exception): pass

copies = {"ISBN-1": 1}
loans = []

def borrow(member, isbn):
    if (member, isbn) in loans:  #@dup
        raise AlreadyBorrowed(member)  #@r1
    if copies[isbn] == 0:  #@avail
        raise BookUnavailable(isbn)  #@r2
    copies[isbn] -= 1  #@dec
    loans.append((member, isbn))  #@rec

for member in ("S001", "S001", "S002"):  #@for
    try:
        borrow(member, "ISBN-1")  #@call
        print(member, "ok")
    except Exception as error:
        print(member, type(error).__name__)  #@err
''', steps=[
                dict(at="dup", hit=1, watch=["member", "loans", "copies"], text="الطلب الأول: لا إعارات بعد."),
                dict(at="dec", hit=1, watch=["copies", "loans"], text="كل الفحوص نجحت. الآن فقط يبدأ التغيير."),
                dict(at="dup", hit=2, watch=["member", "(member, isbn) in loans", "copies"], text="الطلب الثاني من العضو نفسه. السببان متحققان: لديه إعارة، والنسخ صفر. لكن هذا السطر أولاً."),
                dict(at="r1", hit=1, watch=[], text="`raise` تنهي الدالة، ولا يصل التنفيذ إلى فحص النسخ. لهذا الإجابة `AlreadyBorrowed`."),
                dict(at="avail", hit=2, watch=["member", "copies[isbn]"], text="عضو آخر: اجتاز فحص التكرار، ووصل إلى فحص النسخ."),
                dict(at="r2", hit=1, watch=["loans"], text="يُرفع `BookUnavailable`، وقائمة الإعارات ما زالت بعنصر واحد."),
            ]),
            dict(type="whatif", title="ماذا لو تغيّر الترتيب؟", items=[
                dict(change="أنقصنا النسخة قبل فحص التكرار", code='''\
copies, loans = 2, ["S001"]

def borrow(member):
    global copies
    copies -= 1
    if member in loans:
        raise ValueError("already borrowed")
    loans.append(member)

try:
    borrow("S001")
except ValueError as error:
    print(error)
print("copies:", copies, "loans:", len(loans))''', text="رُفض الطلب لكن نسخة اختفت. الاستثناء لا يتراجع عمّا نُفّذ قبله."),
                dict(change="وضعنا `raise` داخل حلقة البحث", code='''\
def find(loans, wanted):
    for loan in loans:
        if loan == wanted:
            return loan
        raise LookupError(wanted)

try:
    print(find(["A", "B"], "B"))
except LookupError as error:
    print("not found:", error)''', text="`B` موجودة، لكن الدالة استسلمت بعد العنصر الأول. مكان `raise` بعد انتهاء الحلقة."),
                dict(change="التقطنا الصنف الأب قبل الابن", prelude="library_core", code='''\
try:
    raise BookUnavailable("ISBN-1")
except LibraryError:
    print("general handler")
except BookUnavailable:
    print("specific handler")''', text="أول فرع مطابق يفوز، والفرع المتخصص لا يُنفَّذ أبداً."),
            ]),
            h("لماذا استثناءات مخصصة؟"),
            p("`LibraryError` أب لثلاثة استثناءات. المستدعي يستطيع التقاط الكل بسطر واحد، أو التعامل مع كل حالة على حدة. أما العضو أو الكتاب غير المعروف فيرفع `ValueError` العادية، ولذلك `except LibraryError` **لا** يلتقطه."),
            dict(type="code", title="رسالة الاستثناء تأتي من super().__init__", source="صفحة 9", prelude="library_core", code='''\
error = AlreadyBorrowed("S001", "ISBN-1")
print(error)
print(isinstance(error, LibraryError), isinstance(error, ValueError))
'''),
            h("الإرجاع خطوة بخطوة"),
            bullets("تبحث `return_book` عن إعارة **نشطة** للعضو والكتاب معاً. الإعارات القديمة تُتخطى لأن `is_active` خاطئة.",
                    "تضع `returned_on`، ثم تعيد النسخة إلى الكتاب، ثم تعيد كائن الإعارة.",
                    "إذا انتهت الحلقة دون نتيجة تُرفع `LoanNotFound`. إرجاع الكتاب مرتين يقع هنا."),
            callout("trap", "عند تحقق أكثر من سبب للرفض، لا تبحث عن السبب «المنطقي». ابحث عن أول `raise` يصل إليه التنفيذ."),
            dict(type="check", question="عضو غير مسجل يطلب كتاباً غير موجود. ما الرسالة؟",
                 options=["`unknown member: ...`", "`unknown book: ...`", "الرسالتان معاً"], answer=0,
                 feedback=["صحيح. فحص العضو يسبق فحص الكتاب، والدالة تتوقف عند أول `raise`.", "هذا الفحص يأتي ثانياً، ولن نصل إليه.", "لا يمكن رفع استثناءين من سطرين متتاليين، فالأول ينهي التنفيذ."]),
            practice("out-06", "out-07", "mcq-06", "bug-04", "bug-09", "bug-11", "wr-08"),
        ],
    ),
    # ================================================================== 10
    dict(
        id="testing", title="اختبارات تحمي السلوك", minutes=10, topics=["testing"],
        goal="أن تقرأ اختبار `unittest` وتكتب واحداً يكشف خطأً حقيقياً.",
        blocks=[
            dict(type="analogy", title="ميزان الصيدلية",
                 text="قبل كل يوم عمل يضع الصيدلاني ثقلاً معروفاً وزنه 100 غرام. إذا قرأ الميزان 100 فهو سليم. لو استخدم تفاحة عشوائية كل يوم لما عرف إن كان الخطأ من الميزان أم من التفاحة. الثقل المعروف هو التاريخ الثابت في اختبارك.",
                 pairs=[["الثقل المعروف", "`date(2026, 10, 1)`"], ["التفاحة العشوائية", "`date.today()`"], ["القراءة المتوقعة", "`assertEqual(..., 2.5)`"]]),
            dict(type="code", title="الاختبارات تعمل بترتيب أبجدي وببداية نظيفة", prelude="library", code='''\
import io
import unittest

class LibraryTest(unittest.TestCase):
    def setUp(self) -> None:                      # قبل كل اختبار
        self.library = Library()
        self.library.add_book(Book("ISBN-1", "Clean Code", "Robert C. Martin", 1))
        self.library.add_member(Member("S001", "Lina", MemberType.STUDENT, "lina@example.com"))

    def test_return_without_loan_raises(self) -> None:
        with self.assertRaises(LoanNotFound):
            self.library.return_book("S001", "ISBN-1", date(2026, 10, 10))

    def test_overdue_fine_is_computed(self) -> None:
        loan = self.library.borrow("S001", "ISBN-1", date(2026, 10, 1))
        self.assertEqual(loan.due_on, date(2026, 10, 15))
        self.assertEqual(loan.fine(0.5, date(2026, 10, 20)), 2.5)

names = unittest.defaultTestLoader.getTestCaseNames(LibraryTest)
print(*names, sep="\\n")
suite = unittest.defaultTestLoader.loadTestsFromTestCase(LibraryTest)
result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
print("ran", result.testsRun, "ok" if result.wasSuccessful() else "FAILED")
''', source="test_library.py، صفحة 11-12، مختصر", note="الأسطر الأخيرة تشغّل الاختبارات داخل الصفحة. في مشروعك استخدم `python -m unittest -v test_library.py`."),
            table(["الأداة", "ماذا تثبت؟"],
                  ["`assertEqual(a, b)`", "القيمتان متساويتان"],
                  ["`assertTrue(x)`", "القيمة المنطقية صحيحة"],
                  ["`with assertRaises(E):`", "الكتلة ترفع `E`. إذا لم ترفع شيئاً **يفشل** الاختبار"],
                  ["`setUp`", "تجهيز جديد قبل كل اختبار"]),
            callout("why", "الاختبار الجيد يصف سلوكاً لا تفاصيل. اختبارات المحاضرة تستدعي `library.book(\"ISBN-1\")` ولا تلمس `library._books`، فلو تغيّر القاموس إلى قاعدة بيانات تبقى الاختبارات صالحة."),
            dict(type="whatif", title="ماذا لو كان الاختبار ضعيفاً؟", items=[
                dict(change="اختبرنا يوماً بعيداً عن الحد فقط", code='''\
from datetime import date

due = date(2026, 10, 15)
correct = lambda today: today > due
broken = lambda today: today >= due

far, edge = date(2026, 10, 25), date(2026, 10, 15)
print("day 25:", correct(far), broken(far))
print("day 15:", correct(edge), broken(edge))''', text="في يوم 25 النسختان متطابقتان، فالاختبار لا يرى الخطأ. يوم الاستحقاق وحده يفضحه."),
                dict(change="نسينا البادئة `test` في الاسم", code='''\
import unittest

class LoanTest(unittest.TestCase):
    def due_day(self):
        self.fail("this never runs")

suite = unittest.defaultTestLoader.loadTestsFromTestCase(LoanTest)
print("collected:", suite.countTestCases())''', text="صفر اختبارات، ولا رسالة فشل. النجاح هنا وهمي."),
            ]),
            callout("trap", "`assertRaises` لا تستقبل نتيجة الاستدعاء. كتابة `self.assertRaises(ValueError, Square(0))` تنفّذ `Square(0)` قبل الدخول إليها فينفجر الاستثناء خارجها. الصحيح: `self.assertRaises(ValueError, Square, 0)` أو صيغة `with`."),
            dict(type="check", question="اختبار يستعير كتاباً دون تمرير `today`، ثم يتوقع `loan.due_on == date(2026, 10, 15)`. ما المشكلة؟",
                 options=["لن يعمل أبداً", "ينجح في يوم واحد فقط من السنة", "ينجح دائماً لأن LOAN_DAYS ثابتة"], answer=1,
                 feedback=["سينجح إذا شُغّل في 1 تشرين الأول 2026 تحديداً، وهذا أسوأ لأنه يوهمك بالصحة.", "صحيح. الاختبار غير حتمي: نتيجته تعتمد على يوم التشغيل لا على الكود.", "المدة ثابتة لكن نقطة البداية هي تاريخ التشغيل."]),
            practice("out-15", "mcq-09", "wr-13"),
        ],
    ),
    # ================================================================== 11
    dict(
        id="challenges", title="تحديات المحاضرة وقراراتها", minutes=9, topics=["relations", "polymorphism", "dataclass"],
        goal="أن تملك إجابة مبررة لكل تحدٍّ في صفحة 13.",
        blocks=[
            p("صفحة 13 من المحاضرة تطرح خمس مهام دون حلول. هذه طريقة التفكير في كل منها، مع التمرين المقابل في الموقع إن وُجد."),
            h("المهمة 1: هل يرث `EBook` من `Book`؟"),
            p("جرّب جملة «هو نوع من» على **السلوك** وليس على الاسم. `Book` يعد بأن له نسخاً تنقص وتعود. الملف الرقمي لا تنقص نسخه، فإذا ورث سيضطر إلى تعطيل `borrow_copy` أو الكذب في `available_copies`."),
            dict(type="code", title="أب مشترك صغير بدل وراثة قسرية", code='''\
from abc import ABC, abstractmethod

class LibraryItem(ABC):
    def __init__(self, isbn, title):
        self.isbn, self.title = isbn, title

    @property
    @abstractmethod
    def is_available(self) -> bool: ...

class PrintedBook(LibraryItem):
    def __init__(self, isbn, title, copies):
        super().__init__(isbn, title)
        self.copies = copies

    @property
    def is_available(self):
        return self.copies > 0

class EBook(LibraryItem):
    def __init__(self, isbn, title, file_size, download_url):
        super().__init__(isbn, title)
        self.file_size, self.download_url = file_size, download_url

    @property
    def is_available(self):
        return True

for item in (PrintedBook("1", "Clean Code", 0), EBook("2", "Fluent Python", 12.5, "https://example.com/2")):
    print(item.title, item.is_available)
''', note="هذا أحد التصاميم الممكنة وليس الإجابة الوحيدة. المهم أن يكون تبريرك مبنياً على السلوك المشترك فعلاً."),
            h("المهمة 2: قائمة الانتظار"),
            p("الحجز يربط عضواً بكتاب لفترة، فهو كيان مستقل يشير إليهما بالمعرّف مثل `Loan`. الطابور: أول من حجز أول من يُبلَّغ، أي `append` للإضافة و `pop(0)` للأخذ."),
            h("المهمة 3: `if/elif` أم سياسات؟"),
            p("الشرط أقصر عند وجود حالتين ثابتتين. عندما تزداد الأنواع أو تتعقد القواعد تصبح السياسات أفضل: كل قاعدة في صنف يُختبر وحده، وإضافة نوع لا تفتح الدالة القديمة."),
            h("المهمة 4: `Loan` تركيب أم ارتباط مع `Library`؟"),
            p("نموذج إجابة من ثلاث جمل: **العلاقة تركيب.** تُنشأ الإعارة داخل `borrow` ولا طريقة عامة لإدخال إعارة من الخارج. ولا معنى لسجل إعارة دون المكتبة التي أصدرته، فحياته مرتبطة بها."),
            h("المهمة 5: `Book` داخل `set`"),
            dict(type="code", title="ما الذي يحدث عندما تتغير التجزئة؟", code='''\
class Book:
    def __init__(self, isbn, copies):
        self.isbn, self.copies = isbn, copies

    def __eq__(self, other):
        return (self.isbn, self.copies) == (other.isbn, other.copies)

    def __hash__(self):
        return hash((self.isbn, self.copies))   # خطأ: حقل متغيّر داخل التجزئة

book = Book("ISBN-1", 3)
shelf = {book}
print(book in shelf)
book.copies = 2
print(book in shelf, len(shelf))
''', note="الكتاب ما زال في المجموعة لكنها لا تجده، لأنها تبحث في الخانة التي تحددها التجزئة الجديدة. الحل: التجزئة والمساواة بـ `isbn` فقط، وعدم تغيير `isbn` بعد الإضافة."),
            dict(type="check", question="لماذا لا نجعل `Book` مجمّداً `frozen=True` لحل المهمة 5؟",
                 options=["لأن المجمّد لا يدخل `set`", "لأن `borrow_copy` تحتاج إلى تعديل `available_copies`", "لأن `frozen` تمنع `__post_init__`"], answer=1,
                 feedback=["العكس هو الصحيح، المجمّد قابل للتجزئة.", "صحيح. التجميد يمنع تغيير عدد النسخ، وهو جوهر الصنف.", "`__post_init__` تعمل مع المجمّد، كما في كل أشكال المحاضرة. لكنها لا تستطيع الإسناد المباشر إلى الحقول."]),
            practice("wr-10", "wr-11", "wr-12"),
        ],
    ),
    # ================================================================== 12
    dict(
        id="review", title="ورقة ليلة الامتحان", minutes=8, topics=["encapsulation", "dataclass", "abstraction", "polymorphism", "relations", "dates", "exceptions", "testing"],
        goal="أن تراجع كل الفخاخ في مكان واحد قبل دخول القاعة.",
        blocks=[
            h("أسئلة استنتاج الخرج"),
            table(["ترى في الكود", "انتبه إلى"],
                  ["`:.2f`", "منزلتان دائماً، مع تقريب: `9` تصبح `9.00`"],
                  ["`print(value)` دون تنسيق", "`int` يبقى دون فاصلة، وأي `float` في الجمع يحوّل الناتج كله"],
                  ["`round(x, 2)`", "تحذف الأصفار الزائدة عند الطباعة: `2.5` وليس `2.50`"],
                  ["`type(self).__name__`", "اسم الصنف الفعلي، لا اسم الأب"],
                  ["`try` داخل حلقة", "الحلقة تستمر بعد معالجة الاستثناء"],
                  ["`try` حول حلقة", "الحلقة تنتهي عند أول استثناء"],
                  ["`tuple(self._list)`", "لقطة لا تتحدث لاحقاً"],
                  ["كائن أُضيف إلى مكانين", "تعديله يظهر في المكانين"]),
            h("أسئلة تصحيح الأخطاء: قائمة الفحص"),
            bullets("هل فوق الصنف `@dataclass`؟ هل `@property` في مكانها؟",
                    "هل يرث الصنف المجرد من `ABC`؟ هل أسماء الدوال مطابقة للعقد حرفياً؟",
                    "هل استدعى الابن `super().__init__`؟",
                    "`<` أم `<=`؟ جرّب القيمة الحدّية بيدك.",
                    "`is None` أم `not x`؟ جرّب الصفر.",
                    "هل يوجد تعديل قبل فحص؟ هل `raise` أو `return` داخل الحلقة بالخطأ؟",
                    "هل القائمة معرّفة على مستوى الصنف؟",
                    "هل فرع `except` العام يسبق المتخصص؟"),
            h("أسئلة الكتابة: قبل أن تسلّم"),
            bullets("كتبت `self` في كل دالة، والنقطتين بعد كل `def` و `if` و `class`.",
                    "الفحوص أولاً، ثم التعديل، ثم `return`.",
                    "رفعت استثناءً ولم تطبع رسالة، إلا إذا طُلبت الطباعة.",
                    "عالجت الحالة الفارغة: قائمة فارغة، صفر، `None`.",
                    "المسافات البادئة واضحة على الورق. ارسم خطاً عمودياً خفيفاً إن لزم."),
            h("تعريفات بجملة واحدة"),
            table(["المصطلح", "الجملة"],
                  ["التغليف", "الحالة في الداخل، والتعامل معها عبر دوال تحمي القواعد"],
                  ["التجريد", "تحديد ما يجب فعله وترك كيفية فعله للأبناء"],
                  ["الوراثة", "«هو نوع من»، وليست وسيلة لنسخ الكود"],
                  ["تعدد الأشكال", "الرسالة نفسها، وسلوك يحدده النوع الفعلي"],
                  ["ثابت الكائن (invariant)", "شرط يبقى صحيحاً منذ الإنشاء، مثل ضلع موجب"],
                  ["OCP", "أضف سلوكاً بصنف جديد دون تعديل الكود الموجود"],
                  ["اختبار حتمي", "المدخلات نفسها تعطي النتيجة نفسها في أي يوم"],
                  ["تقليل الاقتران", "صنف يعرف عن غيره أقل ما يحتاج، مثل معرّف بدل كائن"]),
            callout("note", "إذا وجدت في ورقة الامتحان الكود المطبوع نفسه بما فيه من نقص، فأجب عن المطلوب واذكر النقص في سطر. ما عُرض في الشرح كـ «خطأ في الملف الأصلي» يساعدك على كتابة هذا السطر.", "عن أخطاء الملف الأصلي"),
            dict(type="check", question="كود فيه `except Exception` ثم `except ValueError`، ورُفع `ValueError`. أي فرع يعمل؟",
                 options=["`ValueError` لأنه أدق", "`Exception` لأنه أول مطابق", "كلاهما بالترتيب"], answer=1,
                 feedback=["Python لا يبحث عن الأدق.", "صحيح. أول تطابق من الأعلى يفوز.", "فرع واحد فقط يُنفَّذ."]),
        ],
    ),
]

# التحقق من جدول «خط زمني للحفظ» في قسم loan: يقارن البناء هذه الصفوف بناتج Python.
TIMELINE_CHECK = dict(code="from dataclasses import dataclass\nfrom datetime import date\n\n\n" + LOAN_CLASS + '''
loan = Loan("I", "S", date(2026, 10, 1), date(2026, 10, 15))
for day in (14, 15, 16, 20):
    today = date(2026, 10, day)
    print(loan.is_overdue(today), loan.days_overdue(today), loan.fine(0.5, today))
loan.returned_on = today
print(loan.is_overdue(today), loan.days_overdue(today), loan.fine(0.5, today))
''', section="loan", table=0)
