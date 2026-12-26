"""كتابة وتعديل الأكواد — المحاضرة 2. قواعد الكتابة مشروحة في content/lecture01/writing.py."""

from ..helpers import t

WRITING = [
    dict(
        id="l2-wr-01", title="توسعة مقرر ثابت", kind="إضافة دالة", level=1, topics=["domain"], prelude="",
        prompt=["`Course` كائن مجمّد. أضف إليه دالتين دون إزالة التجميد."],
        requirements=["`with_capacity(n)` تعيد مقرراً جديداً بالسعة الجديدة وبقية الحقول كما هي.", "السعة غير الصالحة تُرفض بـ `ValueError` كما عند الإنشاء.", "`is_full(registered)` تعيد `True` إذا بلغ عدد المسجلين السعة أو تجاوزها."],
        hints=["لا يمكنك كتابة `self.capacity = n` مع `frozen=True`. ما البديل؟", "ابنِ `Course` جديداً، وسيعمل التحقق في `__post_init__` تلقائياً.", "يمكنك استخدام `dataclasses.replace(self, capacity=n)`."],
        starter='''\
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Course:
    code: str
    title: str
    capacity: int
    prerequisites: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        if self.capacity < 1:
            raise ValueError("capacity must be at least 1")

    # أضف الدالتين هنا
''',
        solution='''\
from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class Course:
    code: str
    title: str
    capacity: int
    prerequisites: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        if self.capacity < 1:
            raise ValueError("capacity must be at least 1")

    def with_capacity(self, n: int) -> "Course":
        return replace(self, capacity=n)

    def is_full(self, registered: int) -> bool:
        return registered >= self.capacity
''',
        alternatives=['''\
class Course:
    def __init__(self, code, title, capacity, prerequisites=frozenset()):
        if capacity < 1:
            raise ValueError("bad capacity")
        object.__setattr__(self, "code", code)
        object.__setattr__(self, "title", title)
        object.__setattr__(self, "capacity", capacity)
        object.__setattr__(self, "prerequisites", prerequisites)
    def __setattr__(self, *_):
        raise AttributeError("frozen")
    def with_capacity(self, n):
        return Course(self.code, self.title, n, self.prerequisites)
    def is_full(self, registered):
        return not registered < self.capacity
'''],
        explain=["`replace` تستدعي المُنشئ من جديد بالقيم الحالية مع التعديل المطلوب، فيعمل `__post_init__` ويرفض السعة الخاطئة دون كود إضافي.", "المقارنة `>=` وليست `==`: لو خُفّضت السعة بعد التسجيل قد يتجاوز العدد السعة، والمقرر يبقى ممتلئاً."],
        rubric=["إعادة كائن جديد", "بقاء المتطلبات والعنوان", "التحقق من السعة الجديدة", "المقارنة بـ `>=`"],
        tests=[
            t("نسخة بسعة جديدة وبقية الحقول", 'c = Course("CS1", "One", 2, frozenset({"CS0"}))\nn = c.with_capacity(5)\nequal((n.code, n.title, n.capacity, n.prerequisites), ("CS1", "One", 5, frozenset({"CS0"})), "النسخة")\nequal(c.capacity, 2, "الأصل")'),
            t("السعة غير الصالحة مرفوضة", 'raises(ValueError, Course("CS1", "One", 2).with_capacity, 0)'),
            t("is_full عند الحد وفوقه وتحته", 'c = Course("CS1", "One", 2)\nequal([c.is_full(1), c.is_full(2), c.is_full(3)], [False, True, True], "is_full")'),
            t("ما زال مجمداً", 'raises(AttributeError, setattr, Course("CS1", "One", 2), "capacity", 9)'),
        ],
    ),
    dict(
        id="l2-wr-02", title="المقاعد الشاغرة", kind="إضافة دالة", level=1, topics=["rules"], prelude="service",
        prompt=["أضف إلى الخدمة استعلاماً جديداً عبر الصنف الابن `SeatService`."],
        requirements=["`available_seats(course_code)` تعيد السعة ناقص عدد المسجلين.", "مقرر مجهول يرفع `CourseNotFound`.", "`open_courses()` تعيد قائمة رموز المقررات التي فيها مقعد واحد على الأقل، بترتيب الرمز."],
        hints=["استخدم `self.courses.get(code)` وافحص `None` أولاً.", "عدد المسجلين هو طول ما تعيده `self.registrations.list_for_course(code)`.", "`self.courses.list()` مرتبة أصلاً حسب الرمز، ويمكنك استدعاء `available_seats` داخل `open_courses`."],
        starter='''\
class SeatService(RegistrationService):
    def available_seats(self, course_code: str) -> int:
        # اكتب جسم الدالة
        pass

    def open_courses(self) -> list[str]:
        # اكتب جسم الدالة
        pass


def make_service() -> SeatService:
    base = sample_service()
    return SeatService(base.courses, base.students, base.registrations)
''',
        solution='''\
class SeatService(RegistrationService):
    def available_seats(self, course_code: str) -> int:
        course = self.courses.get(course_code)
        if course is None:
            raise CourseNotFound(f"unknown course: {course_code}")
        return course.capacity - len(self.registrations.list_for_course(course_code))

    def open_courses(self) -> list[str]:
        return [course.code for course in self.courses.list() if self.available_seats(course.code) > 0]


def make_service() -> SeatService:
    base = sample_service()
    return SeatService(base.courses, base.students, base.registrations)
''',
        alternatives=['''\
class SeatService(RegistrationService):
    def available_seats(self, course_code):
        taken = len(self.list_for_course(course_code))
        return self.courses.get(course_code).capacity - taken

    def open_courses(self):
        result = []
        for course in self.courses.list():
            if len(self.registrations.list_for_course(course.code)) < course.capacity:
                result.append(course.code)
        return sorted(result)


def make_service():
    base = sample_service()
    return SeatService(base.courses, base.students, base.registrations)
'''],
        explain=["الخدمة لا تعرف أين تُخزَّن البيانات، وتصل إليها عبر العقد فقط. لذلك يعمل هذا الكود دون تعديل مع SQLite.", "الحل البديل يستدعي `self.list_for_course` الموجودة في الخدمة، وهي تفحص وجود المقرر بنفسها."],
        rubric=["فحص المقرر المجهول", "الطرح من السعة", "الاعتماد على المستودعات لا على متغيرات خاصة", "الترتيب في `open_courses`"],
        tests=[
            t("العدد قبل التسجيل وبعده", 's = make_service()\nequal(s.available_seats("CS101"), 2, "قبل")\ns.register("S1", "CS101")\nequal(s.available_seats("CS101"), 1, "بعد")'),
            t("مقرر مجهول", 'raises(CourseNotFound, make_service().available_seats, "CS404")'),
            t("المقررات المفتوحة", 's = make_service()\nequal(s.open_courses(), ["CS101", "CS102", "CS103"], "الكل مفتوح")\ns.register("S1", "CS102")\nequal(s.open_courses(), ["CS101", "CS103"], "بعد امتلاء CS102")'),
        ],
    ),
    dict(
        id="l2-wr-03", title="كشف الحضور", kind="إضافة دالة", level=2, topics=["rules", "layers"], prelude="service",
        prompt=["من «مهمة 2» في المحاضرة: المسار `GET /courses/<code>/roster` يحتاج دالة في الخدمة. اكتبها في `RosterService`."],
        requirements=["`roster(course_code)` تعيد أسماء الطلاب المسجلين مرتبة أبجدياً.", "مقرر مجهول يرفع `CourseNotFound`، ومقرر دون مسجلين يعيد قائمة فارغة.", "تسجيل لطالب لم يعد موجوداً في مستودع الطلاب يُتخطى دون انهيار."],
        hints=["ابدأ من `list_for_course` الموجودة في الخدمة، فهي تفحص المقرر.", "كل تسجيل يحمل `student_id` فقط، والاسم في مستودع الطلاب.", "`self.students.get(...)` قد تعيد `None`، فلا تقرأ `.name` قبل الفحص."],
        starter='''\
class RosterService(RegistrationService):
    def roster(self, course_code: str) -> list[str]:
        # اكتب جسم الدالة
        pass
''',
        solution='''\
class RosterService(RegistrationService):
    def roster(self, course_code: str) -> list[str]:
        names = []
        for registration in self.list_for_course(course_code):
            student = self.students.get(registration.student_id)
            if student is not None:
                names.append(student.name)
        return sorted(names)
''',
        alternatives=['''\
class RosterService(RegistrationService):
    def roster(self, course_code):
        if self.courses.get(course_code) is None:
            raise CourseNotFound(course_code)
        found = (self.students.get(r.student_id) for r in self.registrations.list_for_course(course_code))
        return sorted(s.name for s in found if s)
'''],
        explain=["سؤال المهمة «أين تضع التحقق من وجود المقرر؟» جوابه: في الخدمة. لو وُضع في `api.py` فلن تستفيد منه واجهة الأوامر.", "الواجهة تحوّل `CourseNotFound` إلى 404 عبر `_error_status` الموجودة، فلا حاجة إلى كود جديد هناك.", "القائمة الفارغة نجاح وليست خطأ: المقرر موجود ولا أحد فيه."],
        rubric=["التحقق من المقرر في الخدمة", "جلب الاسم عبر مستودع الطلاب", "معالجة `None`", "الترتيب"],
        tests=[
            t("أسماء مرتبة", 'b = sample_service(); s = RosterService(b.courses, b.students, b.registrations)\ns.register("S3", "CS101"); s.register("S1", "CS101")\nequal(s.roster("CS101"), ["Lina", "Rana"], "الكشف")'),
            t("مقرر فارغ ومقرر مجهول", 'b = sample_service(); s = RosterService(b.courses, b.students, b.registrations)\nequal(s.roster("CS103"), [], "مقرر دون مسجلين")\nraises(CourseNotFound, s.roster, "CS404")'),
            t("طالب محذوف يُتخطى", 'b = sample_service(); s = RosterService(b.courses, b.students, b.registrations)\ns.register("S3", "CS101")\ns.registrations.add(Registration("GONE", "CS101", date(2026, 10, 1)))\nequal(s.roster("CS101"), ["Rana"], "بعد حذف طالب")'),
        ],
    ),
    dict(
        id="l2-wr-04", title="تخزين بديل للتسجيلات", kind="تطبيق عقد", level=2, topics=["contracts"], prelude="service",
        prompt=["من فكرة «مهمة 3»: اكتب مستودعاً جديداً يطبّق عقد `RegistrationRepository` ويخزن في قاموس مفتاحه `(student_id, course_code)`، بحيث تعمل الخدمة دون أي تعديل."],
        requirements=["الدوال الخمس: `add` و `delete` و `find` و `list_for_student` و `list_for_course`.", "`add` تعيد كائناً جديداً بمعرّف متزايد يبدأ من 1.", "`delete` لتسجيل غير موجود لا ترفع استثناء، كما في نسخة الذاكرة.", "القوائم تعود بترتيب الإضافة."],
        hints=["القاموس في Python يحافظ على ترتيب الإضافة.", "`dict.get` تعيد `None` للمفتاح المفقود، وهذا بالضبط ما يطلبه `find`.", "للحذف دون استثناء استخدم `pop(key, None)`."],
        starter='''\
class DictRegistrationRepository:
    def __init__(self) -> None:
        self._rows: dict[tuple[str, str], Registration] = {}
        self._next_id = 1

    # أكمل دوال العقد هنا
''',
        solution='''\
class DictRegistrationRepository:
    def __init__(self) -> None:
        self._rows: dict[tuple[str, str], Registration] = {}
        self._next_id = 1

    def add(self, registration: Registration) -> Registration:
        stored = Registration(
            registration.student_id, registration.course_code, registration.registered_on, self._next_id
        )
        self._next_id += 1
        self._rows[(stored.student_id, stored.course_code)] = stored
        return stored

    def delete(self, student_id: str, course_code: str) -> None:
        self._rows.pop((student_id, course_code), None)

    def find(self, student_id: str, course_code: str) -> Registration | None:
        return self._rows.get((student_id, course_code))

    def list_for_student(self, student_id: str) -> list[Registration]:
        return [row for row in self._rows.values() if row.student_id == student_id]

    def list_for_course(self, course_code: str) -> list[Registration]:
        return [row for row in self._rows.values() if row.course_code == course_code]
''',
        alternatives=['''\
from dataclasses import replace

class DictRegistrationRepository:
    def __init__(self):
        self.data = {}
        self.counter = 0
    def add(self, registration):
        self.counter += 1
        item = replace(registration, registration_id=self.counter)
        self.data[item.student_id, item.course_code] = item
        return item
    def delete(self, student_id, course_code):
        if (student_id, course_code) in self.data:
            del self.data[student_id, course_code]
    def find(self, student_id, course_code):
        return self.data.get((student_id, course_code))
    def list_for_student(self, student_id):
        return [r for (s, _), r in self.data.items() if s == student_id]
    def list_for_course(self, course_code):
        return [r for (_, c), r in self.data.items() if c == course_code]
'''],
        explain=["نجاح الفصل المعماري يُقاس بهذا: صنف جديد، ولا سطر معدّل في `service.py` ولا في اختباراتها.", "المفتاح المركّب يجعل `find` مباشرة بدل المرور على كل الصفوف.", "لا يرث الصنف من `RegistrationRepository`، فالعقد بنيوي ويكفي تطابق الدوال."],
        rubric=["الدوال الخمس بالأسماء الصحيحة", "كائن جديد بمعرّف", "الحذف الآمن", "`find` تعيد `None` عند الغياب"],
        tests=[
            t("add تمنح معرّفات متزايدة لكائن جديد", 'r = DictRegistrationRepository(); day = date(2026, 10, 1)\na = Registration("S1", "C1", day); s1 = r.add(a); s2 = r.add(Registration("S2", "C1", day))\nequal([s1.registration_id, s2.registration_id, a.registration_id], [1, 2, None], "المعرّفات")'),
            t("find و delete", 'r = DictRegistrationRepository(); s = r.add(Registration("S1", "C1", date(2026, 10, 1)))\nequal(r.find("S1", "C1"), s, "find")\nequal(r.find("S1", "C9"), None, "find لغير موجود")\nr.delete("S9", "C9"); r.delete("S1", "C1")\nequal(r.find("S1", "C1"), None, "بعد الحذف")'),
            t("القوائم حسب الطالب والمقرر", 'r = DictRegistrationRepository(); d = date(2026, 10, 1)\nfor s, c in (("S2", "C1"), ("S1", "C1"), ("S1", "C2")): r.add(Registration(s, c, d))\nequal([x.student_id for x in r.list_for_course("C1")], ["S2", "S1"], "list_for_course")\nequal([x.course_code for x in r.list_for_student("S1")], ["C1", "C2"], "list_for_student")'),
            t("الخدمة تعمل به دون تعديل", 'b = sample_service(); s = RegistrationService(b.courses, b.students, DictRegistrationRepository())\ns.register("S1", "CS102")\nraises(AlreadyRegistered, s.register, "S1", "CS102")\nraises(CourseFull, s.register, "S3", "CS102")\ns.drop("S1", "CS102"); s.register("S3", "CS102")'),
        ],
    ),
    dict(
        id="l2-wr-05", title="ترجمة الأخطاء بجدول", kind="تحسين تصميم", level=2, topics=["http"], prelude="domain",
        prompt=["حوّل سلسلة `if isinstance` في ترجمة الأخطاء إلى جدول يسهل توسيعه، مع بقاء دعم الوراثة."],
        requirements=["`error_status(error)` تعيد 404 لأخطاء عدم الوجود الثلاثة، و 409 للتكرار والامتلاء والمتطلبات.", "أي `DomainError` آخر يعيد 400.", "ابن أي صنف في الجدول يأخذ رمز أبيه.", "استثناء ليس من `DomainError` لا يُترجم، بل يُعاد رفعه كما هو."],
        hints=["قاموس من الصنف إلى الرمز، ثم المرور عليه بـ `isinstance`.", "البحث المباشر `STATUS[type(error)]` يفشل مع الأبناء.", "ابدأ بفحص `if not isinstance(error, DomainError): raise error`."],
        starter='''\
STATUS = {
    StudentNotFound: 404,
    # أكمل الجدول
}


def error_status(error: Exception) -> int:
    return STATUS[type(error)]
''',
        solution='''\
STATUS = {
    StudentNotFound: 404,
    CourseNotFound: 404,
    RegistrationNotFound: 404,
    AlreadyRegistered: 409,
    CourseFull: 409,
    PrerequisiteNotMet: 409,
}


def error_status(error: Exception) -> int:
    if not isinstance(error, DomainError):
        raise error
    for kind, status in STATUS.items():
        if isinstance(error, kind):
            return status
    return 400
''',
        alternatives=['''\
STATUS = {404: (StudentNotFound, CourseNotFound, RegistrationNotFound), 409: (AlreadyRegistered, CourseFull, PrerequisiteNotMet)}

def error_status(error):
    if isinstance(error, DomainError):
        for code, kinds in STATUS.items():
            if isinstance(error, kinds):
                return code
        return 400
    raise error
'''],
        explain=["الجدول يفصل **البيانات** عن **المنطق**: إضافة خطأ جديد سطر واحد دون لمس الدالة.", "إعادة رفع الاستثناء غير المتوقع مهمة: خطأ برمجي مثل `KeyError` يجب أن يظهر كعطل، لا أن يتنكر كخطأ مستخدم 400."],
        rubric=["الرموز الستة صحيحة", "دعم الأصناف الأبناء", "القيمة الافتراضية 400", "عدم ابتلاع الأخطاء البرمجية"],
        tests=[
            t("رموز أخطاء المحاضرة", 'got = [error_status(e) for e in (StudentNotFound(), CourseNotFound(), RegistrationNotFound(), AlreadyRegistered(), CourseFull(), PrerequisiteNotMet({"A"}))]\nequal(got, [404, 404, 404, 409, 409, 409], "الرموز")'),
            t("الابن يأخذ رمز أبيه", 'class CourseArchived(CourseNotFound): pass\nequal(error_status(CourseArchived()), 404, "صنف ابن")'),
            t("خطأ أعمال غير مذكور", 'class Other(DomainError): pass\nequal(error_status(Other()), 400, "خطأ غير مذكور")'),
            t("الأخطاء البرمجية لا تُترجم", 'raises(KeyError, error_status, KeyError("bug"))'),
        ],
    ),
    dict(
        id="l2-wr-06", title="قيد فريد على مستوى التخزين", kind="إضافة تحقق", level=3, topics=["contracts", "rules"], prelude="service",
        prompt=["من «مهمة 1»: القفل لا يحمي من خادم ثانٍ، لذلك نجعل المستودع نفسه يرفض التكرار، والخدمة تترجم الرفض إلى خطأ أعمال."],
        requirements=["`UniqueRepository.add` ترفع `DuplicateRow` إذا وُجد صف للطالب والمقرر نفسيهما، ولا تضيف شيئاً.", "`DuplicateRow` ليس من `DomainError` لأنه خطأ تخزين.", "`SafeService.register` تحوّل `DuplicateRow` إلى `AlreadyRegistered`، مع الاحتفاظ بالسبب الأصلي عبر `from`.", "بقية الاستثناءات تمر كما هي."],
        hints=["في المستودع استخدم `self.find(...)` قبل `super().add(...)`.", "في الخدمة غلّف `super().register(...)` بـ `try/except DuplicateRow as error`.", "الصيغة `raise AlreadyRegistered(...) from error` تحفظ السبب في `__cause__`."],
        starter='''\
class DuplicateRow(Exception):
    pass


class UniqueRepository(InMemoryRegistrationRepository):
    # أعد تعريف الإضافة هنا
    pass


class SafeService(RegistrationService):
    # أعد تعريف التسجيل هنا
    pass
''',
        solution='''\
class DuplicateRow(Exception):
    pass


class UniqueRepository(InMemoryRegistrationRepository):
    def add(self, registration: Registration) -> Registration:
        if self.find(registration.student_id, registration.course_code) is not None:
            raise DuplicateRow(f"{registration.student_id}, {registration.course_code}")
        return super().add(registration)


class SafeService(RegistrationService):
    def register(self, student_id: str, course_code: str) -> Registration:
        try:
            return super().register(student_id, course_code)
        except DuplicateRow as error:
            raise AlreadyRegistered(f"{student_id} is already registered in {course_code}") from error
''',
        explain=["كل طبقة تتكلم لغتها: التخزين يقول «صف مكرر»، والأعمال تقول «مسجل مسبقاً». الترجمة عند الحد بينهما.", "`from error` تبقي السبب الحقيقي ظاهراً في سجل الأخطاء، وهو ما تحتاجه عند التحقيق في تزامن خادمين.", "`return` داخل `try` ضرورية، ونسيانها يجعل `register` تعيد `None`."],
        rubric=["الفحص قبل الإضافة", "`DuplicateRow` خارج عائلة `DomainError`", "الترجمة مع `from`", "إعادة نتيجة `super()`"],
        tests=[
            t("المستودع يرفض التكرار دون إضافة", 'r = UniqueRepository(); d = date(2026, 10, 1); r.add(Registration("S1", "C1", d))\nraises(DuplicateRow, r.add, Registration("S1", "C1", d))\nequal(len(r.list_for_course("C1")), 1, "عدد الصفوف")\nassert not issubclass(DuplicateRow, DomainError), "DuplicateRow خطأ تخزين وليس خطأ أعمال"'),
            t("الخدمة تترجم الخطأ وتحفظ السبب", '''\
class Racy(UniqueRepository):
    blind = True
    def find(self, s, c):
        if self.blind:
            self.blind = False
            return None
        return super().find(s, c)
b = sample_service(); repo = Racy(); InMemoryRegistrationRepository.add(repo, Registration("S1", "CS101", date(2026, 10, 1)))
s = SafeService(b.courses, b.students, repo)
error = raises(AlreadyRegistered, s.register, "S1", "CS101")
assert isinstance(error.__cause__, DuplicateRow), "السبب الأصلي مفقود: استخدم raise ... from error"'''),
            t("التسجيل السليم والأخطاء الأخرى كما هي", 'b = sample_service(); s = SafeService(b.courses, b.students, UniqueRepository())\nequal(s.register("S1", "CS101").registration_id, 1, "النتيجة المعادة")\nraises(StudentNotFound, s.register, "S9", "CS101")\nraises(PrerequisiteNotMet, s.register, "S2", "CS102")'),
        ],
    ),
    dict(
        id="l2-wr-07", title="تسجيل الكل أو لا شيء", kind="معالجة حالات حدية", level=3, topics=["rules"], prelude="service",
        prompt=["أضف إلى الخدمة `register_all(student_id, codes)` عبر `BatchService`: تسجل الطالب في كل المقررات، وإذا فشل واحد تتراجع عن كل ما سُجّل في هذه الدفعة."],
        requirements=["عند النجاح تعيد قائمة التسجيلات بالترتيب.", "عند الفشل تحذف تسجيلات الدفعة فقط، ثم تعيد رفع الاستثناء الأصلي.", "تسجيلات الطالب السابقة للدفعة لا تُمس."],
        hints=["احتفظ بقائمة `done` بما نجح حتى الآن.", "في `except DomainError` مرّ على `done` واستدعِ `self.drop(...)` لكل منها.", "بعد التراجع اكتب `raise` وحدها لإعادة رفع الاستثناء نفسه."],
        starter='''\
class BatchService(RegistrationService):
    def register_all(self, student_id: str, codes: list[str]) -> list[Registration]:
        return [self.register(student_id, code) for code in codes]
''',
        solution='''\
class BatchService(RegistrationService):
    def register_all(self, student_id: str, codes: list[str]) -> list[Registration]:
        done: list[Registration] = []
        try:
            for code in codes:
                done.append(self.register(student_id, code))
        except DomainError:
            for registration in reversed(done):
                self.drop(student_id, registration.course_code)
            raise
        return done
''',
        alternatives=['''\
class BatchService(RegistrationService):
    def register_all(self, student_id, codes):
        done = []
        for code in codes:
            try:
                done.append(self.register(student_id, code))
            except Exception as error:
                for item in done:
                    self.registrations.delete(item.student_id, item.course_code)
                raise error
        return done
'''],
        explain=["هذا تراجع يدوي يشبه `rollback` في قواعد البيانات. الفكرة: لا تترك النظام في منتصف الطريق.", "`raise` دون اسم تعيد رفع الاستثناء الحالي مع مساره الأصلي.", "الخطأ الشائع هو حذف كل تسجيلات الطالب عند الفشل، فيخسر ما سجّله سابقاً. لذلك نتراجع عن محتوى `done` فقط."],
        rubric=["تسجيل ما نجح في قائمة", "التراجع عن الدفعة وحدها", "إعادة رفع الاستثناء الأصلي", "إعادة القائمة عند النجاح"],
        tests=[
            t("نجاح الدفعة", 'b = sample_service(); s = BatchService(b.courses, b.students, b.registrations)\nequal([r.course_code for r in s.register_all("S3", ["CS101", "CS102"])], ["CS101", "CS102"], "النتيجة")'),
            t("الفشل يتراجع عن الدفعة ويحفظ السابق", 'b = sample_service(); s = BatchService(b.courses, b.students, b.registrations)\ns.register("S3", "CS103")\nraises(CourseNotFound, s.register_all, "S3", ["CS101", "CS102", "CS404"])\nequal([r.course_code for r in s.list_for_student("S3")], ["CS103"], "ما بقي للطالب")'),
            t("نوع الاستثناء يبقى كما هو", 'b = sample_service(); s = BatchService(b.courses, b.students, b.registrations)\nerror = raises(PrerequisiteNotMet, s.register_all, "S2", ["CS101", "CS102"])\nequal(error.missing, {"CS101"}, "missing")\nequal(s.list_for_student("S2"), [], "بعد التراجع")'),
            t("دفعة فارغة", 'b = sample_service(); s = BatchService(b.courses, b.students, b.registrations)\nequal(s.register_all("S1", []), [], "دفعة فارغة")'),
        ],
    ),
    dict(
        id="l2-wr-08", title="تبديل مقرر بأمان", kind="معالجة حالات حدية", level=3, topics=["rules"], prelude="service",
        prompt=["يريد الطالب استبدال مقرر بآخر. اكتب `swap(student_id, old, new)` في `SwapService` بحيث لا يخسر مقعده القديم إذا تعذر الجديد."],
        requirements=["عند النجاح يصبح مسجلاً في `new` فقط، وتعيد التسجيل الجديد.", "إذا فشل التسجيل في `new` يبقى مسجلاً في `old`، ويُرفع الاستثناء الأصلي.", "إذا لم يكن مسجلاً في `old` تُرفع `RegistrationNotFound` ولا يُسجَّل في `new`."],
        hints=["ما أول شيء يجب فحصه قبل أي تعديل؟", "سجّل في الجديد أولاً، ولا تحذف القديم إلا بعد النجاح.", "`self.registrations.find(student_id, old)` تعيد `None` إذا لم يكن مسجلاً."],
        starter='''\
class SwapService(RegistrationService):
    def swap(self, student_id: str, old: str, new: str) -> Registration:
        self.drop(student_id, old)
        return self.register(student_id, new)
''',
        solution='''\
class SwapService(RegistrationService):
    def swap(self, student_id: str, old: str, new: str) -> Registration:
        if self.registrations.find(student_id, old) is None:
            raise RegistrationNotFound(f"{student_id} is not registered in {old}")
        registration = self.register(student_id, new)
        self.drop(student_id, old)
        return registration
''',
        alternatives=['''\
class SwapService(RegistrationService):
    def swap(self, student_id, old, new):
        self.drop(student_id, old)
        try:
            return self.register(student_id, new)
        except DomainError:
            self.registrations.add(Registration(student_id, old, date.today()))
            raise
'''],
        explain=["الكود الأولي يحذف أولاً، فإذا كان المقرر الجديد ممتلئاً خسر الطالب المقعدين.", "القاعدة: افحص، ثم نفّذ الخطوة التي قد تفشل، ثم الخطوة التي لا تفشل.", "الحل البديل يحذف ثم يعيد عند الفشل. يعمل هنا، لكنه يغيّر المعرّف، وقد يأخذ طالب آخر المقعد في الفجوة بين الخطوتين."],
        rubric=["فحص التسجيل القديم أولاً", "التسجيل في الجديد قبل الحذف", "بقاء القديم عند الفشل", "إعادة التسجيل الجديد"],
        tests=[
            t("تبديل ناجح", 'b = sample_service(); s = SwapService(b.courses, b.students, b.registrations)\ns.register("S1", "CS101")\nequal(s.swap("S1", "CS101", "CS102").course_code, "CS102", "التسجيل المعاد")\nequal([r.course_code for r in s.list_for_student("S1")], ["CS102"], "مقررات الطالب")'),
            t("الفشل يحفظ المقعد القديم", 'b = sample_service(); s = SwapService(b.courses, b.students, b.registrations)\ns.register("S3", "CS102"); s.register("S1", "CS101")\nraises(CourseFull, s.swap, "S1", "CS101", "CS102")\nequal([r.course_code for r in s.list_for_student("S1")], ["CS101"], "بعد الفشل")'),
            t("غير مسجل في القديم", 'b = sample_service(); s = SwapService(b.courses, b.students, b.registrations)\nraises(RegistrationNotFound, s.swap, "S1", "CS101", "CS102")\nequal(s.list_for_student("S1"), [], "لا تسجيل جديد")'),
        ],
    ),
    dict(
        id="l2-wr-09", title="واجهة أوامر رقيقة", kind="إكمال دالة", level=2, topics=["layers", "http"], prelude="service",
        prompt=["أكمل طبقة العرض: دالة تحوّل سطر أوامر إلى نداء على الخدمة، ولا تحوي أي قاعدة تسجيل."],
        requirements=["تعيد `(exit_code, text)`.", "`register S1 CS102` تنجح بـ `(0, \"registered: S1 -> CS102\")`.", "`drop S1 CS102` تنجح بـ `(0, \"dropped: S1 -> CS102\")`.", "خطأ أعمال: `(1, \"business error: ...\")` مع نص الاستثناء.", "أمر مجهول أو عدد معاملات خاطئ: `(2, \"usage: register|drop STUDENT COURSE\")`."],
        hints=["ابدأ بـ `parts = line.split()` وتأكد أن طولها 3.", "افصل خطأ الاستخدام (رمز 2) عن خطأ الأعمال (رمز 1).", "التقط `DomainError` فقط، ولا تلتقط `Exception` كي لا تخفي الأخطاء البرمجية."],
        starter='''\
USAGE = "usage: register|drop STUDENT COURSE"


def run(service: RegistrationService, line: str) -> tuple[int, str]:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
USAGE = "usage: register|drop STUDENT COURSE"


def run(service: RegistrationService, line: str) -> tuple[int, str]:
    parts = line.split()
    if len(parts) != 3 or parts[0] not in ("register", "drop"):
        return 2, USAGE
    command, student_id, course_code = parts
    try:
        if command == "register":
            service.register(student_id, course_code)
            return 0, f"registered: {student_id} -> {course_code}"
        service.drop(student_id, course_code)
        return 0, f"dropped: {student_id} -> {course_code}"
    except DomainError as error:
        return 1, f"business error: {error}"
''',
        alternatives=['''\
def run(service, line):
    actions = {"register": (service.register, "registered"), "drop": (service.drop, "dropped")}
    try:
        name, student, course = line.split()
        action, label = actions[name]
    except (ValueError, KeyError):
        return 2, "usage: register|drop STUDENT COURSE"
    try:
        action(student, course)
    except DomainError as problem:
        return 1, "business error: " + str(problem)
    return 0, f"{label}: {student} -> {course}"
'''],
        explain=["الدالة تعيد نصاً ولا تطبع، فتُختبر دون التقاط الشاشة، ويمكن أن تستخدمها واجهة أخرى.", "لا توجد هنا كلمة «سعة» ولا «متطلب». إذا وجدت نفسك تكتبها في طبقة العرض فالقاعدة تسربت.", "رمز الخروج غير الصفري يسمح للسكربتات بمعرفة الفشل دون قراءة النص."],
        rubric=["فحص عدد المعاملات", "تمييز 1 عن 2", "التقاط `DomainError` وحدها", "خلوها من قواعد التسجيل"],
        tests=[
            t("تسجيل وحذف", 's = sample_service()\nequal(run(s, "register S1 CS102"), (0, "registered: S1 -> CS102"), "register")\nequal(run(s, "drop S1 CS102"), (0, "dropped: S1 -> CS102"), "drop")'),
            t("خطأ أعمال", 's = sample_service()\nequal(run(s, "register S9 CS102"), (1, "business error: unknown student: S9"), "طالب مجهول")\nequal(run(s, "drop S1 CS102")[0], 1, "رمز الحذف الفاشل")'),
            t("استخدام خاطئ", 's = sample_service(); u = (2, "usage: register|drop STUDENT COURSE")\nequal([run(s, x) for x in ("", "register S1", "list S1 CS1", "register S1 CS1 X")], [u] * 4, "استخدام خاطئ")'),
            t("الأخطاء البرمجية لا تُخفى", 'class Bad:\n    def register(self, *a): raise ZeroDivisionError\n    drop = register\nraises(ZeroDivisionError, run, Bad(), "register S1 CS1")'),
        ],
    ),
    dict(
        id="l2-wr-10", title="تاريخ يمكن اختباره", kind="تغيير سلوك", level=2, topics=["composition", "rules"], prelude="service",
        prompt=["`register` في المحاضرة تستدعي `date.today()` مباشرة، فلا يمكن اختبار التاريخ. احقن الساعة في `ClockedService`."],
        requirements=["المُنشئ يقبل معاملاً رابعاً اختيارياً `clock`، وهو دالة دون معاملات تعيد تاريخاً، وقيمته الافتراضية `date.today`.", "التسجيل الناتج يحمل التاريخ الذي تعيده `clock` **لحظة** التسجيل.", "كل قواعد `register` الأصلية تبقى كما هي."],
        hints=["لا تكتب `clock=date.today()` بأقواس، فهذا يحسب التاريخ مرة واحدة عند تعريف الصنف.", "بعد `super().register(...)` لديك تسجيل بتاريخ اليوم. كيف تستبدله وهو مجمّد؟", "احذف الصف وأضف نسخة بالتاريخ الصحيح، أو غلّف المستودع بحيث يضع التاريخ عند الإضافة."],
        starter='''\
class ClockedService(RegistrationService):
    def __init__(self, courses, students, registrations, clock=date.today) -> None:
        super().__init__(courses, students, registrations)
        self.clock = clock

    def register(self, student_id: str, course_code: str) -> Registration:
        return super().register(student_id, course_code)
''',
        solution='''\
from dataclasses import replace


class StampingRepository:
    """Wraps any repository and stamps the date when a row is added."""

    def __init__(self, inner, clock) -> None:
        self._inner = inner
        self._clock = clock

    def add(self, registration: Registration) -> Registration:
        return self._inner.add(replace(registration, registered_on=self._clock()))

    def __getattr__(self, name):
        return getattr(self._inner, name)


class ClockedService(RegistrationService):
    def __init__(self, courses, students, registrations, clock=date.today) -> None:
        super().__init__(courses, students, StampingRepository(registrations, clock))
        self.clock = clock
''',
        alternatives=['''\
from dataclasses import replace

class ClockedService(RegistrationService):
    def __init__(self, courses, students, registrations, clock=date.today):
        super().__init__(courses, students, registrations)
        self.clock = clock

    def register(self, student_id, course_code):
        row = super().register(student_id, course_code)
        self.registrations.delete(student_id, course_code)
        return self.registrations.add(replace(row, registered_on=self.clock()))
''', '''\
class ClockedService(RegistrationService):
    def __init__(self, courses, students, registrations, clock=date.today):
        super().__init__(courses, students, registrations)
        self.clock = clock

    def register(self, student_id, course_code):
        student = self.students.get(student_id)
        if student is None: raise StudentNotFound(student_id)
        course = self.courses.get(course_code)
        if course is None: raise CourseNotFound(course_code)
        if self.registrations.find(student_id, course_code): raise AlreadyRegistered(course_code)
        missing = course.prerequisites - student.completed_courses
        if missing: raise PrerequisiteNotMet(set(missing))
        if len(self.registrations.list_for_course(course_code)) >= course.capacity: raise CourseFull(course_code)
        return self.registrations.add(Registration(student_id, course_code, self.clock()))
'''],
        explain=["المحاضرة الأولى أوصت بتمرير التاريخ لجعل الاختبار حتمياً، وكود المحاضرة الثانية يخالف ذلك. هذا التمرين يعيد التطبيق.", "الحل النموذجي يغلّف المستودع: قواعد `register` لا تُنسخ، والتاريخ يُضاف عند الحفظ. ستقابل فكرة الغلاف في المحاضرتين 5 و 6.", "أبسط حل في كود تملكه هو تعديل `register` الأصلية لتستخدم `self.clock()` بدل `date.today()`."],
        rubric=["القيمة الافتراضية دالة وليست تاريخاً", "استدعاء الساعة وقت التسجيل", "بقاء القواعد", "عدم ترك صفوف مكررة"],
        tests=[
            t("التاريخ يأتي من الساعة", 'b = sample_service(); s = ClockedService(b.courses, b.students, b.registrations, lambda: date(2026, 1, 2))\nequal(s.register("S1", "CS101").registered_on, date(2026, 1, 2), "registered_on")\nequal([r.registered_on for r in s.list_for_student("S1")], [date(2026, 1, 2)], "الصف المخزن")'),
            t("الساعة تُستدعى في كل تسجيل", 'days = iter([date(2026, 1, 1), date(2026, 1, 9)]); b = sample_service()\ns = ClockedService(b.courses, b.students, b.registrations, lambda: next(days))\nequal([s.register("S1", "CS101").registered_on.day, s.register("S3", "CS101").registered_on.day], [1, 9], "الأيام")'),
            t("القواعد كما هي", 'b = sample_service(); s = ClockedService(b.courses, b.students, b.registrations, lambda: date(2026, 1, 2))\ns.register("S1", "CS102")\nraises(AlreadyRegistered, s.register, "S1", "CS102")\nraises(CourseFull, s.register, "S3", "CS102")\nraises(PrerequisiteNotMet, s.register, "S2", "CS102")\nequal(len(s.list_for_course("CS102")), 1, "عدد الصفوف")'),
            t("القيمة الافتراضية هي اليوم", 'b = sample_service(); s = ClockedService(b.courses, b.students, b.registrations)\nequal(s.register("S1", "CS101").registered_on, date.today(), "التاريخ الافتراضي")'),
        ],
    ),
]
