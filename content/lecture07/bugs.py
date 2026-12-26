"""تصحيح الأخطاء — المحاضرة 7."""

from ..helpers import t

BUGS = [
    dict(
        id="l7-bug-01", title="مساواة أم إسناد؟", category="أخطاء الصياغة", level=1, topics=["document"], prelude="document",
        goal="يُحمَّل الملف، ولا ينشر إلا المدير أو المحرر الرئيسي.",
        code='''\
class SeniorModeration(Moderation):
    def publish(self, role: str) -> None:
        if role = "senior":  #!
            role = "admin"
        super().publish(role)
''',
        fix=[('if role = "senior":', 'if role == "senior":')],
        demo='doc = Document("x")\ndoc.change_state(SeniorModeration(doc))\ndoc.publish("senior")\nprint(doc.state)', shows="SyntaxError",
        explain=["`=` إسناد، وهو جملة لا تعطي قيمة، فلا يصلح داخل `if`. المقارنة بـ `==`.", "الرسالة تقترح الحل: `Maybe you meant '=='`. ولأنه خطأ صياغة، فلا يعمل أي سطر من الملف."],
        rubric=["التمييز بين `=` و `==`", "تحديد أن الملف كله لا يعمل"],
        tests=[t("المحرر الرئيسي ينشر", 'd = Document("x"); d.change_state(SeniorModeration(d)); d.publish("senior")\nequal(d.state, "published", "state")'), t("الكاتب مرفوض", 'd = Document("x"); d.change_state(SeniorModeration(d)); raises(PermissionError, d.publish, "author")\nequal(d.state, "moderation", "state")')],
    ),
    dict(
        id="l7-bug-02", title="صنف بدل كائن", category="أخطاء وقت التنفيذ", level=1, topics=["contract"], prelude="document",
        goal="النشر من المسودة ينقل إلى المراجعة، ثم ينشر المدير.",
        code='''\
class FastDraft(Draft):
    def publish(self, role: str) -> None:
        self.document.change_state(Moderation)  #!
''',
        fix=[("change_state(Moderation)", "change_state(Moderation(self.document))")],
        demo='doc = Document("x")\ndoc.change_state(FastDraft(doc))\ndoc.publish()\nprint(doc.state)\ndoc.publish("admin")\nprint(doc.state)', shows="moderation\nTypeError: Moderation.publish() missing 1 required positional argument: 'role'",
        explain=["مررنا **الصنف** لا كائناً منه. `doc.state` تعمل لأن `name` خاصية صنف، فيبدو الانتقال ناجحاً.", "عند النداء التالي لا يوجد `self`، فيُحسب `\"admin\"` مكانه وينقص المعامل `role`. الخطأ يظهر بعيداً عن سببه."],
        rubric=["التمييز بين الصنف والكائن", "تمرير السياق إلى المُنشئ", "تفسير الرسالة"],
        tests=[t("المسار كاملاً", 'd = Document("x"); d.change_state(FastDraft(d)); d.publish(); equal(d.state, "moderation", "أولاً"); d.publish("admin"); equal(d.state, "published", "ثانياً")')],
    ),
    dict(
        id="l7-bug-03", title="سياق خاطئ للحالة الجديدة", category="المراجع والنسخ", level=2, topics=["contract"], prelude="document",
        goal="كل حالة جديدة تعرف المستند الذي تخدمه.",
        code='''\
class QuietDraft(Draft):
    def publish(self, role: str) -> None:
        self.document.change_state(Moderation(self))  #!
''',
        fix=[("Moderation(self))", "Moderation(self.document))")],
        demo='doc = Document("v1")\ndoc.change_state(QuietDraft(doc))\ndoc.publish()\nprint(doc.state)\ndoc.publish("admin")', shows="moderation\nmoderation -> published\nAttributeError: 'QuietDraft' object has no attribute 'change_state'",
        explain=["`self` داخل الحالة هو كائن الحالة، والمستند هو `self.document`. المراجعة حفظت المسودة القديمة على أنها «المستند».", "الأخطر أن `edit` ستكتب المحتوى في كائن الحالة القديم بلا أي خطأ. هذا سياق سؤال الأتمتة 91."],
        rubric=["معنى `self` داخل الحالة", "تمرير `self.document`", "ملاحظة تأخر ظهور الخطأ"],
        tests=[t("النشر", 'd = Document("v1"); d.change_state(QuietDraft(d)); d.publish(); d.publish("admin"); equal(d.state, "published", "state")'), t("التعديل يصل إلى المستند", 'd = Document("v1"); d.change_state(QuietDraft(d)); d.publish(); d.edit("v2"); equal((d.state, d.content), ("draft", "v2"), "المستند")')],
    ),
    dict(
        id="l7-bug-04", title="انتقال لا يحدث", category="أخطاء منطقية", level=2, topics=["contract"], prelude="",
        goal="الضغط على الباب يبدّل بين مغلق ومفتوح.",
        code='''\
class Closed:
    name = "closed"

    def push(self, door) -> None:
        self = Opened()  #!


class Opened:
    name = "opened"

    def push(self, door) -> None:
        door.state = Closed()


class Door:
    def __init__(self) -> None:
        self.state = Closed()

    def push(self) -> None:
        self.state.push(self)
''',
        fix=[("        self = Opened()\n", "        door.state = Opened()\n")],
        demo='door = Door()\ndoor.push()\nprint(door.state.name)', shows="closed",
        explain=["`self` متغير محلي مثل أي معامل. إسناده يغيّر الاسم داخل الدالة فقط، ولا يستبدل الكائن المحفوظ في الباب.", "الانتقال هو تغيير **خاصية في السياق**: `door.state = ...` أو `change_state(...)`."],
        rubric=["فهم أن `self` اسم محلي", "تغيير خاصية السياق"],
        tests=[t("دورتان", 'd = Door(); seen = []\nfor _ in range(4): d.push(); seen.append(d.state.name)\nequal(seen, ["opened", "closed", "opened", "closed"], "المسار")')],
    ),
    dict(
        id="l7-bug-05", title="نُشر ثم رُفض", category="ترتيب التعليمات", level=2, topics=["refusal", "document"], prelude="document",
        goal="المحاولة المرفوضة لا تغيّر حالة المستند.",
        code='''\
class HastyModeration(Moderation):
    def publish(self, role: str) -> None:
        self.document.change_state(Published(self.document))  #!
        if role != "admin":  #~
            raise PermissionError("only an admin can publish")  #~
''',
        fix=[('''\
        self.document.change_state(Published(self.document))
        if role != "admin":
            raise PermissionError("only an admin can publish")
''', '''\
        if role != "admin":
            raise PermissionError("only an admin can publish")
        self.document.change_state(Published(self.document))
''')],
        demo='''\
doc = Document("x")
doc.change_state(HastyModeration(doc))
try:
    doc.publish("author")
except PermissionError as error:
    print("blocked:", error)
print(doc.state)''', shows="blocked: only an admin can publish\npublished",
        explain=["الاستثناء ظهر، والمستند نُشر رغم ذلك! رفع الاستثناء لا يتراجع عن الأسطر السابقة.", "اختبار يفحص الاستثناء وحده سينجح مع هذا الخطأ. افحص الحالة بعد الرفض أيضاً."],
        rubric=["نقل الفحص إلى البداية", "تفسير بقاء التغيير", "اختبار الحالة بعد الاستثناء"],
        tests=[t("الرفض لا يغيّر", 'd = Document("x"); d.change_state(HastyModeration(d)); raises(PermissionError, d.publish, "author"); equal(d.state, "moderation", "بعد الرفض")'), t("المدير ينشر", 'd = Document("x"); d.change_state(HastyModeration(d)); d.publish("admin"); equal(d.state, "published", "state")')],
    ),
    dict(
        id="l7-bug-06", title="رفض يبتلعه السياق", category="الاستثناءات", level=2, topics=["refusal"], prelude="document",
        goal="العميل يعرف أن النشر رُفض.",
        code='''\
class PoliteDocument(Document):
    def publish(self, role: str = "author") -> None:
        try:
            self._state.publish(role)
        except PermissionError:  #~
            pass  #!
''',
        fix=[('''\
        try:
            self._state.publish(role)
        except PermissionError:
            pass
''', '''\
        self._state.publish(role)
''')],
        demo='''\
doc = PoliteDocument("x")
doc.publish()
try:
    doc.publish("author")
    print("client thinks it worked")
except PermissionError:
    print("client knows")
print(doc.state)''', shows="client thinks it worked\nmoderation",
        explain=["الحالة رفضت، والسياق أخفى الرفض. صار الرفض «تجاهلاً» دون قرار من أحد.", "`except ...: pass` مقبولة فقط إذا كان التجاهل هو المعنى المقصود، مثل زر واجهة. النشر عملية لها عواقب."],
        rubric=["التمييز بين التجاهل والرفض", "ترك الاستثناء يصل", "عدم اللجوء إلى الطباعة بدلاً منه"],
        tests=[t("الرفض يصل", 'd = PoliteDocument("x"); d.publish(); raises(PermissionError, d.publish, "author"); equal(d.state, "moderation", "state")'), t("المسار الناجح", 'd = PoliteDocument("x"); d.publish(); d.publish("admin"); equal(d.state, "published", "state")')],
    ),
    dict(
        id="l7-bug-07", title="قفل ينسى الموسيقى", category="أخطاء منطقية", level=1, topics=["player"], prelude="player",
        goal="فك القفل يعيد المشغل إلى ما كان عليه.",
        code='''\
class SimpleLocked(LockedState):
    def click_lock(self) -> None:
        self.player.change_state(ReadyState(self.player))  #!
''',
        fix=[('''\
        self.player.change_state(ReadyState(self.player))
''', '''\
        if self.player.playing:
            self.player.change_state(PlayingState(self.player))
        else:
            self.player.change_state(ReadyState(self.player))
''')],
        alternatives=['''\
class SimpleLocked(LockedState):
    pass
'''],
        demo='p = AudioPlayer(["A"])\np.click_play()\np.change_state(SimpleLocked(p))\np.click_lock()\nprint(p.state, p.playing)', shows="ready True",
        explain=["الموسيقى تعمل والحالة `ready`: وضع متناقض. أول ضغطة تشغيل ستستدعي `start_playback` بدل الإيقاف.", "معلومة التشغيل محفوظة في السياق لهذا السبب. الحالة المقفلة تسأله قبل أن تقرر."],
        rubric=["كشف التناقض بين الحالة والسياق", "القرار من `player.playing`", "فحص المسارين"],
        tests=[
            t("كان يعمل", 'p = AudioPlayer(["A"]); p.click_play(); p.change_state(SimpleLocked(p)); p.click_lock(); equal((p.state, p.playing), ("playing", True), "بعد فك القفل")'),
            t("كان متوقفاً", 'p = AudioPlayer(["A"]); p.change_state(SimpleLocked(p)); p.click_lock(); equal((p.state, p.playing), ("ready", False), "بعد فك القفل")'),
        ],
    ),
    dict(
        id="l7-bug-08", title="حالة ناقصة العقد", category="الوراثة والتجريد", level=2, topics=["contract"], prelude="document",
        goal="يمكن نقل المستند إلى الحالة `frozen`، وفيها يُرفض كل شيء.",
        code='''\
class Frozen(DocumentState):
    name = "frozen"

    def publish(self, role: str) -> None:
        raise PermissionError("frozen")

    def update(self, content: str) -> None:  #!
        raise PermissionError("frozen")
''',
        fix=[("def update(self", "def edit(self")],
        demo='doc = Document("x")\ndoc.change_state(Frozen(doc))\nprint(doc.state)', shows="TypeError: Can't instantiate abstract class Frozen",
        explain=["العقد يطلب `edit`، والصنف كتب `update`. بقيت `edit` مجردة فمُنع إنشاء الكائن.", "قارن مع `PlayerState` في الملف نفسه: دوالها ليست مجردة، فخطأ الاسم هناك يمر بصمت ويصبح «تجاهلاً». `@abstractmethod` هي التي كشفت الخطأ هنا."],
        rubric=["قراءة اسم الدالة الناقصة من الرسالة", "مطابقة اسم العقد", "ذكر فائدة التجريد"],
        tests=[t("الإنشاء والرفض", 'd = Document("x"); d.change_state(Frozen(d)); equal(d.state, "frozen", "state")\nraises(PermissionError, d.edit, "y"); raises(PermissionError, d.publish, "admin"); equal(d.content, "x", "content")')],
    ),
    dict(
        id="l7-bug-09", title="التفاف لا يلتف", category="أخطاء وقت التنفيذ", level=2, topics=["player"], prelude="player",
        goal="التالي بعد آخر أغنية يعيد إلى الأولى.",
        code='''\
class RadioPlayer(AudioPlayer):
    def next_song(self) -> None:
        self.index = self.index + 1 % len(self.playlist)  #!
''',
        fix=[("self.index + 1 % len(self.playlist)", "(self.index + 1) % len(self.playlist)")],
        demo='p = RadioPlayer(["A", "B"])\np.click_next()\nprint(p.playlist[p.index])\np.click_next()\nprint(p.index)\nprint(p.playlist[p.index])', shows="B\n2\nIndexError: list index out of range",
        explain=["`%` أسبق من `+`، فالتعبير هو `index + (1 % 2)` أي زيادة عادية بلا التفاف.", "الخطأ يظهر عند آخر أغنية فقط. اختبر الحدود دائماً: الأول، والأخير، وقائمة بعنصر واحد."],
        rubric=["أولوية `%` على `+`", "الأقواس", "اختبار الحدود"],
        tests=[t("دورة كاملة", 'p = RadioPlayer(["A", "B", "C"]); seen = []\nfor _ in range(4): p.click_next(); seen.append(p.index)\nequal(seen, [1, 2, 0, 1], "index")'), t("أغنية واحدة", 'p = RadioPlayer(["A"]); p.click_next(); equal(p.index, 0, "index")')],
    ),
    dict(
        id="l7-bug-10", title="المستندات تتشارك السجل", category="المراجع والنسخ", level=2, topics=["document"], prelude="document",
        goal="لكل مستند سجل حالات خاص به.",
        code='''\
class LoggedDocument(Document):
    history: list[str] = []  #!

    def change_state(self, state: DocumentState) -> None:
        super().change_state(state)
        self.history.append(state.name)  #~
''',
        fix=[('''\
    history: list[str] = []

''', '''\
    def __init__(self, content: str) -> None:
        super().__init__(content)
        self.history: list[str] = []

''')],
        demo='a, b = LoggedDocument("a"), LoggedDocument("b")\na.publish()\nprint(b.history)', shows="['moderation']",
        explain=["`history` خاصية صنف: قائمة واحدة لكل الكائنات. `append` تعدّلها ولا تنشئ نسخة للكائن.", "`name = \"draft\"` خاصية صنف أيضاً ولا مشكلة فيها، لأنها نص ثابت لا يُعدَّل. الخطر في القيم القابلة للتعديل."],
        rubric=["التمييز بين خاصية الصنف والكائن", "الإنشاء داخل `__init__`", "استدعاء `super().__init__`"],
        tests=[t("الاستقلال", 'a, b = LoggedDocument("a"), LoggedDocument("b"); a.publish(); a.publish("admin")\nequal((a.history, b.history), (["moderation", "published"], []), "history")')],
    ),
    dict(
        id="l7-bug-11", title="السياق يعود إلى الشروط", category="تطبيق نمط", level=3, topics=["conditions", "contract"], prelude="document",
        goal="السياق يعمل مع أي حالة تطبق العقد، ولو أضيفت لاحقاً.",
        code='''\
class CheckingDocument(Document):
    def edit(self, content: str) -> None:
        if self.state == "draft":  #!
            self.content = content
        elif self.state == "moderation":  #~
            self.content = content
            self.change_state(Draft(self))
''',
        fix=[('''\
        if self.state == "draft":
            self.content = content
        elif self.state == "moderation":
            self.content = content
            self.change_state(Draft(self))
''', '''\
        self._state.edit(content)
''')],
        demo='''\
doc = CheckingDocument("v1")
doc.publish()
doc.publish("admin")
try:
    doc.edit("v2")
    print("no error,", doc.content)
except PermissionError as error:
    print("refused:", error)''', shows="no error, v1",
        explain=["أعاد السياق كتابة قواعد الحالات ونسي `published`، فضاع الرفض. القاعدة الآن في مكانين، وستختلفان مع الوقت.", "وأي حالة جديدة لن يعرفها هذا السياق. التفويض سطر واحد يعمل معها كلها."],
        rubric=["كشف القاعدة المكررة", "التفويض إلى `_state`", "اختبار حالة لم تُذكر"],
        tests=[
            t("الرفض يعود", 'd = CheckingDocument("v1"); d.publish(); d.publish("admin"); raises(PermissionError, d.edit, "v2"); equal(d.content, "v1", "content")'),
            t("المسودة والمراجعة", 'd = CheckingDocument("v1"); d.edit("v2"); d.publish(); d.edit("v3"); equal((d.state, d.content), ("draft", "v3"), "المستند")'),
            t("حالة جديدة", 'class Upper(Draft):\n    name = "upper"\n    def edit(self, content): self.document.content = content.upper()\nd = CheckingDocument("a"); d.change_state(Upper(d)); d.edit("b"); equal(d.content, "B", "content")'),
        ],
    ),
]
