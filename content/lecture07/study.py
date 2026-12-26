"""الشرح التفاعلي للمحاضرة 7."""

from ..helpers import analogy, bullets, callout, check, code, erratum, h, p, practice, section, table, trace, whatif

STUDY = [
    section(
        "conditions", "عندما تتحول الشروط إلى آلة", 7, ["conditions"],
        "أن تعرف متى تصبح سلسلة `if` على الحالة مشكلة، ومتى تكفي.",
        analogy("إشارة المرور", "السائق لا يحفظ قائمة شروط: «إذا كان اللون أحمر وكنت أريد المرور فـ...». ينظر إلى اللون الحالي، وكل لون يحدد ما هو مسموح وما اللون التالي.",
                ["الإشارة", "السياق"], ["اللون الحالي", "كائن الحالة"], ["اللون التالي", "الانتقال"]),
        p("الشروط ليست عيباً بحد ذاتها. المشكلة أن السؤال نفسه «ما الحالة؟» يتكرر في كل دالة. إضافة حالة «مؤرشف» تعني فرعاً جديداً في `publish` و `edit` وكل ما يأتي بعدهما."),
        table(["المشكلة", "التنفيذ الساذج", "مع State"],
              ["أين سلوك الحالة؟", "داخل كل دالة في السياق", "في صنف الحالة"],
              ["أين الانتقال؟", "مبعثر في الشروط", "داخل الحالة نفسها"],
              ["حالة جديدة", "تعدّل كل دالة", "تضيف صنفاً"],
              ["الاختبار", "تجهيز السياق كاملاً", "كل حالة بمعزل"]),
        code("الطريقة الساذجة وخطؤها الشهير", '''\
class Doc:
    def __init__(self):
        self.state = "draft"

    def publish(self):
        if self.state == "draft":
            self.state = "moderation"
        if self.state == "moderation":
            self.state = "published"

doc = Doc()
doc.publish()
print(doc.state)
''', note="نداء واحد قفز مرحلتين. `if` الثانية رأت القيمة التي كتبتها الأولى، وكان يجب أن تكون `elif`."),
        whatif("ثلاث طرق للآلة نفسها",
               ("صححناها بـ `elif`", '''\
class Doc:
    state = "draft"
    def publish(self):
        if self.state == "draft":
            self.state = "moderation"
        elif self.state == "moderation":
            self.state = "published"

doc = Doc()
doc.publish()
print(doc.state)''', "تعمل. لكن كل دالة أخرى ستعيد السلسلة نفسها."),
               ("جدول انتقالات", '''\
NEXT = {"draft": "moderation", "moderation": "published"}
state = "draft"
state = NEXT.get(state, state)
print(state)''', "ممتاز إذا كان الفرق بين الحالات هو الوجهة فقط."),
               ("كائن لكل حالة", '''\
class Draft:
    name = "draft"
    def publish(self): return Moderation()

class Moderation:
    name = "moderation"
    def publish(self): return self

state = Draft()
state = state.publish()
print(state.name)''', "أنسب عندما يكون لكل حالة سلوك وقواعد خاصة.")),
        callout("exam", "الشرط `if self.playing` مكرراً في عدة حالات إشارة إلى **حدود خاطئة**: إما مكانه السياق، أو هو حالة لم تسمّها بعد (سؤال الأتمتة 99)."),
        check("أضفنا حالة «مجدول» إلى صنف ساذج فيه خمس دوال تفحص الحالة. أين نعدّل؟", ["في صنف واحد جديد", "في كل دالة تتأثر بالحالة"], 1,
              ["هذا مع State.", "صحيح. وهذا سبب المشكلة."]),
        practice("l7-out-03", "l7-out-08", "l7-wr-03", "l7-wr-07", "l7-wr-10", "l7-bug-11", "mcq-97", "mcq-99"),
    ),
    section(
        "contract", "السياق والحالة: من يعرف ماذا؟", 11, ["contract"],
        "أن تكتب سياقاً يفوّض وحالة تنتقل، وتعرف أين توضع كل معلومة.",
        analogy("موظف ومناوبات", "رقم الطوارئ واحد، والمناوب يتغير. من يتصل لا يسأل من المناوب. والمناوب يعرف متى تنتهي نوبته ولمن يسلّم. دفتر الحالات يبقى في المكتب ولا يذهب مع أحد.",
                ["رقم الطوارئ", "السياق: `Document`"], ["المناوب", "`_state`"], ["تسليم النوبة", "`change_state(...)`"], ["الدفتر في المكتب", "بيانات السياق"]),
        bullets("السياق **يحمل** البيانات والحالة الحالية، ويفوّض كل حدث إليها.", "الحالة **تقرر** السلوك والانتقال، وتعرف السياق عبر `self.document`.", "العقد `DocumentState` يضمن أن كل حالة تجيب عن كل الأحداث.", "لا يوجد في السياق سؤال عن نوع الحالة."),
        trace("نداءان متطابقان وسلوكان مختلفان", '''\
class Draft:
    name = "draft"

    def __init__(self, doc):
        self.doc = doc

    def publish(self):
        self.doc.state = Review(self.doc)  #@move

class Review:
    name = "review"

    def __init__(self, doc):
        self.doc = doc  #@keep

    def publish(self):
        return "waiting for admin"  #@wait

class Doc:
    def __init__(self):
        self.state = Draft(self)  #@init

    def publish(self):
        return self.state.publish()  #@deleg

doc = Doc()
print(doc.publish(), doc.state.name)
print(doc.publish(), doc.state.name)
''',
              ("init", 1, ["type(self).__name__"], "السياق يمرر نفسه إلى أول حالة، كي تستطيع نقله لاحقاً."),
              ("deleg", 1, ["self.state.name"], "السياق لا يسأل عن الحالة. يفوّض فقط."),
              ("move", 1, ["self.name", "type(self.doc).__name__"], "المسودة تنشئ الحالة التالية وتضعها في السياق."),
              ("keep", 1, ["type(doc).__name__"], "الحالة الجديدة تحفظ السياق نفسه، لا نسخة منه."),
              ("deleg", 2, ["self.state.name"], "السطر نفسه، والكائن خلفه تغيّر."),
              ("wait", 1, ["self.name"], "سلوك مختلف دون أي `if`.")),
        whatif("أين تنكسر الآلة؟",
               ("مررنا الصنف بدل كائن", '''\
class OtherDraft(Draft):
    def publish(self, role):
        self.document.change_state(Moderation)

doc = Document("x")
doc.change_state(OtherDraft(doc))
doc.publish()
print(doc.state)
try:
    doc.publish("admin")
except TypeError as error:
    print("TypeError")''', "الاسم يظهر صحيحاً لأنه خاصية صنف، ثم يفشل أول نداء.", "document"),
               ("مررنا `self` بدل `self.document`", '''\
class OtherDraft(Draft):
    def publish(self, role):
        self.document.change_state(Moderation(self))

doc = Document("v1")
doc.change_state(OtherDraft(doc))
doc.publish()
try:
    doc.edit("v2")
except AttributeError as error:
    print(error)
print(doc.content)''', "الحالة الجديدة تظن أن كائن المسودة هو المستند.", "document"),
               ("أسندنا إلى `self`", '''\
class Closed:
    def push(self, door):
        self = Opened()

class Opened: pass

class Door:
    state = Closed()

door = Door()
door.state.push(door)
print(type(door.state).__name__)''', "`self` اسم محلي. الباب لم يتغير."),
               ("احتفظنا بحالة قديمة", '''\
doc = Document("v1")
old = doc._state
doc.publish()
doc.publish("admin")
old.edit("hacked")
print(doc.state, doc.content)''', "الكائن القديم ما زال يعرف المستند، فتجاوز حماية `Published`.", "document")),
        table(["المعلومة", "مكانها", "السبب"],
              ["المحتوى، والقائمة، و `playing`", "السياق", "تبقى بعد الانتقال"],
              ["عدد محاولات هذه الزيارة", "الحالة", "تبدأ من الصفر مع كل دخول"],
              ["تاريخ الجدولة", "الحالة", "لا معنى له خارجها"]),
        erratum("«يُمرَّر `self`» والكود يمرر `self.document`", "بنك الأسئلة 17",
                "سؤال 91 يقول إن `self` يُمرَّر عند إنشاء `Moderation(self.document)`. ما يُمرَّر هو المستند، لا كائن الحالة.",
                '''\
doc = Document("x")
doc.change_state(Moderation(doc._state))
doc.publish("admin")''',
                '''\
doc = Document("x")
doc.change_state(Moderation(doc))
doc.publish("admin")
print(doc.state)''',
                "الجواب الرسمي «لتعرف الحالة الجديدة سياقها» صحيح. لكن لا تكتب `Moderation(self)` في ورقتك.", prelude="document"),
        callout("why", "بعد `change_state(...)` تستمر الدالة القديمة حتى نهايتها، و `self` فيها ما زالت الحالة السابقة. لا تضع عملاً مهماً بعد الانتقال."),
        check("حالتان في كائن واحد مشترك بين مستندين، وفيه مرجع `document`. ما المشكلة؟", ["لا مشكلة، نوفر ذاكرة", "آخر مستند يكتب نفسه يصبح هو المتأثر", "يُرفع خطأ عند الإنشاء"], 1,
              ["انظر سؤال «حالة مشتركة بين كائنين».", "صحيح. أنشئ حالة لكل سياق.", "لا يظهر أي خطأ، وهذا أخطر."]),
        practice("l7-out-04", "l7-out-05", "l7-out-06", "l7-out-09", "l7-out-11", "l7-wr-01", "l7-wr-02", "l7-wr-04", "l7-bug-02", "l7-bug-03", "l7-bug-04", "l7-bug-08", "mcq-90", "mcq-91", "mcq-98", "mcq-100"),
    ),
    section(
        "document", "دورة حياة المستند", 8, ["document"],
        "أن تتوقع الحالة والرسالة لكل نداء من جدول واحد.",
        analogy("إعلان في لوحة الكلية", "تكتب المسودة، ثم تسلّمها للمكتب، ولا يعلّقها إلا الموظف المسؤول. إن عدّلت النص بعد التسليم أعدت العملية من البداية. وبعد التعليق لا أحد يكتب على الورقة.",
                ["التسليم للمكتب", "`draft -> moderation`"], ["الموظف المسؤول", "`role=\"admin\"`"], ["بعد التعليق", "`published`"]),
        table(["الحالة", "`publish(role)`", "`edit(text)`"],
              ["Draft", "إلى Moderation لأي دور", "يغيّر النص ويبقى"],
              ["Moderation", "المدير: إلى Published. غيره: `PermissionError`", "يغيّر النص ويعود إلى Draft"],
              ["Published", "يطبع رسالة ولا يتغير", "`PermissionError`"]),
        code("الخرج الرسمي من المحاضرة", '''\
doc = Document("Draft text")
print("state:", doc.state)
doc.edit("Better draft text")
doc.publish()
print("state:", doc.state)
try:
    doc.publish(role="author")
except PermissionError as exc:
    print("blocked:", exc)
doc.publish(role="admin")
print("state:", doc.state)
''', prelude="document", source="state.py، صفحة 5", note="الأسطر التي فيها `->` تطبعها أصناف الحالات، لا كود العميل."),
        whatif("تجارب على المسار",
               ("المدير ينشر من المسودة", '''\
doc = Document("x")
doc.publish("admin")
print(doc.state)''', "`Draft.publish` لا تستخدم `role`. يلزم نداء ثانٍ.", "document"),
               ("تعديل أثناء المراجعة", '''\
doc = Document("v1")
doc.publish()
doc.edit("v2")
print(doc.state, doc.content)''', "عاد إلى المسودة، ويحتاج مراجعة جديدة.", "document"),
               ("نشر مرتين", '''\
doc = Document("x")
doc.publish()
doc.publish("admin")
doc.publish("author")
print(doc.state)''', "لا استثناء. التكرار آمن (idempotent)، والدور لا يُفحص.", "document"),
               ("غيّرنا الحالة قبل فحص الدور", '''\
class Hasty(Moderation):
    def publish(self, role):
        self.document.change_state(Published(self.document))
        if role != "admin":
            raise PermissionError("no")

doc = Document("x")
doc.change_state(Hasty(doc))
try:
    doc.publish("author")
except PermissionError:
    print(doc.state)''', "رُفع الاستثناء بعد النشر. الاستثناء لا يتراجع عن شيء.", "document")),
        callout("trap", "القيمة الافتراضية `role=\"author\"` موجودة في السياق فقط. نداء `doc.publish()` في المراجعة يعني كاتباً، فيُرفض."),
        check("مستند في المراجعة. نُفّذ `edit(\"b\")` ثم `publish(\"admin\")`. ما الحالة؟", ["published", "moderation", "draft"], 1,
              ["التعديل أعاده إلى المسودة أولاً.", "صحيح. من المسودة إلى المراجعة فقط.", "النداء الثاني نقله."]),
        practice("l7-out-01", "l7-wr-05", "l7-wr-09", "l7-bug-01", "l7-bug-10", "mcq-85", "mcq-86", "mcq-87", "mcq-88", "mcq-89"),
    ),
    section(
        "player", "مشغّل الصوت: جاهز ومقفل ويعمل", 8, ["player"],
        "أن تتابع الحالة و `playing` و `index` معاً بعد كل زر.",
        analogy("هاتف في الجيب", "الموسيقى تعمل، تقفل الشاشة وتضعه في جيبك. الأزرار لا تستجيب، والموسيقى مستمرة. تفك القفل فتجد المشغل كما تركته.",
                ["قفل الشاشة", "`LockedState`"], ["الموسيقى مستمرة", "`player.playing` بقيت `True`"], ["كما تركته", "العودة إلى Playing"]),
        table(["الزر", "Ready", "Playing", "Locked"],
              ["`click_play`", "يبدأ، إلى Playing", "يوقف، إلى Ready", "لا شيء"],
              ["`click_lock`", "إلى Locked", "إلى Locked", "Playing إن كان يعمل، وإلا Ready"],
              ["`click_next`", "الأغنية التالية", "الأغنية التالية", "لا شيء"],
              ["`click_previous`", "السابقة", "السابقة", "لا شيء"]),
        trace("القفل أثناء التشغيل", '''\
class Player:
    def __init__(self):
        self.playing = False
        self.state = "ready"

    def click_play(self):
        if self.state == "ready":
            self.playing, self.state = True, "playing"  #@play

    def click_lock(self):
        if self.state != "locked":
            self.state = "locked"  #@lock
        else:
            self.state = "playing" if self.playing else "ready"  #@unlock

p = Player()
p.click_play()
p.click_lock()
p.click_play()
p.click_lock()
print(p.state, p.playing)  #@end
''',
              ("play", 1, ["self.state"], "نسخة مبسطة بالشروط لنتابع القيم. قبل التنفيذ كانت الحالة `ready`."),
              ("lock", 1, ["self.state", "self.playing"], "القفل يغيّر الحالة فقط. `playing` لا تُمس."),
              ("unlock", 1, ["self.state", "self.playing"], "ضغطة التشغيل تجاهلها القفل. الآن نسأل السياق: هل كان يعمل؟"),
              ("end", 1, ["p.state", "p.playing"], "عدنا إلى `playing`.")),
        code("الالتفاف في القائمة", '''\
p = AudioPlayer(["A", "B", "C"])
p.click_previous()
print(p.index, p.playlist[p.index])
p.click_next()
print(p.index, p.playlist[p.index])
print(-1 % 3, 3 % 3)
''', prelude="player", note="ناتج `%` مع عدد موجب لا يكون سالباً في Python، لذلك يعمل `previous` من الصفر دون شرط."),
        whatif("تعديلات خطرة",
               ("نسينا `stop_playback`", '''\
class Rude(PlayingState):
    def click_play(self):
        self.player.change_state(ReadyState(self.player))

p = AudioPlayer(["A"])
p.start_playback()
p.change_state(Rude(p))
p.click_play()
print(p.state, p.playing)''', "الحالة تقول جاهز، والموسيقى تعمل. بيانات السياق يجب أن تتغير مع الحالة.", "player"),
               ("حذفنا الأقواس في الالتفاف", '''\
index, size = 2, 3
print(index + 1 % size, (index + 1) % size)''', "`%` أسبق من `+`. الأولى تخرج عن القائمة."),
               ("أنشأنا `PlayerState` مباشرة", '''\
print(PlayerState(None).name, PlayerState(None).click_play())''', "ترث `ABC` لكن بلا دوال مجردة، فلا يُمنع إنشاؤها.", "player")),
        erratum("نقطة التحقق 2 تطلب إضافة دالة موجودة", "7",
                "تطلب «أضف حدث `click_next()` في الحالة المقفلة». `LockedState` ترثها فعلاً من `PlayerState`، وجسمها فارغ، فالمشغل يتجاهل الزر دون أي إضافة.",
                '''\
p = AudioPlayer(["A", "B"])
p.click_lock()
print("click_next" in vars(LockedState))
p.click_next()
print(p.state, p.index)''',
                '''\
class ExplicitLocked(LockedState):
    def click_next(self) -> None:
        """Ignored on purpose: a locked player does not react."""

p = AudioPlayer(["A", "B"])
p.change_state(ExplicitLocked(p))
p.click_next()
print("click_next" in vars(ExplicitLocked))
print(p.state, p.index)''',
                "السلوك واحد. الفرق أن الكتابة الصريحة توثق أن التجاهل قرار، لا نسيان. والمطلوب الحقيقي في النقطة هو الاختبار الذي يثبت القرار.", prelude="player"),
        check("المشغل يعمل، ثم `click_lock` و `click_next` و `click_lock`. ما الحالة وما الأغنية؟", ["ready والأغنية الثانية", "playing والأغنية الأولى", "playing والأغنية الثانية"], 1,
              ["القفل لا يوقف التشغيل، ويتجاهل التخطي.", "صحيح.", "التخطي حدث أثناء القفل."]),
        practice("l7-out-02", "l7-out-07", "l7-wr-08", "l7-bug-07", "l7-bug-09", "mcq-93", "mcq-94", "mcq-95"),
    ),
    section(
        "refusal", "تجاهل أم رفض؟", 6, ["refusal"],
        "أن تختار بين زر لا يستجيب واستثناء واضح، وتختبر ما اخترت.",
        analogy("باب المصعد وباب الخزنة", "تضغط زر المصعد وهو يتحرك فلا يحدث شيء، ولا أحد يشتكي. تدخل رقماً خاطئاً في خزنة، فتصدر إنذاراً. الأول تفاعل، والثاني عملية لها عواقب.",
                ["المصعد", "`LockedState.click_play`"], ["الخزنة", "`Moderation.publish(\"author\")`"]),
        table(["السؤال", "تجاهل", "رفض"],
              ["ماذا يرى المستدعي؟", "لا شيء", "استثناء"],
              ["متى يناسب؟", "تفاعل واجهة", "عملية لها عواقب"],
              ["الخطر", "قد يظن أنها نجحت", "يجب أن يعالجه"],
              ["في الكود", "دالة فارغة أو `get(key, state)`", "`raise` أو `table[key]`"]),
        code("استثناء واحد لكل الانتقالات المرفوضة", '''\
class InvalidTransition(Exception):
    def __init__(self, state, event):
        super().__init__(f"{event} is not allowed in {state}")

def refuse(state, event):
    raise InvalidTransition(state, event)

try:
    refuse("published", "edit")
except InvalidTransition as error:
    print(error)
''', note="جواب «مهمة 2»: العميل يلتقط نوعاً واحداً، ويبقى `PermissionError` لمشكلات الصلاحية الحقيقية."),
        whatif("اختبار لا يكفي",
               ("نفحص الحالة فقط", '''\
class Sneaky(AudioPlayer):
    def click_play(self):
        self.start_playback()
        super().click_play()

p = Sneaky(["A"])
p.click_lock()
p.click_play()
print(p.state == "locked", p.playing)''', "الحالة سليمة، والموسيقى بدأت سراً. افحص السياق كله.", "player"),
               ("نفحص الاستثناء فقط", '''\
state = "review"
try:
    state = "live"
    raise PermissionError("author")
except PermissionError:
    print("refused", state)''', "الرفض وصل بعد أن تغيّرت الحالة. افحصها بعد الاستثناء.")),
        check("زر «حذف الحساب» ضُغط في حالة غير مناسبة. ماذا تختار؟", ["تجاهل صامت", "رفض واضح"], 1,
              ["المستخدم سيظن أن الحساب حُذف.", "صحيح. عملية لها عواقب."]),
        practice("l7-out-10", "l7-wr-06", "l7-wr-11", "l7-bug-05", "l7-bug-06", "mcq-92", "mcq-96"),
    ),
    section(
        "review", "ورقة المراجعة: State", 6, ["conditions", "contract", "document", "player", "refusal"],
        "أن تراجع الجدولين والفخاخ قبل الامتحان.",
        table(["إذا رأيت", "تذكّر"],
              ["`publish(\"admin\")` من draft", "moderation فقط"],
              ["`edit` في moderation", "يطبع رسالة ويعود إلى draft"],
              ["`publish` في published", "رسالة دون استثناء"],
              ["زر أثناء القفل", "لا تغيير، ويعيد `None`"],
              ["`X(self)` داخل حالة", "خطأ: مرّر `self.document`"],
              ["`change_state(X)` بلا أقواس", "صنف لا كائن"],
              ["سطر بعد `change_state`", "يُنفَّذ بـ `self` القديمة"],
              ["`if` ثم `if` على الحالة", "قد تمر بمرحلتين"]),
        h("State مقابل if/else"),
        p("هذه إجابة مقترحة منا لـ «مهمة 5»، وليست من نص المحاضرة. نظام طلبات فيه خمس حالات أو أكثر، وقواعده تتغير كثيراً، يناسبه State. كل قاعدة تصبح في صنف واحد، وتُختبر وحدها. إذا كانت الحالات اثنتين ثابتتين فـ `if` أوضح وأقصر. وإذا كان الفرق هو الوجهة فقط فجدول الانتقالات يكفي. القرار يتبع عدد الحالات، وتكرار التغيير، وحاجتنا إلى الاختبار."),
        h("تعريفات بجملة واحدة"),
        table(["المصطلح", "الجملة"],
              ["Context", "الكائن الذي يحمل البيانات والحالة الحالية ويفوّض إليها"],
              ["State", "صنف يحدد السلوك في حالة واحدة والانتقال منها"],
              ["Transition", "استبدال كائن الحالة في السياق"],
              ["idempotent", "تكرار العملية لا يغيّر النتيجة بعد المرة الأولى"]),
        h("قبل أن تسلّم الورقة"),
        bullets("في أسئلة الخرج: ارسم جدولاً من ثلاثة أعمدة: النداء، والحالة، وبيانات السياق.", "في أسئلة الكتابة: عقد، ثم حالات تحفظ السياق، ثم سياق يفوّض.", "افحص الشروط قبل أول تغيير، ثم انتقل في آخر سطر."),
        check("ما الجملة الصحيحة؟", ["السياق يفحص نوع الحالة", "الحالة تعرف الحالة التالية", "كل رفض يجب أن يكون استثناءً"], 1,
              ["يفوّض ولا يفحص.", "صحيح.", "التجاهل قرار صحيح في الواجهات."]),
    ),
]
