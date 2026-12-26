"""تصحيح الأخطاء — المحاضرة 2.

demo + shows: مثال يُنفَّذ على الكود الخاطئ ثم المصحح، ويُعرض ناتجاه الفعليان للطالب.
يرفض البناء السؤال إذا لم يظهر العَرَض المعلن في shows، أو لم يختلف الناتجان.
"""

from ..helpers import t

BUGS = [
    dict(
        id="l2-bug-01", title="خدمة لا تُقرأ", category="أخطاء الصياغة", level=1, topics=["rules"], prelude="domain",
        goal="يجب أن يُحمَّل الملف وتفحص الدالة المتطلبات.",
        code='''\
def check_prerequisites(student: Student, course: Course) -> None:
    missing = set(course.prerequisites - set(student.completed_courses)  #!
    if missing:  #~
        raise PrerequisiteNotMet(missing)
''',
        fix=[("set(course.prerequisites - set(student.completed_courses)", "set(course.prerequisites) - set(student.completed_courses)")],
        alternatives=['''\
def check_prerequisites(student, course):
    missing = course.prerequisites - student.completed_courses
    if missing:
        raise PrerequisiteNotMet(set(missing))
'''],
        demo='check_prerequisites(Student("S1", "Lina", frozenset({"CS1"})), Course("CS2", "Two", 1, frozenset({"CS1"})))\nprint("allowed")', shows="SyntaxError",
        explain=["عدد الأقواس المفتوحة لا يساوي المغلقة: القوس بعد `set(` الأولى لم يُغلق قبل علامة الطرح.", "على الورق عدّ الأقواس في كل سطر: +1 للفتح و -1 للإغلاق، ويجب أن ينتهي السطر عند الصفر.", "خطأ الصياغة يمنع تحميل الملف كله، فلا تعمل حتى الدوال السليمة فيه."],
        rubric=["تحديد السطر", "إغلاق القوس بعد `prerequisites`", "ذكر أن الملف كله لا يُحمَّل"],
        tests=[
            t("ينقصه متطلب", 'error = raises(PrerequisiteNotMet, check_prerequisites, Student("S1", "L"), Course("C", "T", 1, frozenset({"A"})))\nequal(error.missing, {"A"}, "missing")'),
            t("متطلبات مكتملة", 'equal(check_prerequisites(Student("S1", "L", frozenset({"A", "B"})), Course("C", "T", 1, frozenset({"A"}))), None, "النتيجة")'),
        ],
    ),
    dict(
        id="l2-bug-02", title="رسالة مضللة", category="ترتيب التعليمات", level=2, topics=["rules"], prelude="service",
        goal="الطالب غير الموجود يجب أن يحصل على `StudentNotFound` دائماً، حتى لو كان المقرر ممتلئاً.",
        code='''\
class Desk(RegistrationService):
    def register(self, student_id: str, course_code: str) -> Registration:
        course = self.courses.get(course_code)
        if course is None:
            raise CourseNotFound(course_code)
        if len(self.registrations.list_for_course(course_code)) >= course.capacity:  #!
            raise CourseFull(course_code)  #~
        if self.students.get(student_id) is None:  #!
            raise StudentNotFound(student_id)
        return self.registrations.add(Registration(student_id, course_code, date(2026, 10, 1)))
''',
        fix=[('''\
        if len(self.registrations.list_for_course(course_code)) >= course.capacity:
            raise CourseFull(course_code)
        if self.students.get(student_id) is None:
            raise StudentNotFound(student_id)
''', '''\
        if self.students.get(student_id) is None:
            raise StudentNotFound(student_id)
        if len(self.registrations.list_for_course(course_code)) >= course.capacity:
            raise CourseFull(course_code)
''')],
        demo='''\
base = sample_service()
desk = Desk(base.courses, base.students, base.registrations)
desk.register("S1", "CS102")
try:
    desk.register("S404", "CS102")
except DomainError as error:
    print(type(error).__name__)''', shows="CourseFull",
        explain=["الشرطان متحققان معاً، والأول في الكود يفوز. المستخدم يقرأ «ممتلئ» وينتظر مقعداً، بينما رقمه خاطئ أصلاً.", "هذا هو سؤال الأتمتة رقم 11 في صورة كود.", "القاعدة: وجود الأطراف أولاً، ثم القواعد التي تخصها."],
        rubric=["ملاحظة ترتيب الفحصين", "نقل فحص الطالب إلى الأعلى", "شرح أثر الرسالة المضللة"],
        tests=[
            t("طالب مجهول ومقرر ممتلئ", 'b = sample_service(); d = Desk(b.courses, b.students, b.registrations); d.register("S1", "CS102")\nraises(StudentNotFound, d.register, "S404", "CS102")'),
            t("السعة ما زالت مفروضة", 'b = sample_service(); d = Desk(b.courses, b.students, b.registrations); d.register("S1", "CS102")\nraises(CourseFull, d.register, "S3", "CS102")'),
            t("مقرر مجهول وتسجيل سليم", 'b = sample_service(); d = Desk(b.courses, b.students, b.registrations)\nraises(CourseNotFound, d.register, "S1", "CS404")\nequal(d.register("S1", "CS101").registration_id, 1, "المعرّف")'),
        ],
    ),
    dict(
        id="l2-bug-03", title="ختم على ورقة مغلّفة", category="البرمجة الكائنية", level=2, topics=["domain", "contracts"], prelude="domain",
        goal="`add` تمنح التسجيل معرّفاً وتعيده مخزناً.",
        code='''\
class MemoryRepository:
    def __init__(self) -> None:
        self._rows: list[Registration] = []
        self._next_id = 1

    def add(self, registration: Registration) -> Registration:
        registration.registration_id = self._next_id  #!
        self._next_id += 1
        self._rows.append(registration)
        return registration
''',
        fix=[('''\
        registration.registration_id = self._next_id
        self._next_id += 1
        self._rows.append(registration)
        return registration
''', '''\
        stored = Registration(
            registration.student_id, registration.course_code, registration.registered_on, self._next_id
        )
        self._next_id += 1
        self._rows.append(stored)
        return stored
''')],
        alternatives=['''\
from dataclasses import replace

class MemoryRepository:
    def __init__(self):
        self._rows = []
        self._next_id = 1

    def add(self, registration):
        self._rows.append(replace(registration, registration_id=self._next_id))
        self._next_id += 1
        return self._rows[-1]
'''],
        demo='print(MemoryRepository().add(Registration("S1", "CS101", date(2026, 10, 1))).registration_id)', shows="FrozenInstanceError",
        explain=["`Registration` معرّف بـ `frozen=True`، فأي إسناد إلى حقوله يرفع `FrozenInstanceError`.", "إزالة `frozen` تُسكت الخطأ لكنها تهدم قرار التصميم: التسجيل كائن قيمة لا يُعدَّل. الحل بناء كائن جديد يحمل المعرّف."],
        rubric=["تحديد سطر الإسناد", "بناء كائن جديد", "إعادة الكائن الجديد وتخزينه"],
        tests=[
            t("المعرّفات متتالية", 'r = MemoryRepository(); d = date(2026, 10, 1)\nequal([r.add(Registration("S1", "C1", d)).registration_id, r.add(Registration("S2", "C1", d)).registration_id], [1, 2], "المعرّفات")'),
            t("الكائن الممرر لا يتغير", 'r = MemoryRepository(); mine = Registration("S1", "C1", date(2026, 10, 1)); stored = r.add(mine)\nequal(mine.registration_id, None, "معرّف الكائن الممرر")\nequal((stored.student_id, stored.course_code), ("S1", "C1"), "بيانات المخزن")\nassert r._rows[0] is stored, "المخزن يجب أن يكون الكائن المعاد"'),
        ],
    ),
    dict(
        id="l2-bug-04", title="المقعد الزائد", category="الشروط والقيم", level=1, topics=["rules"], prelude="domain",
        goal="مقرر سعته 2 يقبل طالبين فقط.",
        code='''\
class Enrollment:
    def __init__(self, course: Course) -> None:
        self.course = course
        self.students: list[str] = []

    def join(self, student_id: str) -> None:
        if len(self.students) > self.course.capacity:  #!
            raise CourseFull(f"{self.course.code} is full")
        self.students.append(student_id)
''',
        fix=[("if len(self.students) > self.course.capacity:", "if len(self.students) >= self.course.capacity:")],
        demo='''\
group = Enrollment(Course("CS101", "Programming", 2))
for student_id in ("S1", "S2", "S3"):
    try:
        group.join(student_id)
    except CourseFull as error:
        print(student_id, error)
print(len(group.students))''', shows="3",
        explain=["الفحص يحدث **قبل** الإضافة. عندما يكون العدد 2 والسعة 2 لا يوجد مكان، لكن `2 > 2` خاطئة فيُقبل الثالث.", "اختبر الشرط بأصغر مثال: سعة 1 وطالبان."],
        rubric=["تحديد المقارنة", "استخدام `>=`", "شرح أن الفحص قبل الإضافة"],
        tests=[
            t("يرفض عند بلوغ السعة", 'g = Enrollment(Course("C", "T", 1)); g.join("S1")\nraises(CourseFull, g.join, "S2")\nequal(g.students, ["S1"], "المسجلون")'),
            t("يقبل حتى السعة", 'g = Enrollment(Course("C", "T", 3))\nfor s in "ABC": g.join(s)\nequal(len(g.students), 3, "العدد")'),
        ],
    ),
    dict(
        id="l2-bug-05", title="كل الأخطاء 400", category="ترتيب التعليمات", level=2, topics=["http"], prelude="domain",
        goal="أخطاء عدم الوجود 404، والتعارض 409، وما عداها من أخطاء الأعمال 400.",
        code='''\
def error_status(error: DomainError) -> int:
    if isinstance(error, DomainError):  #!
        return 400  #~
    if isinstance(error, (StudentNotFound, CourseNotFound, RegistrationNotFound)):
        return 404
    if isinstance(error, (AlreadyRegistered, CourseFull, PrerequisiteNotMet)):
        return 409
    return 500
''',
        fix=[('''\
    if isinstance(error, DomainError):
        return 400
    if isinstance(error, (StudentNotFound''', '''\
    if isinstance(error, (StudentNotFound'''),
             ("        return 409\n", "        return 409\n    if isinstance(error, DomainError):\n        return 400\n")],
        demo='print(error_status(CourseNotFound("CS404")), error_status(CourseFull("CS101")))', shows="400 400",
        explain=["كل أصناف المحاضرة ترث من `DomainError`، و `isinstance` صحيحة للأبناء، فالفرع العام في الأعلى يبتلع الجميع.", "الترتيب نفسه الذي تعلمته في `except`: من الأكثر تحديداً إلى الأعم."],
        rubric=["تحديد الفرع العام", "نقله إلى النهاية", "ربطه بالوراثة"],
        tests=[
            t("404 و 409", 'equal([error_status(e) for e in (StudentNotFound(), CourseNotFound(), RegistrationNotFound(), AlreadyRegistered(), CourseFull(), PrerequisiteNotMet({"A"}))], [404] * 3 + [409] * 3, "الرموز")'),
            t("خطأ أعمال غير مذكور", 'class Other(DomainError): pass\nequal(error_status(Other()), 400, "الرمز")'),
        ],
    ),
    dict(
        id="l2-bug-06", title="استثناء خارج العائلة", category="الاستثناءات", level=2, topics=["http", "domain"], prelude="service",
        goal="`handle` تحوّل كل خطأ أعمال إلى رد مفهوم ولا تنهار أبداً بسببه.",
        code='''\
class SeatsLocked(Exception):  #!
    """Registration is closed for this course."""


class LockedService(RegistrationService):
    locked = {"CS103"}

    def register(self, student_id: str, course_code: str) -> Registration:
        if course_code in self.locked:
            raise SeatsLocked(f"{course_code} is locked")
        return super().register(student_id, course_code)


def handle(service: RegistrationService, student_id: str, course_code: str) -> tuple[int, str]:
    try:
        registration = service.register(student_id, course_code)
        return 201, registration.course_code
    except DomainError as error:  #~
        return 409, str(error)
''',
        fix=[("class SeatsLocked(Exception):", "class SeatsLocked(DomainError):")],
        demo='''\
base = sample_service()
print(handle(LockedService(base.courses, base.students, base.registrations), "S3", "CS103"))''', shows="SeatsLocked: CS103 is locked",
        explain=["الواجهة تلتقط `DomainError` فقط، والاستثناء الجديد ورث من `Exception` مباشرة، فمرّ من جانبها وأسقط الطلب.", "توسيع الالتقاط إلى `except Exception` يخفي الأخطاء البرمجية الحقيقية تحت رمز 409. الإصلاح الصحيح ضم الاستثناء إلى عائلته."],
        rubric=["ملاحظة الأب الخاطئ", "الوراثة من `DomainError`", "تفسير لماذا لا نلتقط `Exception`"],
        tests=[
            t("المقفل يعيد 409", 'b = sample_service(); s = LockedService(b.courses, b.students, b.registrations)\nequal(handle(s, "S3", "CS103"), (409, "CS103 is locked"), "الرد")\nassert issubclass(SeatsLocked, DomainError), "SeatsLocked خطأ أعمال ويجب أن يرث من DomainError"'),
            t("الأخطاء البرمجية تبقى ظاهرة", 'class Broken:\n    def register(self, *a): raise ZeroDivisionError\nraises(ZeroDivisionError, handle, Broken(), "S1", "CS101")'),
            t("التسجيل السليم", 'b = sample_service(); s = LockedService(b.courses, b.students, b.registrations)\nequal(handle(s, "S1", "CS101"), (201, "CS101"), "الرد")'),
        ],
    ),
    dict(
        id="l2-bug-07", title="حذف يترك أثراً", category="المراجع والنسخ", level=3, topics=["contracts"], prelude="domain",
        goal="`delete_student` تحذف كل تسجيلات الطالب.",
        code='''\
class MemoryRepository:
    def __init__(self, rows: list[Registration]) -> None:
        self._rows = list(rows)

    def delete_student(self, student_id: str) -> None:
        for row in self._rows:  #!
            if row.student_id == student_id:
                self._rows.remove(row)  #!

    def codes(self) -> list[str]:
        return [f"{row.student_id}:{row.course_code}" for row in self._rows]
''',
        fix=[('''\
        for row in self._rows:
            if row.student_id == student_id:
                self._rows.remove(row)
''', '''\
        self._rows = [row for row in self._rows if row.student_id != student_id]
''')],
        alternatives=['''\
class MemoryRepository:
    def __init__(self, rows):
        self._rows = list(rows)

    def delete_student(self, student_id):
        for row in list(self._rows):
            if row.student_id == student_id:
                self._rows.remove(row)

    def codes(self):
        return [f"{row.student_id}:{row.course_code}" for row in self._rows]
'''],
        demo='''\
day = date(2026, 10, 1)
repo = MemoryRepository([Registration("S1", code, day) for code in ("A", "B", "C")])
repo.delete_student("S1")
print(repo.codes())''', shows="['S1:B']",
        explain=["الحلقة تتقدم بالفهرس. عند حذف العنصر 0 ينزلق B إلى مكانه، ثم تنتقل الحلقة إلى الفهرس 1 فتقفز فوقه.", "لا يظهر أي استثناء، والاختبار بعنصر واحد ينجح. لذلك اختبر الحذف بعنصرين متجاورين.", "كود المحاضرة يبني قائمة جديدة بـ comprehension ولا يقع في هذا."],
        rubric=["ملاحظة التعديل أثناء المرور", "بناء قائمة جديدة أو المرور على نسخة", "ذكر سبب القفز"],
        tests=[
            t("عناصر متجاورة", 'd = date(2026, 1, 1); r = MemoryRepository([Registration("S1", c, d) for c in "ABCD"]); r.delete_student("S1")\nequal(r.codes(), [], "بعد الحذف")'),
            t("بقية الطلاب لا يتأثرون", 'd = date(2026, 1, 1); r = MemoryRepository([Registration(s, "A", d) for s in ("S1", "S2", "S1")]); r.delete_student("S1")\nequal(r.codes(), ["S2:A"], "الباقي")\nr.delete_student("S9"); equal(r.codes(), ["S2:A"], "حذف غير موجود")'),
        ],
    ),
    dict(
        id="l2-bug-08", title="مستودع محقون لا يُستخدم", category="تصميم وطبقات", level=2, topics=["composition", "layers"], prelude="service",
        goal="الخدمة تستخدم المستودعات التي تُمرَّر إليها، فيمكن تبديل التخزين من نقطة التركيب.",
        code='''\
class ReportService:
    def __init__(self, registrations: RegistrationRepository) -> None:
        self.registrations = InMemoryRegistrationRepository()  #!

    def count(self, course_code: str) -> int:
        return len(self.registrations.list_for_course(course_code))
''',
        fix=[("self.registrations = InMemoryRegistrationRepository()", "self.registrations = registrations")],
        demo='''\
shared = InMemoryRegistrationRepository()
shared.add(Registration("S1", "CS101", date(2026, 10, 1)))
print(ReportService(shared).count("CS101"))''', shows="0",
        explain=["المعامل موجود في التوقيع ولا يُستخدم، فيبدو التصميم سليماً. لكن الخدمة أنشأت مستودعاً خاصاً بها وفارغاً.", "هذا كسر لانعكاس الاعتماد: الخدمة صارت تعرف صنفاً ملموساً، ولا يفيد تمرير نسخة SQLite."],
        rubric=["ملاحظة المعامل غير المستخدم", "إسناد المعامل", "ربطه بانعكاس الاعتماد"],
        tests=[
            t("تقرأ من المستودع الممرر", 'r = InMemoryRegistrationRepository(); r.add(Registration("S1", "C1", date(2026, 1, 1)))\nequal(ReportService(r).count("C1"), 1, "العدد")'),
            t("تعمل مع أي بديل", 'class Fake:\n    def list_for_course(self, code): return ["x"] * 4\nequal(ReportService(Fake()).count("any"), 4, "العدد من البديل")'),
        ],
    ),
    dict(
        id="l2-bug-09", title="المتطلبات بالمقلوب", category="أخطاء منطقية", level=1, topics=["domain", "rules"], prelude="domain",
        goal="`missing_for` تعيد المقررات المطلوبة التي لم ينجزها الطالب.",
        code='''\
def missing_for(student: Student, course: Course) -> set[str]:
    return set(student.completed_courses) - set(course.prerequisites)  #!


def can_take(student: Student, course: Course) -> bool:
    return not missing_for(student, course)
''',
        fix=[("set(student.completed_courses) - set(course.prerequisites)", "set(course.prerequisites) - set(student.completed_courses)")],
        demo='''\
lina = Student("S1", "Lina", frozenset({"CS101"}))
course = Course("CS103", "SE", 1, frozenset({"CS101", "CS102"}))
print(missing_for(lina, course), can_take(lina, course))''', shows="set() True",
        explain=["الطرح غير متناظر. الكود يحسب ما أنجزه الطالب خارج المتطلبات، فيُقبل من ينقصه مقرر، ويُرفض من أنجز مقررات إضافية.", "لاحظ أن الناتج `set()` وليس `{}`، لأن الأقواس الفارغة في Python قاموس."],
        rubric=["تحديد عكس الطرفين", "المطلوب ناقص المنجز", "مثال كاشف"],
        tests=[
            t("ينقصه مقرر", 's = Student("S", "N", frozenset({"A"})); c = Course("C", "T", 1, frozenset({"A", "B"}))\nequal(missing_for(s, c), {"B"}, "missing_for"); equal(can_take(s, c), False, "can_take")'),
            t("أنجز أكثر من المطلوب", 's = Student("S", "N", frozenset({"A", "Z"})); c = Course("C", "T", 1, frozenset({"A"}))\nequal(can_take(s, c), True, "can_take")'),
        ],
    ),
    dict(
        id="l2-bug-10", title="خطأ يتحول إلى صمت", category="الاستثناءات", level=3, topics=["layers", "http"], prelude="service",
        goal="طبقة الخدمة ترفع أخطاء الأعمال، وطبقة العرض تقرر كيف تعرضها. التسجيل الفاشل لا يُعرض كنجاح.",
        code='''\
class QuietService(RegistrationService):
    def register(self, student_id: str, course_code: str) -> Registration:
        try:
            return super().register(student_id, course_code)
        except DomainError as error:  #!
            print("error:", error)  #!


def post_registration(service: RegistrationService, student_id: str, course_code: str) -> int:
    try:
        service.register(student_id, course_code)
    except DomainError:
        return 409
    return 201
''',
        fix=[('''\
        try:
            return super().register(student_id, course_code)
        except DomainError as error:
            print("error:", error)
''', '''\
        return super().register(student_id, course_code)
''')],
        alternatives=['''\
class QuietService(RegistrationService):
    def register(self, student_id, course_code):
        try:
            return super().register(student_id, course_code)
        except DomainError as error:
            print("error:", error)
            raise


def post_registration(service, student_id, course_code):
    try:
        service.register(student_id, course_code)
    except DomainError:
        return 409
    return 201
'''],
        demo='''\
base = sample_service()
service = QuietService(base.courses, base.students, base.registrations)
print(post_registration(service, "S2", "CS102"))''', shows="201",
        explain=["الخدمة ابتلعت الاستثناء وطبعته، ثم أعادت `None` ضمنياً. الواجهة لم ترَ أي خطأ فأعلنت نجاح تسجيل لم يحدث.", "الطباعة مسؤولية العرض. إذا أردت تسجيل الخطأ في الخدمة فأعد رفعه بـ `raise` بعد الطباعة."],
        rubric=["ملاحظة ابتلاع الاستثناء", "إعادة الرفع أو حذف الالتقاط", "شرح أثر `None` الضمنية"],
        tests=[
            t("الفشل يصل إلى الواجهة", 'b = sample_service(); s = QuietService(b.courses, b.students, b.registrations)\nequal(post_registration(s, "S2", "CS102"), 409, "الرمز")\nraises(PrerequisiteNotMet, s.register, "S2", "CS102")'),
            t("النجاح يعيد التسجيل", 'b = sample_service(); s = QuietService(b.courses, b.students, b.registrations)\nequal(s.register("S1", "CS101").course_code, "CS101", "التسجيل")\nequal(post_registration(s, "S3", "CS101"), 201, "الرمز")'),
        ],
    ),
]
