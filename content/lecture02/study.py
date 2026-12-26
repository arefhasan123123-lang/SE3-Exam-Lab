"""الشرح التفاعلي للمحاضرة 2. أنواع الكتل معرّفة في content/helpers.py."""

from ..helpers import analogy, bullets, callout, check, code, erratum, h, p, practice, section, table, trace, whatif

STUDY = [
    section(
        "layers", "لماذا نقسم النظام إلى طبقات؟", 9, ["layers"],
        "أن تحدد لكل سطر كود الطبقة التي ينتمي إليها، وتكشف التسرب بينها.",
        analogy("عيادة الطبيب", "موظف الاستقبال يسجل اسمك ولا يصف دواءً. الطبيب يقرر العلاج ولا يبحث في الأدراج. أمين الأرشيف يحضر الملف ولا يقرؤه. إذا انتقل الأرشيف من الورق إلى الحاسوب فلن يتغير تشخيص الطبيب، لأنه يطلب الملف بالاسم فقط.",
                ["موظف الاستقبال", "العرض: `cli.py` و `api.py`"], ["الطبيب", "الأعمال: `service.py`"], ["أمين الأرشيف", "الوصول للبيانات: `repositories.py`"], ["بيانات المريض", "المجال: `domain.py`"]),
        table(["الطبقة", "تفعل", "لا تفعل"],
              ["العرض", "تستقبل الطلب، وتعرض النتيجة، وتترجم الأخطاء", "لا قواعد تسجيل ولا SQL"],
              ["الأعمال", "تطبّق القواعد وتنسق بين المستودعات", "لا تعرف HTTP ولا `sqlite3`"],
              ["الوصول للبيانات", "تخزّن الكائنات وتسترجعها", "لا تتخذ قرارات أعمال"],
              ["المجال", "الكائنات وقواعدها الجوهرية", "لا تعتمد على أي طبقة أخرى"]),
        callout("why", "قاعدة الاعتماد: السهم يتجه من الخارج إلى الداخل. العرض يعرف الخدمة، والخدمة لا تعرف العرض. لذلك يمكن إضافة تطبيق موبايل دون لمس القواعد."),
        trace("طلب واحد يمر بثلاث طبقات", '''\
class Repository:
    def __init__(self):
        self.rows = {"CS101": 2}

    def seats(self, code):
        return self.rows.get(code)  #@repo

class Service:
    def __init__(self, repository):
        self.repository = repository

    def can_join(self, code):
        seats = self.repository.seats(code)  #@ask
        if seats is None:  #@rule
            raise LookupError(code)
        return seats > 0  #@ret

def handle(service, code):
    try:
        return "yes" if service.can_join(code) else "full"  #@show
    except LookupError:
        return "not found"  #@tr

service = Service(Repository())
print(handle(service, "CS101"))  #@p1
print(handle(service, "CS999"))  #@p2
''',
              ("show", 1, ["code"], "طبقة العرض تستقبل نصاً وتسأل الخدمة. لا تعرف كم مقعداً بقي ولا أين يُخزَّن الرقم."),
              ("ask", 1, ["code"], "الخدمة لا تملك البيانات، فتطلبها من المستودع بالمعنى الذي يهمها: «المقاعد»."),
              ("repo", 1, ["self.rows", "self.rows.get(code)"], "المستودع وحده يعرف أن التخزين قاموس. لو صار جدول SQL لتغيّر هذا السطر فقط."),
              ("ret", 1, ["seats", "seats > 0"], "القاعدة «يوجد مكان إذا بقي مقعد» مكتوبة هنا مرة واحدة."),
              ("rule", 2, ["seats"], "المقرر الثاني غير موجود. المستودع أعاد `None` دون رأي، والخدمة قررت أن هذا خطأ."),
              ("tr", 1, [], "العرض يترجم الخطأ إلى كلمة يفهمها المستخدم. في HTTP يترجمه إلى 404.")),
        whatif("ماذا لو تسربت طبقة إلى أخرى؟",
               ("القاعدة مكتوبة في واجهة الأوامر", '''\
seats = {"CS101": 0}

def cli_register(code):
    if seats[code] == 0:
        return "full"
    seats[code] -= 1
    return "ok"

def web_register(code):      # نسي المبرمج نسخ القاعدة
    seats[code] -= 1
    return "ok"

print(cli_register("CS101"), web_register("CS101"), seats)''', "الواجهة الثانية قبلت طالباً في مقرر ممتلئ، وصار العدد سالباً. القاعدة المنسوخة تُنسى في مكان ما دائماً."),
               ("الخدمة تعيد رمز HTTP", '''\
def register(code):
    return 409 if code == "FULL" else 201

result = register("FULL")
print("saved" if result else "failed")''', "واجهة الأوامر فحصت القيمة منطقياً، و 409 عدد غير صفري فاعتبرته نجاحاً. الخدمة يجب أن تتكلم لغة الأعمال: ترفع `CourseFull`.")),
        callout("exam", "علامات التسرب التي تبحث عنها في أي كود: `import sqlite3` في الخدمة، و `print` أو رمز 404 في الخدمة، وشرط سعة أو متطلبات في `api.py`، وقرار أعمال داخل المستودع."),
        check("سطر `if len(rows) >= course.capacity: raise CourseFull` ينتمي إلى:", ["العرض", "الأعمال", "الوصول للبيانات"], 1,
              ["العرض يترجم الخطأ بعد وقوعه ولا يقرره.", "صحيح. هذه قاعدة تسجيل، ويجب أن تُطبَّق نفسها على كل الواجهات.", "المستودع يعيد الصفوف فقط ولا يعرف معنى «ممتلئ»."]),
        practice("l2-out-01", "l2-out-10", "l2-bug-08", "mcq-14", "mcq-20"),
    ),
    section(
        "domain", "نموذج المجال: قيم لا تتغير وأخطاء لها أسماء", 9, ["domain"],
        "أن تفسر لماذا جُمّدت الكائنات، ولماذا لكل خطأ أعمال صنفه الخاص.",
        analogy("إيصال مطبوع", "لا يمكن تعديل إيصال بعد طباعته. إذا كان فيه خطأ يُلغى ويُطبع غيره. لذلك يثق الجميع بأن الإيصال الذي في أيديهم هو نفسه الذي صدر.",
                ["الإيصال", "`Registration` مع `frozen=True`"], ["إلغاء وطباعة جديد", "`drop` ثم `register`"], ["ختم رقم الإيصال عند الطباعة", "المستودع يمنح `registration_id`"]),
        code("كائنات القيمة في المحاضرة", '''\
lina = Student("S1", "Lina", frozenset({"CS101"}))
same = Student("S1", "Lina", frozenset({"CS101"}))
print(lina == same, len({lina, same}))

try:
    lina.completed_courses.add("CS102")
except AttributeError as error:
    print(error)
''', prelude="domain", source="domain.py، صفحة 5", note="استُخدمت `frozenset` بدل `set` لسببين: لا يمكن تعديلها، ويمكن أن تدخل في كائن مجمّد قابل للتجزئة."),
        p("أخطاء الأعمال أصناف ترث من `DomainError`. الفائدة أن الواجهة تقرر بناءً على **نوع** الخطأ، ولا تقرأ نص الرسالة الذي قد يتغير."),
        code("خطأ يحمل بيانات", '''\
try:
    raise PrerequisiteNotMet({"CS102", "CS101"})
except DomainError as error:
    print(error)
    print(sorted(error.missing))
''', prelude="domain", source="domain.py، صفحة 6"),
        whatif("ماذا لو عدّلنا النموذج؟",
               ("استخدمنا `set` بدل `frozenset`", '''\
from dataclasses import dataclass

@dataclass(frozen=True)
class Student:
    student_id: str
    completed: set

s = Student("S1", {"CS101"})
s.completed.add("CS999")
print(s.completed == {"CS101", "CS999"})
try:
    hash(s)
except TypeError as error:
    print(error)''', "`frozen` تمنع استبدال الحقل، ولا تمنع تعديل ما بداخله. ولا يمكن تجزئة كائن يحوي `set`."),
               ("كتبنا القيمة الافتراضية `= set()`", '''\
from dataclasses import dataclass

try:
    @dataclass
    class Course:
        code: str
        prerequisites: set = set()
except ValueError as error:
    print("ValueError:", str(error)[:32])''', "`@dataclass` ترفض القيم الافتراضية القابلة للتغيير، وتطلب `default_factory`. فائدة لا تحصل عليها في الأصناف العادية."),
               ("رفعنا `Exception` عادية بنص", '''\
def status(error):
    return 409 if "full" in str(error) else 400

print(status(Exception("CS101 is full")), status(Exception("CS101 has no seats")))''', "تغيّرت صياغة الرسالة فتغيّر رمز الحالة. الاعتماد على النص هش، والاعتماد على النوع ثابت.")),
        erratum("`Course` مطبوع دون المزخرف", "5",
                "كود `domain.py` المطبوع يبدأ بـ `class Course:` مباشرة، مع أنه يستخدم `field(default_factory=frozenset)` و `__post_init__`. السطر `@dataclass(frozen=True)` سقط من النسخة المطبوعة، وهو موجود في ملف الكود المرافق.",
                '''\
from dataclasses import field

class Course:
    code: str
    capacity: int
    prerequisites: frozenset = field(default_factory=frozenset)

    def __post_init__(self):
        if self.capacity < 1:
            raise ValueError("capacity must be at least 1")

print(Course("CS101", 2).code)''',
                '''\
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Course:
    code: str
    capacity: int
    prerequisites: frozenset = field(default_factory=frozenset)

    def __post_init__(self):
        if self.capacity < 1:
            raise ValueError("capacity must be at least 1")

print(Course("CS101", 2).code)''',
                "`field(...)` و `__post_init__` لا معنى لهما خارج `@dataclass`. وجودهما في الكود دليل على أن المزخرف كان هناك. الخلل نفسه في المحاضرة الأولى مع `Book`."),
        callout("trap", "الفرق بين المجموعتين يُحسب من اليسار: `prerequisites - completed` تعطي الناقص. و `set()` هي المجموعة الفارغة، أما `{}` فقاموس."),
        check("ما قيمة `Registration(...).registration_id` قبل حفظه؟", ["0", "`None`", "يُرفع استثناء"], 1,
              ["القيمة الافتراضية في التعريف ليست رقماً.", "صحيح. `None` تعني «لم يُحفظ بعد»، والمستودع هو من يمنح الرقم.", "الحقل له قيمة افتراضية فلا مشكلة في الإنشاء."]),
        practice("l2-out-02", "l2-wr-01", "l2-bug-03", "l2-bug-09", "mcq-12"),
    ),
    section(
        "contracts", "العقد أهم من التخزين", 10, ["contracts"],
        "أن تكتب مستودعاً جديداً يعمل مع الخدمة دون أن تعرف الخدمة بوجوده.",
        analogy("طلب من المتجر", "تكتب في التطبيق «حليب، عدد 2» ولا تكتب «اذهب إلى الرف الثالث». المتجر حر في ترتيب مخزنه. لو كتبت رقم الرف لتعطّل طلبك عند أول إعادة ترتيب.",
                ["قائمة ما تطلبه", "`RegistrationRepository` (العقد)"], ["ترتيب المخزن", "قائمة أو قاموس أو SQLite"], ["رقم الرف", "`commit` و `execute`"]),
        p("العقد مكتوب بـ `Protocol`: يصف ما تحتاجه الخدمة، ولا يصف كيف يُنفَّذ. أي صنف يملك الدوال نفسها يصلح، ولا يحتاج أن يرث أو يستورد شيئاً."),
        trace("كيف يمنح المستودع المعرّف؟", '''\
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Row:
    student: str
    id: int | None = None

class Memory:
    def __init__(self):
        self._rows = []
        self._next_id = 1

    def add(self, row):
        stored = replace(row, id=self._next_id)  #@new
        self._next_id += 1  #@inc
        self._rows.append(stored)  #@app
        return stored  #@ret

    def delete(self, student):
        self._rows = [r for r in self._rows if r.student != student]  #@del

repo = Memory()
mine = Row("S1")
saved = repo.add(mine)  #@a
repo.add(Row("S2"))  #@b
repo.delete("S2")
print(mine.id, saved.id, repo.add(Row("S3")).id)  #@p
''',
              ("new", 1, ["row", "self._next_id"], "الكائن الممرر مجمّد، فلا نستطيع وضع الرقم فيه. نبني نسخة جديدة تحمل المعرّف."),
              ("inc", 1, ["stored", "row.id"], "النسخة لها رقم، والأصل ما زال `None`. العدّاد يستعد للصف التالي."),
              ("ret", 1, ["len(self._rows)"], "نعيد النسخة المخزنة. من يهمل القيمة المعادة يفقد المعرّف."),
              ("del", 1, ["[r.student for r in self._rows]"], "الحذف يبني قائمة جديدة دون الصف. العدّاد لا يتراجع."),
              ("p", 1, ["repo._next_id"], "الصف الجديد يأخذ 3 وليس 2، لأن المعرّفات لا يُعاد استخدامها.")),
        whatif("ماذا لو خالف التنفيذ العقد؟",
               ("المستودع أعاد قائمته الداخلية", '''\
class Leaky:
    def __init__(self):
        self._rows = ["S1", "S2"]

    def list(self):
        return self._rows

repo = Leaky()
repo.list().sort(reverse=True)
print(repo.list())''', "المستدعي رتّب نتيجته فغيّر ترتيب المخزن نفسه. أعد نسخة: `list(self._rows)`."),
               ("`find` ترفع استثناء بدل `None`", '''\
class Strict:
    def find(self, key):
        return {"a": 1}[key]

def exists(repo, key):
    return repo.find(key) is not None

try:
    print(exists(Strict(), "b"))
except KeyError as error:
    print("KeyError", error)''', "العقد يقول `Registration | None`. تنفيذ يخالف المعنى يكسر الخدمة، حتى لو تطابقت أسماء الدوال."),
               ("نسينا دالة في البديل", '''\
class Half:
    def find(self, *args):
        return None

repo = Half()
print(repo.find("S1", "CS1"))
try:
    repo.list_for_course("CS1")
except AttributeError as error:
    print(error)''', "`Protocol` لا يُفحص وقت التشغيل. النقص يظهر عند أول استدعاء للدالة الناقصة فقط.")),
        callout("why", "انعكاس الاعتماد (DIP): بدل أن تعتمد القواعد على قاعدة البيانات، تعتمد القواعد **والقاعدة** معاً على عقد تكتبه القواعد. الجملة المختصرة للامتحان: «السياسة العليا تعتمد على تجريد، لا على تفصيل»."),
        check("أي دالة لا يجب أن تظهر في عقد المستودع؟", ["`find(student_id, course_code)`", "`list_for_course(course_code)`", "`commit()`"], 2,
              ["هذا سؤال تحتاجه الخدمة لفحص التكرار.", "تحتاجها الخدمة لحساب السعة.", "صحيح. لا معنى لها في نسخة الذاكرة، ووجودها يعني أن التخزين بدأ يفرض شكله."]),
        practice("l2-out-04", "l2-out-06", "l2-out-09", "l2-wr-04", "l2-bug-07", "mcq-15", "mcq-16", "mcq-17"),
    ),
    section(
        "register", "قواعد التسجيل: الترتيب والفجوة الزمنية", 11, ["rules"],
        "أن تحدد الاستثناء الأول في أي طلب، وتشرح لماذا لا يكفي القفل بين خادمين.",
        analogy("بوابة المطار", "تُفحص هويتك، ثم تذكرتك، ثم التأشيرة، ثم توفر المقعد. لو بدأ الموظف بالمقعد لقال «الطائرة ممتلئة» لشخص لا يملك تذكرة أصلاً.",
                ["الهوية والرحلة", "`StudentNotFound` ثم `CourseNotFound`"], ["صعدت من قبل؟", "`AlreadyRegistered`"], ["التأشيرة", "`PrerequisiteNotMet`"], ["المقعد", "`CourseFull`"]),
        table(["الترتيب", "السؤال", "الاستثناء"],
              ["1", "الطالب موجود؟", "`StudentNotFound`"], ["2", "المقرر موجود؟", "`CourseNotFound`"], ["3", "مسجل مسبقاً؟", "`AlreadyRegistered`"],
              ["4", "أنجز المتطلبات؟", "`PrerequisiteNotMet`"], ["5", "يوجد مقعد؟", "`CourseFull`"], ["6", "أضف التسجيل", "لا شيء"]),
        code("الترتيب أثناء العمل", '''\
service = sample_service()
service.register("S1", "CS102")          # المقعد الوحيد
for student in ("S9", "S1", "S2", "S3"):
    try:
        service.register(student, "CS102")
    except DomainError as error:
        print(student, type(error).__name__)
''', prelude="service", source="service.py، صفحة 8", note="المقرر ممتلئ في الحالات الأربع، ومع ذلك ظهرت أربعة استثناءات مختلفة. كل طالب توقف عند أول فحص فشل فيه."),
        h("الفجوة بين الفحص والإضافة"),
        p("فحص السعة خطوة، والإضافة خطوة أخرى. بينهما لحظة يمكن أن يدخل فيها طلب ثانٍ. القفل `RLock` يغلق الفجوة داخل برنامج واحد: من يدخل `with self._lock` يُكمل الخطوتين قبل غيره."),
        trace("خادمان ومقعد أخير", '''\
rows = []
CAPACITY = 1

class Server:
    def __init__(self, name):
        self.name = name

    def check(self):
        self.allowed = len(rows) < CAPACITY  #@check

    def insert(self):
        if self.allowed:  #@test
            rows.append(self.name)  #@ins

a, b = Server("A"), Server("B")
a.check()  #@ac
b.check()  #@bc
a.insert()
b.insert()
print(rows, "capacity:", CAPACITY)  #@p
''',
              ("check", 1, ["self.name", "len(rows)"], "الخادم A يرى صفراً من المسجلين، فيحصل على إذن."),
              ("check", 2, ["self.name", "len(rows)"], "الخادم B يفحص قبل أن يحفظ A، فيرى الصفر نفسه."),
              ("ins", 1, ["self.name", "rows"], "A يحفظ. المقعد شُغل الآن."),
              ("test", 2, ["self.name", "self.allowed", "len(rows)"], "B ما زال يحمل إذناً قديماً، مع أن العدد تغيّر."),
              ("p", 1, ["len(rows)"], "طالبان في مقعد واحد. القفل في كل خادم لا يرى الآخر، والحل قيد أو معاملة في قاعدة البيانات المشتركة.")),
        callout("trap", "الجواب «نضيف قفلاً» خاطئ لسؤال الخادمين: القفل موجود فعلاً في الكود. الكلمة المفتاحية هي **ذري (atomic)**، والحل معاملة مع قيد فريد أو قفل على مستوى الصف."),
        erratum("تاريخ لا يمكن اختباره", "8",
                "الدالة `register` تستدعي `date.today()` في داخلها. المحاضرة الأولى أوصت بتمرير التاريخ كمعامل كي يكون الاختبار حتمياً، ولا يوجد هنا مكان لتمريره.",
                '''\
service = sample_service()
registration = service.register("S1", "CS101")
print(registration.registered_on == date(2026, 10, 1))''',
                '''\
from dataclasses import replace

class StampingRepository(InMemoryRegistrationRepository):
    def __init__(self, clock):
        super().__init__()
        self.clock = clock

    def add(self, registration):
        return super().add(replace(registration, registered_on=self.clock()))

base = sample_service()
service = RegistrationService(base.courses, base.students, StampingRepository(lambda: date(2026, 10, 1)))
print(service.register("S1", "CS101").registered_on == date(2026, 10, 1))''',
                "ليس خطأً يوقف البرنامج، لكنه يمنع كتابة اختبار يتحقق من التاريخ. الحل حقن «ساعة» يمكن استبدالها، وهنا وضعناها في المستودع دون لمس الخدمة. ستكتب صيغة أكمل في تمرين «تاريخ يمكن اختباره».", prelude="service", note=True),
        check("طالب ينقصه متطلب يطلب مقرراً ممتلئاً. ما الاستثناء؟", ["`CourseFull`", "`PrerequisiteNotMet`", "الاثنان معاً"], 1,
              ["السعة آخر فحص في الترتيب.", "صحيح. المتطلبات قبل السعة.", "أول `raise` ينهي الدالة."]),
        practice("l2-out-03", "l2-out-07", "l2-out-08", "l2-out-11", "l2-wr-07", "l2-wr-08", "l2-bug-02", "l2-bug-04", "mcq-11", "mcq-18"),
    ),
    section(
        "http", "العميل والخادم: ترجمة الأخطاء إلى رموز", 9, ["http"],
        "أن تختار رمز الحالة الصحيح، وتكتب دالة ترجمة لا تخطئ مع الأصناف الأبناء.",
        analogy("مترجم فوري", "الطبيب يقول «حساسية بنسلين»، والمترجم ينقلها بلغة المريض دون أن يضيف تشخيصاً. إذا سمع كلمة لا يعرفها لا يخترع معنى لها.",
                ["الطبيب", "الخدمة ترفع `CourseFull`"], ["المترجم", "`_error_status`"], ["لغة المريض", "`409 Conflict`"]),
        p("العميل يعرف المسارات والرموز فقط، ولا يعرف قاعدة البيانات. والخادم يعامل كل طلب كطلب مستقل (stateless): لا يتذكر الطلب السابق، وكل ما يحتاجه موجود في الطلب نفسه."),
        table(["الرمز", "متى؟", "مثال"],
              ["200", "قراءة ناجحة", "`GET /courses`"], ["201", "أُنشئ مورد جديد", "`POST /registrations`"], ["204", "نجاح دون محتوى", "`DELETE /registrations`"],
              ["400", "صياغة الطلب خاطئة", "JSON غير صالح"], ["404", "المورد غير موجود", "`StudentNotFound`"], ["409", "الطلب سليم لكن الحالة تمنعه", "`AlreadyRegistered`"]),
        code("دالة الترجمة", '''\
from http import HTTPStatus

def error_status(error):
    if isinstance(error, (StudentNotFound, CourseNotFound, RegistrationNotFound)):
        return HTTPStatus.NOT_FOUND
    if isinstance(error, (AlreadyRegistered, CourseFull, PrerequisiteNotMet)):
        return HTTPStatus.CONFLICT
    return HTTPStatus.BAD_REQUEST

for error in (CourseNotFound(), CourseFull(), DomainError()):
    status = error_status(error)
    print(status.value, status.phrase)
''', prelude="domain", source="api.py، صفحة 9", note="`isinstance` مع `tuple` تعني «أي واحد منها». والسطر الأخير مصير كل خطأ أعمال لم يُذكر."),
        whatif("ماذا لو تغيّرت الترجمة؟",
               ("قارنا النوع بـ `type(error) ==`", '''\
class CourseArchived(CourseNotFound):
    pass

error = CourseArchived()
print(type(error) == CourseNotFound, isinstance(error, CourseNotFound))''', "المقارنة المباشرة لا ترى الأبناء، فيسقط الخطأ الجديد إلى القيمة الافتراضية.", "domain"),
               ("وضعنا `DomainError` أولاً", '''\
def error_status(error):
    if isinstance(error, DomainError):
        return 400
    if isinstance(error, CourseNotFound):
        return 404

print(error_status(CourseNotFound()))''', "الفرع العام ابتلع الجميع. الترتيب من الخاص إلى العام.", "domain")),
        callout("exam", "للتفريق بين 400 و 409: هل يمكن أن ينجح **الطلب نفسه حرفياً** لاحقاً؟ إذا نعم (مقعد شغر) فهو 409. إذا كان خاطئاً مهما انتظرت (JSON مكسور) فهو 400."),
        erratum("واجهة HTTP تتخطى الخدمة", "9",
                "في ملف `api.py` المرافق، المسار `GET /courses` يستدعي `service.courses.list()` و `service.registrations.list_for_course(...)`، أي يصل إلى المستودعات من خلال الخدمة. نص المحاضرة يقول إن الواجهة تعتمد على الخدمة فقط.",
                '''\
service = sample_service()
service.register("S1", "CS101")
# طبقة العرض تمسك المستودع بنفسها
print([(c.code, len(service.registrations.list_for_course(c.code))) for c in service.courses.list()][:2])''',
                '''\
class CatalogService(RegistrationService):
    def catalog(self):
        return [(c.code, len(self.registrations.list_for_course(c.code))) for c in self.courses.list()]

base = sample_service()
service = CatalogService(base.courses, base.students, base.registrations)
service.register("S1", "CS101")
print(service.catalog()[:2])     # العرض يطلب من الخدمة فقط''',
                "الناتج واحد، لكن الأول يجعل العرض معتمداً على شكل المستودعات. إذا تغيّر العقد ستعدّل الواجهة أيضاً. الأنظف إضافة دالة استعلام إلى الخدمة.", prelude="service", note=True),
        check("العميل أرسل `{\"student_id\": \"S1\"` دون إغلاق القوس. ما الرمز؟", ["400", "409", "404"], 0,
              ["صحيح. الصياغة نفسها خاطئة ولن تنجح مهما تغيّرت حالة النظام.", "409 لطلب سليم الصياغة يتعارض مع الحالة.", "404 عندما يكون الطلب مفهوماً والمورد غير موجود."]),
        practice("l2-out-05", "l2-wr-05", "l2-wr-09", "l2-bug-05", "l2-bug-06", "l2-bug-10", "mcq-13"),
    ),
    section(
        "composition", "نقطة التركيب والاختبار على مستويين", 8, ["composition"],
        "أن تبدّل التخزين في مكان واحد، وتختار نوع الاختبار المناسب لكل سؤال.",
        analogy("لوحة الكهرباء", "الغسالة لا تختار من أين تأتي الكهرباء. لوحة واحدة في البيت توصل الأجهزة بالشبكة أو بالمولدة. تبديل المصدر مفتاح واحد، ولا يفتح أحد الغسالة.",
                ["لوحة الكهرباء", "`bootstrap.py`"], ["الأجهزة", "`RegistrationService` وبقية الطبقات"], ["الشبكة أو المولدة", "SQLite أو الذاكرة"]),
        code("بناء النظام في مكان واحد", '''\
def build_in_memory(courses, students):
    return RegistrationService(
        courses=InMemoryCourseRepository(courses),
        students=InMemoryStudentRepository(students),
        registrations=InMemoryRegistrationRepository(),
    )

service = build_in_memory([Course("CS1", "One", 1)], [Student("S1", "Lina")])
print(service.register("S1", "CS1").registration_id)
print(type(service.registrations).__name__)
''', prelude="service", source="bootstrap.py، صفحة 9", note="`build_sqlite` في الملف الأصلي تفعل الشيء نفسه بأصناف SQLite. لا يعرف أي ملف آخر أسماء هذه الأصناف."),
        table(["", "اختبار وحدة", "اختبار تكامل"],
              ["التخزين", "نسخة الذاكرة", "SQLite مؤقتة"], ["السرعة", "سريع جداً", "أبطأ"], ["ماذا يثبت؟", "القواعد صحيحة", "القواعد تعمل عبر الحدود"], ["مثال", "`test_capacity_is_enforced`", "`test_registration_survives_reopen`"]),
        callout("why", "الاختباران يستخدمان **الخدمة نفسها** دون تعديل. اختبار «التسجيل يبقى بعد إعادة فتح قاعدة البيانات» لا يمكن كتابته إلا لأن التخزين خلف عقد."),
        whatif("ماذا لو أنشأت الخدمة مستودعها بنفسها؟",
               ("مستودع داخل المُنشئ", '''\
class Service:
    def __init__(self):
        self.repository = {"rows": []}      # ثابت لا يُستبدل

first, second = Service(), Service()
first.repository["rows"].append("S1")
print(len(second.repository["rows"]))''', "كل خدمة تملك مخزناً منفصلاً، ولا يمكن تمرير بديل للاختبار ولا مشاركة التخزين.")),
        check("أردنا التأكد أن قيد `UNIQUE` في SQLite يعمل. أي اختبار؟", ["وحدة بنسخة الذاكرة", "تكامل بقاعدة مؤقتة", "لا حاجة لاختبار"], 1,
              ["نسخة الذاكرة لا تحوي القيد أصلاً، فالاختبار لا يلمسه.", "صحيح. نختبر سلوك قاعدة البيانات الحقيقية.", "القيد جزء من سلامة البيانات، ويستحق الاختبار."]),
        practice("l2-wr-10", "l2-wr-06", "l2-bug-08", "mcq-19"),
    ),
    section(
        "review", "ورقة المراجعة: المعمارية الطبقية", 6, ["layers", "domain", "contracts", "rules", "http", "composition"],
        "أن تراجع كل ما قد يُسأل عنه في صفحة واحدة.",
        table(["إذا رأيت", "تذكّر"],
              ["ترتيب فحوص متغيّر", "أول `raise` يفوز، حتى لو تحقق أكثر من سبب"],
              ["`A - B`", "ما في A وليس في B"],
              ["`isinstance` متتالية", "الخاص قبل العام، والأبناء مشمولون"],
              ["`frozen=True`", "كائن جديد بدل التعديل، واستخدم القيمة المعادة من `add`"],
              ["`>` مع السعة", "الفحص قبل الإضافة يحتاج `>=`"],
              ["حذف داخل حلقة `for`", "يقفز فوق عناصر. ابنِ قائمة جديدة"],
              ["`except` ثم `print` في الخدمة", "الخطأ ابتُلع، والواجهة ستعلن نجاحاً"]),
        h("تعريفات بجملة واحدة"),
        table(["المصطلح", "الجملة"],
              ["قاعدة الاعتماد", "الطبقة الداخلية لا تستورد طبقة خارجية"],
              ["المستودع (Repository)", "واجهة تجعل التخزين يبدو كمجموعة كائنات"],
              ["انعكاس الاعتماد", "القواعد والتفاصيل تعتمدان معاً على تجريد"],
              ["نقطة التركيب", "المكان الوحيد الذي يعرف الأصناف الملموسة"],
              ["stateless", "الخادم لا يتذكر الطلب السابق"],
              ["ذري (atomic)", "خطوتان تُنفَّذان كوحدة لا يدخل بينهما أحد"]),
        h("قبل أن تسلّم الورقة"),
        bullets("في سؤال الترتيب: رقّم الفحوص، ثم اسأل عن كل طلب أين يتوقف.",
                "في سؤال الكتابة: الفحوص، ثم الخطوة التي قد تفشل، ثم الخطوة المضمونة.",
                "في سؤال التصميم: سمِّ الطبقة وسبب الانتهاك، ولا تكتفِ بقول «غير صحيح»."),
        check("ما أقصر دليل على نجاح الفصل المعماري؟", ["عدد الملفات كبير", "إضافة تخزين جديد دون تعديل `service.py` ولا اختباراتها", "كل الأصناف ترث من `ABC`"], 1,
              ["تقسيم الملفات لا يعني فصل المسؤوليات.", "صحيح. هذا ما تطلبه المهمة الثالثة في المحاضرة.", "العقود هنا `Protocol` ولا وراثة فيها أصلاً."]),
    ),
]
