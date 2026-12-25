"""أسئلة الأتمتة العشرة للجلسة الأولى — منقولة حرفياً من بنك الدكتور.

المصدر: software-engineering-3-mcq-bank.pdf، الصفحات 1-3، ومفتاح الإجابات صفحة 20.
القاعدة: text / code / options / answer / key_reason نصوص أصلية لا تُعدَّل.
أما explain و why_not و note فهي إضافات الموقع وتُعرض للطالب على أنها كذلك.

verify: كود يُنفَّذ أثناء البناء، ويجب أن يطبع نص الخيار الصحيح (للأسئلة القابلة للتنفيذ).
"""

LIBRARY_SETUP = '''\
library = Library()
library.add_book(Book("ISBN-1", "Clean Code", "Robert C. Martin", 1))
library.add_member(Member("S001", "Lina", MemberType.STUDENT, "lina@example.com"))
'''

MCQ = [
    dict(
        id="mcq-01", number=1, page=1, topics=["dataclass"],
        text="صنف `Square` يرفض في مُنشئه أي ضلع غير موجب برفع `ValueError`. ما فائدة وضع هذا الفحص عند الإنشاء بدل داخل `area()`؟",
        options=["يمنع كائناً بحالة باطلة", "لأن `area()` لا تُستدعى أبداً", "لتسريع حساب المساحة", "لأن الوراثة تفرض ذلك"],
        answer=0,
        key_reason="التحقق عند الإنشاء يحمي ثابت الكائن (invariant): لا يوجد مربع بحالة باطلة أصلاً، فلا تحتاج كل دالة لاحقة إلى إعادة الفحص.",
        explain="لو وُضع الفحص داخل `area()` لأمكن إنشاء `Square(-3)` وتخزينه في `Drawing` ثم استدعاء `perimeter()` عليه والحصول على `-12` دون أي إنذار. الفحص في `__post_init__` يوقف المشكلة عند مصدرها، في السطر الذي مرّر القيمة الخاطئة.",
        why_not=[None, "`area()` تُستدعى فعلاً داخل `describe()` و `total_area()`.", "الفحص لا علاقة له بالسرعة، بل يضيف مقارنة عند الإنشاء.", "الوراثة من `Shape` تفرض وجود `area` و `perimeter` فقط، ولا تفرض أي تحقق من القيم."],
    ),
    dict(
        id="mcq-02", number=2, page=1, topics=["polymorphism"],
        text="أضفنا الأشكال الأربعة إلى رسم واحد ثم طبعنا المساحة الكلية. ما الناتج؟",
        code='''\
drawing = Drawing("demo")
for shape in (Square(4), Rectangle(3, 5), Circle(2), Triangle(3, 4, 5)):
    drawing.add(shape)
print(f"Total area = {drawing.total_area():.2f}")''',
        options=["`Total area = 55.57`", "`Total area = 43.57`", "`Total area = 49.56`", "`Total area = 49.57`"],
        answer=3,
        key_reason="`total_area` يجمع `shape.area()` عبر تعدد الأشكال: 16 + 15 + 12.57 + 6 = 49.57 دون أن يعرف `Drawing` نوع كل شكل.",
        explain="المربع 16، المستطيل 15، الدائرة `π × 2²` أي 12.566...، والمثلث القائم 3-4-5 مساحته 6. المجموع 49.566... والتنسيق `:.2f` **يقرّب** ولا يقصّ، فيصبح 49.57.",
        why_not=["ينتج عن حساب مساحة المثلث 12 (أي 3 × 4) ونسيان القسمة على 2.", "ينتج عن نسيان مساحة المثلث كلياً.", "ينتج عن قصّ المنازل العشرية بدل تقريبها.", None],
        verify=dict(prelude="shapes", code='''\
drawing = Drawing("demo")
for shape in (Square(4), Rectangle(3, 5), Circle(2), Triangle(3, 4, 5)):
    drawing.add(shape)
print(f"Total area = {drawing.total_area():.2f}")'''),
    ),
    dict(
        id="mcq-03", number=3, page=1, topics=["dataclass"],
        text="صنف `Triangle` يرفع `ValueError` في مُنشئه إذا لم تتحقق متباينة المثلث. أي إنشاء يُرفض؟",
        options=["`Triangle(1, 2, 5)`", "`Triangle(3, 4, 5)`", "`Triangle(2, 2, 3)`", "`Triangle(5, 5, 5)`"],
        answer=0,
        key_reason="1 + 2 = 3 لا يزيد على 5 فلا يتشكل مثلث، أما البقية فتحقق المتباينة؛ والفحص عند الإنشاء يمنع وجود كائن باطل.",
        explain="الشرط في الكود هو `a + b <= c` (وكذلك الترتيبان الآخران). اختصار الورقة: اجمع **أصغر ضلعين** وقارن مع الأكبر، ويُقبل المثلث فقط إذا كان المجموع أكبر تماماً. لهذا يُرفض أيضاً `Triangle(1, 2, 3)` بسبب علامة المساواة.",
        why_not=[None, "3 + 4 = 7 وهو أكبر من 5.", "2 + 2 = 4 وهو أكبر من 3.", "5 + 5 = 10 وهو أكبر من 5، والمثلث متساوي الأضلاع."],
        verify=dict(prelude="shapes", code='''\
for args in ((1, 2, 5), (3, 4, 5), (2, 2, 3), (5, 5, 5)):
    try:
        Triangle(*args)
    except ValueError:
        print(f"Triangle{args}")'''),
    ),
    dict(
        id="mcq-04", number=4, page=2, topics=["dates"],
        text="مدة الإعارة 14 يوماً، والغرامة = أيام التأخير × السعر اليومي. ما ناتج تنفيذ السطرين التاليين؟",
        code='''\
loan = library.borrow("S001", "ISBN-1", date(2026, 10, 1))
print(loan.fine(0.5, date(2026, 10, 20)))''',
        options=["`10.0`", "`9.5`", "`2.5`", "`0`"],
        answer=2,
        key_reason="الاستحقاق `due_on` هو 15-10-2026، والتأخير 5 أيام، والغرامة 5 × 0.5 = 2.5، كما في اختبار `test_overdue_fine_is_computed`.",
        explain="الخطوة التي يخطئ فيها كثيرون هي نقطة البداية: التأخير يُحسب من **تاريخ الاستحقاق** (15) وليس من تاريخ الإعارة (1).",
        why_not=["يساوي 20 × 0.5: استخدام رقم اليوم مباشرة.", "يساوي 19 × 0.5: العدّ من تاريخ الإعارة بدل الاستحقاق.", None, "اليوم 20 بعد 15 والإعارة نشطة، فالغرامة ليست صفراً."],
        verify=dict(prelude="library", code=LIBRARY_SETUP + '''\
loan = library.borrow("S001", "ISBN-1", date(2026, 10, 1))
print(loan.fine(0.5, date(2026, 10, 20)))'''),
    ),
    dict(
        id="mcq-05", number=5, page=2, topics=["dates"],
        text="الإعارة تُعد متأخرة فقط إذا كانت نشطة (لم تُرجع) وتجاوز اليوم تاريخ الاستحقاق 15-10-2026. ما قيمة `loan.is_overdue(date(2026, 10, 25))` بعد السطرين التاليين؟",
        code='''\
loan = library.borrow("S001", "ISBN-1", date(2026, 10, 1))
library.return_book("S001", "ISBN-1", date(2026, 10, 18))''',
        options=["`None`", "`False`", "`True`", "`ValueError`"],
        answer=1,
        key_reason="الدالة تعيد `self.is_active and today > self.due_on`، وبعد الإرجاع تصبح `returned_on` غير `None` فالإعارة غير نشطة ولا تُعد متأخرة.",
        explain="الكتاب أُعيد متأخراً فعلاً (18 بعد 15)، لكن السؤال عن الحالة **الآن**. بما أن `is_active` أصبحت `False` فإن `and` تتوقف عندها وتعيد `False` دون النظر إلى التاريخ. لاحظ أن الإرجاع عدّل الكائن نفسه الذي يشير إليه المتغير `loan`.",
        why_not=["التعبير `and` هنا طرفاه منطقيان، فلا ينتج `None`.", None, "صحيح لو لم يُرجَع الكتاب؛ شرط النشاط هو الفخ هنا.", "الدالة لا ترفع أي استثناء."],
        verify=dict(prelude="library", code=LIBRARY_SETUP + '''\
loan = library.borrow("S001", "ISBN-1", date(2026, 10, 1))
library.return_book("S001", "ISBN-1", date(2026, 10, 18))
print(loan.is_overdue(date(2026, 10, 25)))'''),
    ),
    dict(
        id="mcq-06", number=6, page=2, topics=["exceptions"],
        text="للكتاب نسخة واحدة استعارها العضو S001، ثم طلبها مرة ثانية. وفق ترتيب الفحص التالي داخل `borrow`، أي استثناء يُرفع؟",
        code='''\
if self._has_active_loan(member_id, isbn): raise AlreadyBorrowed()
book.borrow_copy()  # raises BookUnavailable if no copies left''',
        options=["`AlreadyBorrowed`", "`ValueError`", "`LoanNotFound`", "`BookUnavailable`"],
        answer=0,
        key_reason="في `borrow` يُفحص تكرار الإعارة للعضو نفسه قبل `book.borrow_copy()`، لذلك يُرفع `AlreadyBorrowed` وليس `BookUnavailable`.",
        explain="الشرطان متحققان معاً: العضو لديه إعارة نشطة، والنسخ المتاحة صفر. الذي يحسم الإجابة هو **الترتيب**: أول `raise` يُنفَّذ ينهي الدالة، فلا يصل التنفيذ إلى السطر الثاني.",
        why_not=[None, "`ValueError` يُرفع لعضو أو كتاب غير معروف، وكلاهما موجود هنا.", "`LoanNotFound` يخص `return_book`.", "يصبح صحيحاً لو عكسنا السطرين، أو لو كان الطالب للنسخة عضواً آخر."],
        note="كود السؤال مختصر عن كود المحاضرة: لا توجد في المحاضرة دالة باسم `_has_active_loan`، ومُنشئ `AlreadyBorrowed` فيها يتطلب `member_id` و `isbn`، فلو كُتب `raise AlreadyBorrowed()` حرفياً مع ذلك الصنف لرُفع `TypeError`. المقصود في السؤال هو ترتيب الفحص، والإجابة الرسمية تبقى أ.",
        verify=dict(prelude="library", code=LIBRARY_SETUP + '''\
library.borrow("S001", "ISBN-1", date(2026, 10, 1))
try:
    library.borrow("S001", "ISBN-1", date(2026, 10, 2))
except Exception as error:
    print(type(error).__name__)'''),
    ),
    dict(
        id="mcq-07", number=7, page=2, topics=["polymorphism", "abstraction"],
        text="لماذا يصل `Drawing.total_area` إلى مساحة كل شكل عبر `shape.area()` دون أن يفحص نوع الشكل؟",
        options=["لاعتماد العميل على العقد", "لأن Drawing ينشئ الأشكال بنفسه", "لأن المساحة مخزنة مسبقاً", "لأن Drawing يرث من Shape"],
        answer=0,
        key_reason="تعدد الأشكال: الرسالة نفسها تعطي سلوكاً مختلفاً حسب النوع الفعلي، والعميل يعتمد على العقد (`Shape`) لا على النوع الملموس.",
        explain="«العميل» هنا هو `Drawing` لأنه من يستخدم الأشكال. يكفيه أن كل عنصر يلبّي `area()`، وPython يختار التنفيذ المناسب عند الاستدعاء. النتيجة العملية: إضافة `Pentagon` لا تتطلب أي تعديل في `Drawing`.",
        why_not=[None, "الأشكال تُنشأ خارجه وتصل إليه عبر `add`.", "المساحة تُحسب عند كل استدعاء لـ `area()`.", "`Drawing` يحتوي أشكالاً وليس شكلاً، ولا توجد وراثة بينهما."],
    ),
    dict(
        id="mcq-08", number=8, page=2, topics=["relations"],
        text="ما العلاقة بين `Drawing` والأشكال وفق أثرها في الكود؟",
        code='''\
def add(self, shape: Shape) -> None:
    self._shapes.append(shape)''',
        options=["تركيب (Composition)", "اعتماد (Dependency)", "تحقيق (Realization)", "تجميع (Aggregation)"],
        answer=3,
        key_reason="`Drawing` لا ينشئ الأشكال بل يستقبلها عبر `add`، ويمكن إعادة استخدام الشكل في رسم آخر، وهذا تجميع.",
        explain="اسأل سؤالين عن أي كود: **من ينشئ الجزء؟** هنا الخارج، فليس تركيباً. **هل يُحفظ في حقل؟** نعم في `self._shapes`، فليس اعتماداً مؤقتاً. جزء يأتي من الخارج ويُحفظ مع بقائه مستقلاً = تجميع.",
        why_not=["التركيب يعني أن الكل ينشئ الجزء ويدير حياته، مثل إنشاء `Loan` داخل `Library.borrow`.", "الاعتماد استخدام مؤقت دون حفظ، أما هنا فالشكل يُخزَّن في القائمة.", "التحقيق علاقة بين صنف وواجهة، مثل `Square` مع `Shape`.", None],
    ),
    dict(
        id="mcq-09", number=9, page=3, topics=["testing"],
        text="لماذا تمرر اختبارات المكتبة تواريخ ثابتة مثل `date(2026, 10, 1)` إلى `borrow` بدل الاعتماد على تاريخ اليوم؟",
        options=["لتسريع حساب الغرامة", "لأن date.today غير مدعوم", "لتغيير مدة الإعارة", "ليصبح الاختبار حتمياً"],
        answer=3,
        key_reason="المحاضرة: تُستخدم تواريخ ثابتة بدل `date.today()` لجعل الاختبار حتمياً لا يتغير بتغير اليوم.",
        explain="«حتمي» تعني: المدخلات نفسها تعطي النتيجة نفسها في كل تشغيل. اختبار يعتمد على `date.today()` قد ينجح اليوم ويفشل بعد أسبوعين دون أن يتغير الكود. المعامل `today` في `borrow` و `fine` موجود أصلاً لإتاحة هذا التثبيت.",
        why_not=["سرعة الحساب نفسها في الحالتين.", "`date.today()` مدعومة، وهي القيمة المستخدمة عندما لا نمرر `today`.", "مدة الإعارة يحددها `LOAN_DAYS` لا تاريخ البداية.", None],
    ),
    dict(
        id="mcq-10", number=10, page=3, topics=["relations"],
        text="لماذا يحمل `Loan` الحقلين `book_isbn` و `member_id` بدل مراجع كاملة إلى `Book` و `Member`؟",
        options=["لتقليل الاقتران بين الكائنات", "لجعل Loan غير قابل للتغيير", "لتسريع حساب الغرامة اليومية", "لمنع تكرار ISBN داخل المكتبة"],
        answer=0,
        key_reason="الإشارة بالمعرّف تقلل الاقتران، لكنها تفرض على Library التحقق من وجود الكتاب والعضو.",
        explain="`Loan` لا يحتاج معرفة أي شيء عن بنية `Book` أو `Member`، فتغييرهما لا يمسّه. الثمن: وجود `book_isbn` لا يضمن وجود الكتاب، لذلك يبدأ `borrow` بفحص العضو والكتاب قبل إنشاء الإعارة.",
        why_not=[None, "`Loan` معرّف بـ `@dataclass` دون `frozen`، ويتغير فعلاً حقله `returned_on` عند الإرجاع.", "حساب الغرامة يعتمد على التواريخ فقط.", "منع التكرار مسؤولية `add_book` التي تفحص مفاتيح القاموس."],
    ),
]
