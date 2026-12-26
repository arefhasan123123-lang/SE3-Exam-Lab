"""استنتاج الخرج — المحاضرة 2. قواعد الكتابة مشروحة في content/lecture01/outputs.py."""

from ..helpers import step

OUTPUTS = [
    dict(
        id="l2-out-01", title="رحلة الطلب بين الطبقات", level=1, topics=["layers"],
        code='''\
class Repository:
    def find(self, code):
        print("repo: find", code)  #@find
        return {"CS101": 2}.get(code)

class Service:
    def __init__(self, repository):
        self.repository = repository

    def seats(self, code):
        print("service: start")  #@start
        seats = self.repository.find(code)  #@call
        if seats is None:
            raise LookupError(code)  #@raise
        print("service: end")  #@end
        return seats

def handle(service, code):
    try:
        return 200, service.seats(code)  #@ok
    except LookupError:
        return 404, None  #@nf

service = Service(Repository())
print(handle(service, "<<a>>"))  #@p1
print(handle(service, "<<b>>"))  #@p2
''',
        variants=[dict(a="CS101", b="CS999"), dict(a="CS404", b="CS101")],
        prints_rules=lambda v: (dict(good=[0, 1, 2, 3], miss=[4, 5, 6]) if v["a"] == "CS101" else dict(miss=[0, 1, 2], good=[3, 4, 5, 6])),
        steps=[
            dict(at=["start", "find", "end", "ok"], prints="good", text="المقرر CS101: الطلب ينزل من العرض إلى الخدمة إلى المستودع، ثم تعود القيمة صعوداً. سطر `service: end` يُطبع بعد عودة المستودع، وتُطبع النتيجة كـ tuple فيه رقمان."),
            dict(at=["start", "find", "raise", "nf"], prints="miss", text="المقرر غير الموجود: `get` تعيد `None`، فترفع الخدمة `LookupError` ولا يُطبع `service: end`. طبقة العرض وحدها تحوّل الاستثناء إلى 404."),
        ],
        trap="`print` لنتيجة `handle` تطبع الأقواس والفاصلة لأن القيمة المعادة `tuple`: ‏`(200, 2)`.",
    ),
    dict(
        id="l2-out-02", title="ما الذي ينقص الطالب؟", level=1, topics=["domain", "rules"], prelude="domain",
        code='''\
course = Course("CS300", "Compilers", 5, frozenset({"CS201", "CS110", "CS150"}))
student = Student("S1", "Lina", frozenset({<<done>>}))

missing = set(course.prerequisites) - set(student.completed_courses)  #@diff
extra = set(student.completed_courses) - set(course.prerequisites)
print(len(missing), sorted(extra))  #@p1
if missing:
    error = PrerequisiteNotMet(missing)  #@err
    print(error)  #@p2
    print(isinstance(error, DomainError), sorted(error.missing)[0])  #@p3
''',
        variants=[dict(done='"CS150", "CS900"'), dict(done='"CS201", "CS110", "CS777", "CS100"')],
        derive=lambda v: (lambda d, need: dict(m=len(need - d), miss="، ".join(sorted(need - d)), extra="، ".join(sorted(d - need)), first=sorted(need - d)[0]))(
            set(eval("[" + v["done"] + "]")), {"CS201", "CS110", "CS150"}),
        steps=[
            step("diff p1", "الناقص هو المطلوب ناقص المنجز: <<miss>>، وعدده <<m>>. أما الطرح المعاكس فيعطي ما أنجزه الطالب ولا يطلبه المقرر: <<extra>>. الدالة `sorted` تعيد قائمة فتظهر الأقواس المربعة.", [0]),
            step("err p2", "المُنشئ يبني الرسالة بترتيب أبجدي بفضل `sorted(missing)`، ولولاه لتغيّر الترتيب بين تشغيل وآخر لأن `set` غير مرتبة.", [1]),
            step("p3", "الاستثناء من عائلة `DomainError`، ويحتفظ بالمجموعة كحقل `missing` كي تستخدمها الواجهة دون تحليل نص الرسالة. أول عنصر أبجدياً <<first>>.", [2]),
        ],
        trap="`A - B` ليست `B - A`. اقرأ الطرف الأول على أنه «ما أبحث فيه».",
    ),
    dict(
        id="l2-out-03", title="خمس محاولات تسجيل", level=2, topics=["rules"], prelude="service",
        code='''\
service = sample_service()

def attempt(student_id, course_code):
    try:
        registration = service.register(student_id, course_code)
        print("id", registration.registration_id)  #@ok
    except DomainError as error:
        print(type(error).__name__)  #@err

attempt("S2", "CS102")  #@a1
attempt("S1", "CS102")  #@a2
attempt("S3", "CS102")  #@a3
attempt("S1", "CS102")  #@a4
attempt("S9", "CS102")  #@a5
print(len(service.list_for_course("CS102")))  #@end
''',
        steps=[
            step("a1 err", "S2 لم ينجز أي مقرر، و CS102 يتطلب CS101. المقعد شاغر، لكن فحص المتطلبات يسبق السعة.", [0]),
            step("a2 ok", "S1 أنجز CS101، فينجح ويأخذ المعرّف 1.", [1]),
            step("a3 err", "S3 يحقق المتطلبات، لكن سعة CS102 مقعد واحد وقد شُغل.", [2]),
            step("a4 err", "S1 مسجل أصلاً، والمقرر ممتلئ أيضاً. فحص التكرار يسبق السعة فتظهر الرسالة الأدق.", [3]),
            step("a5 err", "الطالب غير موجود، وهذا أول فحص في الدالة، فلا نصل إلى أي فحص آخر.", [4]),
            step("end", "المحاولات الفاشلة لا تضيف شيئاً، فالمسجل واحد.", [5]),
        ],
        trap="رتّب الفحوص على الهامش قبل أن تجيب: الطالب، المقرر، التكرار، المتطلبات، السعة.",
    ),
    dict(
        id="l2-out-04", title="من يملك المعرّف؟", level=2, topics=["domain", "contracts"], prelude="service",
        code='''\
repo = InMemoryRegistrationRepository()
day = date(2026, 10, 1)
mine = Registration("S1", "CS101", day)
stored = repo.add(mine)  #@add
print(mine.registration_id, stored.registration_id, mine == stored)  #@p1

repo.add(Registration("S2", "CS101", day))
repo.delete("S2", "CS101")  #@del
last = repo.add(Registration("S3", "CS101", day))  #@add3
print(last.registration_id, len(repo.list_for_course("CS101")))  #@p2

try:
    mine.registration_id = 7  #@set
except AttributeError as error:
    print(type(error).__name__)  #@p3
print(repo.find("S1", "CS101") is stored, repo.find("S1", "CS101") is mine)  #@p4
''',
        steps=[
            step("add p1", "المستودع لا يعدّل كائنك، بل يبني كائناً جديداً يحمل المعرّف. كائنك ما زال `None`، ولذلك المساواة خاطئة: `@dataclass` تقارن كل الحقول بما فيها المعرّف.", [0]),
            step("del add3 p2", "العدّاد يزيد فقط ولا يرجع عند الحذف. أُعطي 1 ثم 2، وحُذف صاحب الرقم 2، والجديد يأخذ 3. الصفوف الباقية اثنان.", [1]),
            step("set p3", "`Registration` مجمّد، فالإسناد يرفع `FrozenInstanceError` التي ترث من `AttributeError`.", [2]),
            step("p4", "`find` تعيد الكائن المخزن نفسه، وهو `stored` وليس الكائن الذي مررته.", [3]),
        ],
        trap="بعد `add` تابع العمل بالقيمة المعادة. استخدام الكائن القديم يعني معرّفاً قيمته `None`.",
    ),
    dict(
        id="l2-out-05", title="خريطة الأخطاء", level=2, topics=["http"], prelude="domain",
        code='''\
class CourseArchived(CourseNotFound):
    pass

class QuotaExceeded(DomainError):
    pass

def status(error):
    if isinstance(error, (StudentNotFound, CourseNotFound, RegistrationNotFound)):  #@nf
        return 404
    if isinstance(error, (AlreadyRegistered, CourseFull, PrerequisiteNotMet)):  #@cf
        return 409
    return 400  #@bad

errors = [CourseFull("x"), CourseArchived("x"), QuotaExceeded("x"), PrerequisiteNotMet({"CS1"})]
print([status(error) for error in errors])  #@p1

for error in errors[:2]:
    try:
        raise error
    except CourseNotFound:
        print("missing")  #@h1
    except DomainError as caught:
        print("rule", status(caught))  #@h2
print(issubclass(CourseArchived, DomainError), CourseArchived in (CourseNotFound,))  #@p2
''',
        steps=[
            step("nf cf bad p1", "الممتلئ 409. المؤرشف يرث من `CourseNotFound`، و `isinstance` تقبل الأبناء فينتج 404. تجاوز الحصة خطأ أعمال لم يُذكر في أي قائمة فيقع في الحالة الأخيرة 400. والمتطلبات 409.", [0]),
            step("h2", "`CourseFull` لا يطابق الفرع الأول، فيلتقطه `DomainError` ويطبع رمزه.", [1]),
            step("h1", "`CourseArchived` ابن `CourseNotFound` فيلتقطه الفرع الأول.", [2]),
            step("p2", "الوراثة متعدية فالقيمة الأولى صحيحة. أما `in` فتقارن بالمساواة لا بالوراثة، والصنفان مختلفان.", [3]),
        ],
        trap="إضافة استثناء أعمال جديد دون تعديل دالة الترجمة تجعله 400 بصمت. راجع القيمة الافتراضية في أسئلة كهذه.",
    ),
    dict(
        id="l2-out-06", title="قائمة ليست قائمتك", level=2, topics=["contracts"], prelude="service",
        code='''\
courses = [Course("CS1", "One", 1), Course("CS2", "Two", 1)]
repo = InMemoryCourseRepository(courses)  #@build
courses.append(Course("CS3", "Three", 1))  #@app
print(len(repo.list()), repo.get("CS3"))  #@p1

regs = InMemoryRegistrationRepository()
regs.add(Registration("S1", "CS1", date(2026, 10, 1)))
view = regs.list_for_course("CS1")  #@view
view.clear()  #@clear
print(len(regs.list_for_course("CS1")), len(view))  #@p2

regs.list_for_student = lambda student_id: regs._rows  #@patch
regs.list_for_student("S1").clear()
print(len(regs.list_for_course("CS1")))  #@p3
''',
        steps=[
            step("build app p1", "المُنشئ يبني قاموساً جديداً من القائمة لحظة الإنشاء. الإضافة اللاحقة إلى `courses` لا تصل إلى المستودع.", [0]),
            step("view clear p2", "`list_for_course` تبني قائمة جديدة في كل استدعاء، فتفريغ `view` لا يمس المخزون.", [1]),
            step("patch p3", "هنا أعدنا القائمة الداخلية نفسها `_rows`، فصار `clear()` يمحو المخزون الحقيقي.", [2]),
        ],
        trap="السؤال في كل دالة إرجاع: هل تعيد نسخة أم مرجعاً إلى الداخل؟ ابحث عن `[... for ...]` أو `list(...)`.",
    ),
    dict(
        id="l2-out-07", title="انسحاب ثم عودة", level=2, topics=["rules"], prelude="service",
        code='''\
service = sample_service()
service.register("S1", "CS102")
try:
    service.register("S3", "CS102")
except CourseFull as error:
    print(error)  #@full

service.drop("S1", "CS102")  #@drop
again = service.register("S3", "CS102")  #@again
print(again.student_id, again.registration_id)  #@p1

for code in ("CS102", "CS777"):
    try:
        service.drop("S1", code)  #@drop2
    except RegistrationNotFound as error:
        print(error)  #@nf
    except CourseNotFound:
        print("no such course")
print(service.list_for_student("S1"))  #@p2
''',
        steps=[
            step("full", "رسالة `CourseFull` تحوي السعة بين قوسين.", [0]),
            step("drop again p1", "بعد الانسحاب فرغ المقعد. المعرّف الجديد 2 لأن محاولة S3 الأولى فشلت قبل الوصول إلى `add`، فلم تستهلك رقماً.", [1]),
            step("drop2 nf", "S1 لم يعد مسجلاً في CS102. أما CS777 فغير موجود إطلاقاً، لكن `drop` لا تفحص وجود المقرر، بل تبحث عن التسجيل فقط، فيظهر الاستثناء نفسه.", [2, 3]),
            step("p2", "الطالب موجود دون تسجيلات، فالناتج قائمة فارغة وليس استثناء.", [4]),
        ],
        trap="لا تفترض أن كل دوال الخدمة تفحص الأشياء نفسها. `drop` أبسط من `register`.",
    ),
    dict(
        id="l2-out-08", title="ترتيبان لدالة واحدة", level=2, topics=["rules"],
        code='''\
students = {"S1"}
seats = {"CS1": 0, "CS2": 3}

def careful(student, course):
    if student not in students:
        return "no student"
    if course not in seats:
        return "no course"
    if seats[course] == 0:
        return "full"
    return "ok"

def hasty(student, course):
    if seats[course] == 0:  #@h1
        return "full"
    if student not in students:
        return "no student"
    if course not in seats:  #@h2
        return "no course"
    return "ok"

for request in (("S9", "CS1"), ("S1", "CS2"), ("S9", "CS2")):
    print(careful(*request), "|", hasty(*request))  #@loop
print(careful("S9", "CS7"))  #@c
try:
    print(hasty("S1", "CS7"))  #@d
except KeyError as error:
    print("crash", error)  #@e
''',
        steps=[
            step("loop h1", "الطلب الأول: الطالب مجهول والمقرر ممتلئ. الترتيب السليم يقول إن الطالب غير موجود، والمتسرع يقول ممتلئ، وهي الرسالة المضللة التي تحذر منها المحاضرة.", [0]),
            step("loop", "الطلب الثاني سليم في الدالتين. والثالث: المقرر غير ممتلئ، فتصل الدالتان إلى فحص الطالب.", [1, 2]),
            step("c", "الطالب والمقرر مجهولان، والأول في الترتيب هو الطالب.", [3]),
            step("h1 d e", "الدالة المتسرعة تقرأ `seats[course]` قبل التأكد من وجود المفتاح فتنهار بـ `KeyError`، وفحصها اللاحق `course not in seats` لا قيمة له. طباعة `KeyError` تُظهر المفتاح بين علامتي اقتباس.", [4]),
        ],
        trap="الترتيب الخاطئ لا يغيّر الرسالة فقط، بل قد يحوّل خطأً متوقعاً إلى انهيار.",
    ),
    dict(
        id="l2-out-09", title="بديل ناقص", level=3, topics=["contracts", "composition"], prelude="service", raises=True,
        code='''\
class FakeRegistrations:
    def __init__(self):
        self.calls = []

    def find(self, student_id, course_code):
        self.calls.append("find")
        return None

    def add(self, registration):
        self.calls.append("add")
        return registration

fake = FakeRegistrations()
base = sample_service()
service = RegistrationService(base.courses, base.students, fake)  #@inject
print("built", fake.calls)  #@p1

try:
    service.register("S2", "CS102")  #@r1
except PrerequisiteNotMet:
    print(fake.calls)  #@p2

service.register("S1", "CS101")  #@r2
print("registered", fake.calls)
''',
        steps=[
            step("inject p1", "الخدمة تقبل أي كائن. لا أحد يفحص عند البناء أن البديل يملك كل الدوال، ولم تُستدعَ أي دالة بعد.", [0]),
            step("r1 p2", "S2 لا يحقق المتطلب: استُدعيت `find` لفحص التكرار، ثم رُفع الاستثناء قبل الوصول إلى السعة.", [1]),
            step("r2", "S1 يجتاز المتطلبات، فتصل الخدمة إلى `list_for_course` لحساب السعة. البديل لا يملكها، فيُرفع `AttributeError` ولا يُلتقط، ولا يُطبع السطر الأخير.", [2]),
        ],
        trap="بديل الاختبار الناقص قد ينجح في عشرة اختبارات ثم ينهار في الحادي عشر، لأن `Protocol` لا يُفحص وقت التشغيل.",
    ),
    dict(
        id="l2-out-10", title="واجهة الأوامر ورمز الخروج", level=2, topics=["layers", "http"], prelude="service",
        code='''\
service = sample_service()

def main(arguments):
    command, *rest = arguments  #@unpack
    try:
        if command == "register":
            registration = service.register(*rest)
            print(f"registered: {registration.student_id} -> {registration.course_code}")  #@ok
        elif command == "drop":
            service.drop(*rest)  #@drop
        else:
            print("unknown command")
            return 2  #@two
    except DomainError as error:
        print(f"business error: {error}")  #@biz
        return 1
    finally:
        print("--")  #@fin
    return 0

codes = [main(line.split()) for line in ("register S1 CS101", "register S1 CS101", "drop S1 CS101", "list")]
print(codes, sum(codes))  #@codes
''',
        steps=[
            step("unpack ok fin", "الأمر الأول ينجح ويطبع سطره، ثم تعمل `finally`.", [0, 1]),
            step("biz fin", "التكرار يرفع `AlreadyRegistered`، فتُطبع كرسالة أعمال مفهومة دون traceback، ثم `finally`.", [2, 3]),
            step("drop fin", "الحذف ينجح دون أن يطبع شيئاً، فلا يظهر إلا `--`.", [4]),
            step("two fin", "الأمر المجهول يعيد 2 مباشرة، و `finally` تعمل قبل الخروج من الدالة حتى مع وجود `return`.", [5, 6]),
            step("codes", "الرموز: نجاح 0، وخطأ أعمال 1، ونجاح 0، وأمر خاطئ 2. المجموع 3.", [7]),
        ],
        trap="`finally` تعمل بعد `return` وقبل عودة القيمة إلى المستدعي. لا تنسَ سطرها في أي مسار.",
    ),
    dict(
        id="l2-out-11", title="الفجوة بين الفحص والحجز", level=3, topics=["rules", "contracts"],
        code='''\
class Seats:
    def __init__(self, capacity):
        self.capacity = capacity
        self.rows = []

class Server:
    def __init__(self, name, seats):
        self.name = name
        self.seats = seats

    def check(self):
        self.allowed = len(self.seats.rows) < self.seats.capacity  #@check

    def save(self):
        if self.allowed:  #@save
            self.seats.rows.append(self.name)
        return self.allowed

seats = Seats(1)
a, b = Server("A", seats), Server("B", seats)
a.check(); b.check()  #@both
print(a.save(), b.save(), seats.rows)  #@p1

seats.rows.clear()
a.check(); print(a.save())  #@s1
b.check(); print(b.save(), len(seats.rows))  #@s2
''',
        steps=[
            step("both check p1", "كلا الخادمين فحص والقائمة فارغة، فحصل كل منهما على إذن. ثم حفظ كلاهما بناءً على معلومة قديمة، فصار في المقعد الواحد طالبان.", [0]),
            step("s1", "عند تنفيذ الفحص والحفظ متتاليين دون تداخل ينجح الأول.", [1]),
            step("s2", "ويفحص الثاني بعد الحفظ فيرى الحالة الحقيقية ويُرفض.", [2]),
        ],
        trap="الكود نفسه أعطى نتيجتين مختلفتين بسبب ترتيب الخطوات فقط. هذا معنى أن الفحص والإضافة ليسا عملية ذرية واحدة.",
    ),
]
