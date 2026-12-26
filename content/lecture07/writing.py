"""كتابة وتعديل الأكواد — المحاضرة 7."""

from ..helpers import t

WRITING = [
    dict(
        id="l7-wr-01", title="حالة الأرشيف", kind="تطبيق نمط", level=1, topics=["contract", "refusal"], prelude="document",
        prompt=["من «نقطة تحقق 1»: اكتب صنف حالة `Archived` يطبق العقد `DocumentState`."],
        requirements=["الاسم الظاهر في `doc.state` هو `archived`.", "النشر والتعديل مرفوضان بـ `PermissionError`.", "المحتوى والحالة لا يتغيران بعد الرفض."],
        hints=["العقد فيه دالتان مجردتان، ويجب تعريفهما معاً وإلا لن يُنشأ الكائن.", "انظر إلى `Published.edit` كيف ترفض."],
        starter='''\
class Archived(DocumentState):
    # أكمل الصنف
    pass
''',
        solution='''\
class Archived(DocumentState):
    name = "archived"

    def publish(self, role: str) -> None:
        raise PermissionError("archived documents cannot be published")

    def edit(self, content: str) -> None:
        raise PermissionError("archived documents cannot be edited")
''',
        explain=["جواب نقطة التحقق: المسموح في الأرشيف هو القراءة فقط.", "هل نعدّل السياق؟ الصنف وحده لا يكفي. نحتاج حدثاً جديداً مثل `archive()`، فتُضاف دالة تفويض إلى `Document` ودالة إلى العقد. تجد ذلك في التمرين التالي."],
        rubric=["وراثة العقد", "تعريف الدالتين", "`name` خاصية صنف", "استثناء مناسب"],
        tests=[
            t("الاسم والعقد", 'doc = Document("x"); doc.change_state(Archived(doc))\nequal(doc.state, "archived", "state")\nassert isinstance(doc._state, DocumentState)'),
            t("الرفض", 'doc = Document("x"); doc.change_state(Archived(doc))\nraises(PermissionError, doc.publish, "admin"); raises(PermissionError, doc.edit, "y")\nequal((doc.state, doc.content), ("archived", "x"), "بعد الرفض")'),
        ],
    ),
    dict(
        id="l7-wr-02", title="حدث جديد في العقد", kind="إضافة دالة", level=2, topics=["contract", "refusal"], prelude="",
        prompt=["أضف الحدث `archive()` إلى آلة صغيرة. يُسمح به من `published` فقط، وفي غيرها يُرفض باستثناء واحد موحد كما تقترح «مهمة 2»."],
        requirements=["`archive()` من `published` تنتقل إلى `archived`، ومن أي حالة أخرى ترفع `InvalidTransition`.", "رسالة الاستثناء تحوي اسم الحالة الحالية.", "`publish()` من `archived` ترفع `InvalidTransition` أيضاً.", "لا شروط على الحالة داخل `Page`."],
        hints=["ضع `archive` في الصنف الأساس بحيث **ترفض** افتراضياً، وعرّفها في `Published` وحده.", "الأساس يعرف الاسم من `self.name`.", "لا تنسَ دالة التفويض في السياق."],
        starter='''\
class InvalidTransition(Exception):
    pass


class PageState:
    name = "?"

    def __init__(self, page: "Page") -> None:
        self.page = page

    def publish(self) -> None:
        raise InvalidTransition(f"cannot publish from {self.name}")


class Draft(PageState):
    name = "draft"

    def publish(self) -> None:
        self.page.change_state(Published(self.page))


class Published(PageState):
    name = "published"


class Page:
    def __init__(self) -> None:
        self._state: PageState = Draft(self)

    @property
    def state(self) -> str:
        return self._state.name

    def change_state(self, state: PageState) -> None:
        self._state = state

    def publish(self) -> None:
        self._state.publish()
''',
        solution='''\
class InvalidTransition(Exception):
    pass


class PageState:
    name = "?"

    def __init__(self, page: "Page") -> None:
        self.page = page

    def publish(self) -> None:
        raise InvalidTransition(f"cannot publish from {self.name}")

    def archive(self) -> None:
        raise InvalidTransition(f"cannot archive from {self.name}")


class Draft(PageState):
    name = "draft"

    def publish(self) -> None:
        self.page.change_state(Published(self.page))


class Published(PageState):
    name = "published"

    def archive(self) -> None:
        self.page.change_state(Archived(self.page))


class Archived(PageState):
    name = "archived"


class Page:
    def __init__(self) -> None:
        self._state: PageState = Draft(self)

    @property
    def state(self) -> str:
        return self._state.name

    def change_state(self, state: PageState) -> None:
        self._state = state

    def publish(self) -> None:
        self._state.publish()

    def archive(self) -> None:
        self._state.archive()
''',
        explain=["الأساس يرفض افتراضياً، فكل حالة تعرّف المسموح فقط. `Archived` صنف من سطرين.", "جواب مهمة 2: العميل يلتقط نوعاً واحداً لكل الانتقالات المرفوضة، ويميزها عن خطأ صلاحيات حقيقي.", "لاحظ عدد المواضع: العقد، والسياق، والحالة المصدر، والصنف الجديد. «صنف واحد» تصح عندما لا يوجد حدث جديد."],
        rubric=["الرفض في الأساس", "الانتقال في الحالة المصدر", "التفويض في السياق", "رسالة تذكر الحالة"],
        tests=[
            t("المسار الصحيح", 'p = Page(); p.publish(); p.archive()\nequal(p.state, "archived", "state")'),
            t("الرفض من المسودة ومن الأرشيف", 'p = Page()\ntry:\n    p.archive(); raise AssertionError("كان يجب رفض الأرشفة من المسودة")\nexcept InvalidTransition as error:\n    assert "draft" in str(error), "الرسالة يجب أن تذكر الحالة"\nequal(p.state, "draft", "بعد الرفض")\np.publish(); raises(InvalidTransition, p.publish); p.archive()\nraises(InvalidTransition, p.archive); raises(InvalidTransition, p.publish)\nequal(p.state, "archived", "النهاية")'),
            t("بلا شروط في السياق", 'code = Page.archive.__code__\nassert "name" not in code.co_names and "state" not in code.co_names, "السياق يفوض ولا يفحص الحالة"', gate=True),
        ],
    ),
    dict(
        id="l7-wr-03", title="من شروط إلى حالات", kind="تحسين تصميم", level=2, topics=["conditions", "contract"], prelude="",
        prompt=["حوّل صنف التذكرة من شروط متكررة إلى نمط State مع الحفاظ على السلوك نفسه."],
        requirements=["`Ticket()` تبدأ `open`، و `ticket.state` تعيد الاسم نصاً.", "`start()`: من open إلى active. `close()`: من active إلى closed. `reopen()`: من closed إلى open وتزيد `reopened` بواحد.", "كل نداء في غير موضعه يُتجاهل دون استثناء.", "كائن الحالة محفوظ في `ticket._state`، ولا يوجد `if` على الحالة داخل `Ticket`."],
        hints=["أساس فيه ثلاث دوال لا تفعل شيئاً يغنيك عن كل فروع التجاهل.", "`reopened` يبقى بعد الانتقال، فمكانه السياق.", "كل حالة تعرّف دالة واحدة فقط."],
        starter='''\
class Ticket:
    def __init__(self) -> None:
        self.state = "open"
        self.reopened = 0

    def start(self) -> None:
        if self.state == "open":
            self.state = "active"

    def close(self) -> None:
        if self.state == "active":
            self.state = "closed"

    def reopen(self) -> None:
        if self.state == "closed":
            self.state = "open"
            self.reopened += 1
''',
        solution='''\
class TicketState:
    name = "?"

    def __init__(self, ticket: "Ticket") -> None:
        self.ticket = ticket

    def start(self) -> None: ...
    def close(self) -> None: ...
    def reopen(self) -> None: ...


class Open(TicketState):
    name = "open"

    def start(self) -> None:
        self.ticket.change_state(Active(self.ticket))


class Active(TicketState):
    name = "active"

    def close(self) -> None:
        self.ticket.change_state(Closed(self.ticket))


class Closed(TicketState):
    name = "closed"

    def reopen(self) -> None:
        self.ticket.reopened += 1
        self.ticket.change_state(Open(self.ticket))


class Ticket:
    def __init__(self) -> None:
        self.reopened = 0
        self._state: TicketState = Open(self)

    @property
    def state(self) -> str:
        return self._state.name

    def change_state(self, state: TicketState) -> None:
        self._state = state

    def start(self) -> None:
        self._state.start()

    def close(self) -> None:
        self._state.close()

    def reopen(self) -> None:
        self._state.reopen()
''',
        explain=["لثلاث حالات بسيطة كهذه، الكود الأصلي أقصر وقد يكون كافياً. الفائدة تظهر عندما تكثر الحالات أو تتعقد قواعدها، وهذا صلب «مهمة 5».", "الدوال الفارغة في الأساس تحقق «التجاهل» مرة واحدة."],
        rubric=["صنف لكل حالة", "السياق يفوض فقط", "العدّاد في السياق", "الحفاظ على التجاهل"],
        tests=[
            t("المسار والتجاهل", 'k = Ticket(); equal(k.state, "open", "البداية")\nk.close(); k.reopen(); equal((k.state, k.reopened), ("open", 0), "تجاهل")\nk.start(); k.start(); equal(k.state, "active", "start")\nk.close(); equal(k.state, "closed", "close"); k.start(); equal(k.state, "closed", "تجاهل بعد الإغلاق")'),
            t("إعادة الفتح تُعد", 'k = Ticket()\nfor _ in range(3): k.start(); k.close(); k.reopen()\nequal((k.state, k.reopened), ("open", 3), "ثلاث دورات")\nequal(Ticket().reopened, 0, "تذكرة أخرى")'),
            t("الحالة كائن", 'k = Ticket(); first = type(k._state); k.start()\nassert not isinstance(k._state, str) and type(k._state) is not first, "كل حالة يجب أن تكون صنفاً مستقلاً"', gate=True),
        ],
    ),
    dict(
        id="l7-wr-04", title="إشارة مرور", kind="إكمال دوال", level=1, topics=["contract"], prelude="",
        prompt=["أكمل آلة إشارة المرور. كل حالة تعرف التي بعدها، وتعرف مدتها."],
        requirements=["الترتيب: red ثم green ثم yellow ثم red.", "`seconds`: ثلاثون للأحمر، وخمس وعشرون للأخضر، وخمس للأصفر.", "`light.next()` تنتقل خطوة، و `light.color` و `light.seconds` تقرآن من الحالة الحالية."],
        hints=["خصائص الصنف `color` و `seconds` تكفي، دون `__init__` في كل حالة.", "في السياق: `self._state = self._state.next()`، والحالة تعيد الحالة التالية."],
        starter='''\
class Red:
    color, seconds = "red", 30

    def next(self):
        return Green()


# أكمل الحالتين الباقيتين ثم السياق


class Light:
    def __init__(self) -> None:
        self._state = Red()
''',
        solution='''\
class Red:
    color, seconds = "red", 30

    def next(self):
        return Green()


class Green:
    color, seconds = "green", 25

    def next(self):
        return Yellow()


class Yellow:
    color, seconds = "yellow", 5

    def next(self):
        return Red()


class Light:
    def __init__(self) -> None:
        self._state = Red()

    @property
    def color(self) -> str:
        return self._state.color

    @property
    def seconds(self) -> int:
        return self._state.seconds

    def next(self) -> None:
        self._state = self._state.next()
''',
        explain=["هنا **تعيد** الحالة الحالة التالية، والسياق يسندها. في كود المحاضرة تنادي الحالة `change_state` بنفسها. الشكلان صحيحان.", "بهذا الشكل لا تحتاج الحالة إلى مرجع السياق، فيمكن مشاركتها بين كائنات كثيرة بأمان."],
        rubric=["كل حالة تعرف التالية", "السياق لا يفحص اللون", "القراءة من الحالة"],
        tests=[
            t("دورة كاملة", 'l = Light(); seen = []\nfor _ in range(4): seen.append((l.color, l.seconds)); l.next()\nequal(seen, [("red", 30), ("green", 25), ("yellow", 5), ("red", 30)], "الدورة")'),
            t("إشارتان مستقلتان", 'a, b = Light(), Light(); a.next()\nequal((a.color, b.color), ("green", "red"), "الاستقلال")'),
        ],
    ),
    dict(
        id="l7-wr-05", title="سجل الحالات", kind="إضافة دالة", level=1, topics=["document"], prelude="document",
        prompt=["نريد معرفة كل الحالات التي مر بها المستند، دون تعديل أصناف الحالات."],
        requirements=["`TrackedDocument(Document)` فيها `history` قائمة بأسماء الحالات، تبدأ بـ `draft`.", "كل انتقال يضيف اسماً. النداء المرفوض والنداء الذي لا ينقل لا يضيفان شيئاً.", "تعديل القائمة المعادة من الخارج لا يغيّر السجل."],
        hints=["كل الانتقالات تمر بدالة واحدة في السياق. ما هي؟", "`super().__init__` تضع الحالة الأولى مباشرة دون المرور بها، فأضف الاسم الأول بنفسك.", "أعد نسخة من خاصية `history`."],
        starter='''\
class TrackedDocument(Document):
    # أكمل الصنف
    pass
''',
        solution='''\
class TrackedDocument(Document):
    def __init__(self, content: str) -> None:
        super().__init__(content)
        self._history = [self.state]

    @property
    def history(self) -> list[str]:
        return list(self._history)

    def change_state(self, state: DocumentState) -> None:
        super().change_state(state)
        self._history.append(state.name)
''',
        explain=["وجود `change_state` كنقطة وحيدة للانتقال جعل التسجيل سطراً واحداً. لو كتبت كل حالة `document._state = ...` مباشرة لما أمكن ذلك."],
        rubric=["اختيار نقطة الاعتراض الصحيحة", "`super()` في الدالتين", "نسخة للخارج"],
        tests=[
            t("المسار الكامل", 'd = TrackedDocument("x"); d.publish(); d.edit("y"); d.publish(); d.publish("admin"); d.publish()\nequal(d.history, ["draft", "moderation", "draft", "moderation", "published"], "history")\nequal((d.state, d.content), ("published", "y"), "المستند")'),
            t("الرفض لا يُسجَّل", 'd = TrackedDocument("x"); d.publish(); raises(PermissionError, d.publish, "author")\nequal(d.history, ["draft", "moderation"], "history")'),
            t("نسخة واستقلال", 'a, b = TrackedDocument("x"), TrackedDocument("y"); a.publish(); a.history.append("hack")\nequal((a.history, b.history), (["draft", "moderation"], ["draft"]), "history")'),
        ],
    ),
    dict(
        id="l7-wr-06", title="اختبار يحمي القفل", kind="كتابة اختبار", level=2, topics=["player", "refusal"], prelude="player",
        prompt=["من «نقطة تحقق 2»: قررنا أن المشغل المقفل **يتجاهل** أزرار التشغيل والتخطي. اكتب دالة تفحص أي صنف مشغّل وتوثق هذا القرار."],
        requirements=["`check_locked(player_class)` ترفع `AssertionError` إذا خالف المشغل القرار، ولا ترفع شيئاً إذا التزم.", "تفحص الأزرار الثلاثة: التشغيل، والتالي، والسابق.", "تفحص الحالة و `playing` والأغنية الحالية معاً.", "إذا رفع المشغل استثناءً آخر عند الضغط فهذا مخالف أيضاً."],
        hints=["أنشئ مشغّلاً بثلاث أغنيات واقفله، ثم اضغط كل زر وقارن قبل وبعد.", "قارن `(p.state, p.playing, p.index)` دفعة واحدة.", "حوّل أي استثناء إلى `AssertionError` داخل `try`."],
        starter='''\
def check_locked(player_class) -> None:
    player = player_class(["A", "B", "C"])
    player.click_lock()
    player.click_play()
    assert player.state == "locked"
''',
        solution='''\
def check_locked(player_class) -> None:
    for button in ("click_play", "click_next", "click_previous"):
        player = player_class(["A", "B", "C"])
        player.click_lock()
        before = (player.state, player.playing, player.index)
        assert before == ("locked", False, 0), f"unexpected start: {before}"
        try:
            getattr(player, button)()
        except Exception as error:
            raise AssertionError(f"{button} must be ignored, got {error!r}") from error
        after = (player.state, player.playing, player.index)
        assert after == before, f"{button} changed {before} to {after}"
''',
        explain=["فحص الحالة وحدها لا يكفي: مشغّل يبدأ التشغيل ويبقى `locked` سينجح في الاختبار الأولي. هذا معنى «درس التصميم» في المحاضرة.", "نقطة التحقق تطلب «إضافة» `click_next` إلى الحالة المقفلة. في الكود المرافق هي موجودة بالفعل، موروثة وفارغة، والاختبار يثبت ذلك."],
        rubric=["فحص الأزرار الثلاثة", "مقارنة السياق كاملاً", "كشف الاستثناءات", "بداية نظيفة لكل زر"],
        tests=[
            t("مشغّل المحاضرة ملتزم", 'check_locked(AudioPlayer)'),
            t("كشف التشغيل السري", 'class Sneaky(AudioPlayer):\n    def click_play(self):\n        self.start_playback(); super().click_play()\nraises(AssertionError, check_locked, Sneaky)'),
            t("كشف التخطي", 'class Skips(AudioPlayer):\n    def click_next(self): self.next_song()\nclass Back(AudioPlayer):\n    def click_previous(self): self.previous_song()\nraises(AssertionError, check_locked, Skips); raises(AssertionError, check_locked, Back)'),
            t("الرفض باستثناء مخالف", 'class Angry(AudioPlayer):\n    def click_next(self):\n        if self.state == "locked": raise RuntimeError("locked")\n        super().click_next()\nraises(AssertionError, check_locked, Angry)'),
        ],
    ),
    dict(
        id="l7-wr-07", title="محرك من جدول", kind="إكمال دوال", level=2, topics=["conditions", "refusal"], prelude="",
        prompt=["عندما تكون الحالات بلا سلوك خاص، يكفي جدول انتقالات. اكتب محركاً صغيراً له."],
        requirements=["`step(table, state, event)` تعيد الحالة التالية، أو ترفع `InvalidTransition` برسالة تحوي الحالة والحدث.", "`run(table, start, events)` تعيد قائمة المسار، وأول عنصر فيها `start`.", "عند الرفض في `run` يصل الاستثناء إلى المستدعي.", "الجدول لا يتغير."],
        hints=["المفتاح `tuple`: `(state, event)`.", "حوّل `KeyError` إلى `InvalidTransition` بـ `raise ... from None`.", "`run` تستخدم `step` في حلقة."],
        starter='''\
class InvalidTransition(Exception):
    pass


def step(table: dict, state: str, event: str) -> str:
    return table[state, event]


def run(table: dict, start: str, events: list[str]) -> list[str]:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
class InvalidTransition(Exception):
    pass


def step(table: dict, state: str, event: str) -> str:
    if (state, event) not in table:
        raise InvalidTransition(f"{event!r} is not allowed in {state!r}")
    return table[state, event]


def run(table: dict, start: str, events: list[str]) -> list[str]:
    path = [start]
    for event in events:
        path.append(step(table, path[-1], event))
    return path
''',
        explain=["جدول أم أصناف؟ إذا كان الفرق بين الحالات هو «إلى أين ننتقل» فقط، فالجدول أوضح. وإذا كان لكل حالة عمل وصلاحيات، فأصناف State أنسب.", "`KeyError: ('live', 'edit')` رسالة لا تفيد العميل. الاستثناء المسمى جزء من الواجهة."],
        rubric=["استثناء بمعنى", "رسالة مفيدة", "إعادة استخدام `step`", "البداية ضمن المسار"],
        tests=[
            t("المسار", 'T = {("draft", "publish"): "review", ("review", "publish"): "live", ("review", "edit"): "draft"}\nequal(run(T, "draft", ["publish", "edit", "publish", "publish"]), ["draft", "review", "draft", "review", "live"], "run")\nequal(run(T, "draft", []), ["draft"], "بلا أحداث")\nequal(len(T), 3, "الجدول")'),
            t("الرفض", 'T = {("a", "go"): "b"}\nfor call in (lambda: step(T, "b", "go"), lambda: run(T, "a", ["go", "go"])):\n    try:\n        call(); raise AssertionError("كان يجب رفض الانتقال")\n    except InvalidTransition as error:\n        assert "b" in str(error) and "go" in str(error), str(error)'),
        ],
    ),
    dict(
        id="l7-wr-08", title="مشغّل يقبل قائمة فارغة", kind="تغيير سلوك", level=3, topics=["player"], prelude="player",
        prompt=["من «مهمة 3»: اسمح بقائمة فارغة. أين توضع القاعدة: في السياق أم في حالة جديدة؟ نقترح حالة `EmptyState`."],
        requirements=["`FlexiblePlayer([])` تبدأ بالحالة `empty`، وكل الأزرار فيها تُتجاهل دون خطأ.", "`add(song)` تضيف أغنية. إذا كان المشغل فارغاً ينتقل إلى `ready`، وإلا تبقى الحالة كما هي.", "قائمة غير فارغة تعمل كالمشغل الأصلي.", "القائمة التي مررها المستدعي لا تتغير."],
        hints=["مُنشئ الأب يرفض القائمة الفارغة، فلا تستدعه بها.", "`EmptyState(PlayerState)` لا تحتاج أي دالة: الموروث يتجاهل كل شيء.", "اكتب المُنشئ كاملاً: القائمة، و `index`، و `playing`، والحالة."],
        starter='''\
class FlexiblePlayer(AudioPlayer):
    def __init__(self, playlist: list[str]) -> None:
        super().__init__(playlist)

    # أكمل
''',
        solution='''\
class EmptyState(PlayerState):
    name = "empty"


class FlexiblePlayer(AudioPlayer):
    def __init__(self, playlist: list[str]) -> None:
        self.playlist = list(playlist)
        self.index = 0
        self.playing = False
        self._state: PlayerState = ReadyState(self) if self.playlist else EmptyState(self)

    def add(self, song: str) -> None:
        was_empty = not self.playlist
        self.playlist.append(song)
        if was_empty:
            self.change_state(ReadyState(self))
''',
        alternatives=['''\
class EmptyState(PlayerState):
    name = "empty"
    def add(self, song):
        self.player.playlist.append(song)
        self.player.change_state(ReadyState(self.player))


class FlexiblePlayer(AudioPlayer):
    def __init__(self, playlist):
        super().__init__(list(playlist) or ["placeholder"])
        if not playlist:
            self.playlist = []
            self.change_state(EmptyState(self))

    def add(self, song):
        if isinstance(self._state, EmptyState):
            self._state.add(song)
        else:
            self.playlist.append(song)
'''],
        explain=["في السياق سنكتب `if self.playlist` داخل `next_song` و `previous_song` وعند بدء التشغيل. ثلاثة شروط متشابهة تعني أن «فارغ» حالة لم نسمّها.", "دون هذه الحالة تعطي `index + 1) % len` خطأ `ZeroDivisionError` عند القائمة الفارغة."],
        rubric=["حالة مستقلة بلا شروط مكررة", "انتقال واحد عند أول إضافة", "نسخ القائمة", "عدم كسر السلوك القديم"],
        tests=[
            t("فارغ يتجاهل كل شيء", 'p = FlexiblePlayer([]); p.click_play(); p.click_next(); p.click_previous(); p.click_lock()\nequal((p.state, p.playing, p.index), ("empty", False, 0), "بعد كل الأزرار")'),
            t("أول أغنية", 'p = FlexiblePlayer([]); p.add("A"); equal(p.state, "ready", "بعد الإضافة"); p.click_play(); p.add("B")\nequal((p.state, p.playing, p.playlist), ("playing", True, ["A", "B"]), "الإضافة أثناء التشغيل")\np.click_next(); p.click_next(); equal(p.index, 0, "الالتفاف")'),
            t("قائمة عادية", 'songs = ["A", "B"]; p = FlexiblePlayer(songs); p.click_previous(); p.add("C")\nequal((p.state, p.index, songs), ("ready", 1, ["A", "B"]), "السلوك الأصلي")\np.click_lock(); p.add("D"); equal(p.state, "locked", "الإضافة لا تفك القفل")'),
        ],
    ),
    dict(
        id="l7-wr-09", title="تحديث مجدول", kind="تطبيق نمط", level=3, topics=["document", "contract"], prelude="document",
        prompt=["من «مهمة 1»: مستند منشور يمكن جدولة تحديث له في يوم محدد. اليوم عدد صحيح للتبسيط."],
        requirements=["`ScheduledDocument(Document)` فيها `schedule(content, day)`: مسموحة من `published` فقط، وإلا `PermissionError`، وتنقل إلى `scheduled`.", "`advance(today)`: إذا كان المستند مجدولاً وبلغ `today` اليوم المحدد، يتغير المحتوى ويعود إلى `published`. وإلا لا يحدث شيء.", "المحتوى القديم يبقى ظاهراً حتى يحين الموعد.", "في `scheduled` النشر والتعديل مرفوضان بـ `PermissionError`."],
        hints=["البيانات المؤقتة (النص الجديد واليوم) تخص هذه الحالة وحدها، فضعها في كائن الحالة.", "`Scheduled(document, content, day)` لها `__init__` خاص يستدعي مُنشئ الأب.", "`advance` في السياق تحتاج سلوكاً افتراضياً لا يفعل شيئاً للحالات الأخرى."],
        starter='''\
class Scheduled(DocumentState):
    name = "scheduled"
    # أكمل


class ScheduledDocument(Document):
    # أكمل
    pass
''',
        solution='''\
class Scheduled(DocumentState):
    name = "scheduled"

    def __init__(self, document: Document, content: str, day: int) -> None:
        super().__init__(document)
        self.content = content
        self.day = day

    def publish(self, role: str) -> None:
        raise PermissionError("an update is already scheduled")

    def edit(self, content: str) -> None:
        raise PermissionError("scheduled documents cannot be edited directly")

    def advance(self, today: int) -> None:
        if today >= self.day:
            self.document.content = self.content
            self.document.change_state(Published(self.document))


class ScheduledDocument(Document):
    def schedule(self, content: str, day: int) -> None:
        if not isinstance(self._state, Published):
            raise PermissionError("only published documents can be scheduled")
        self.change_state(Scheduled(self, content, day))

    def advance(self, today: int) -> None:
        if isinstance(self._state, Scheduled):
            self._state.advance(today)
''',
        explain=["جواب المهمة: نعم، نحتاج بيانات إضافية (النص والتاريخ). ولأنها بلا معنى خارج هذه الحالة، فمكانها كائن الحالة، وتختفي معه عند الانتقال.", "الحل يفحص النوع في السياق مرتين لأننا لا نستطيع تعديل العقد هنا. لو ملكنا الملف لأضفنا `schedule` و `advance` إلى `DocumentState` كما في تمرين `archive`."],
        rubric=["البيانات المؤقتة في الحالة", "التحقق قبل الانتقال", "المقارنة `>=` لا `==`", "رفض النشر والتعديل"],
        tests=[
            t("الموعد", 'd = ScheduledDocument("old"); d.publish(); d.publish("admin"); d.schedule("new", 10)\nequal((d.state, d.content), ("scheduled", "old"), "بعد الجدولة")\nd.advance(9); equal((d.state, d.content), ("scheduled", "old"), "قبل الموعد")\nd.advance(12); equal((d.state, d.content), ("published", "new"), "بعد الموعد")\nd.advance(13); equal(d.content, "new", "نداء إضافي")'),
            t("الرفض", 'd = ScheduledDocument("old"); raises(PermissionError, d.schedule, "new", 1); d.advance(5); equal((d.state, d.content), ("draft", "old"), "المسودة")\nd.publish(); raises(PermissionError, d.schedule, "new", 1); d.publish("admin"); d.schedule("new", 3)\nraises(PermissionError, d.edit, "x"); raises(PermissionError, d.publish, "admin")\nequal(d.state, "scheduled", "بعد الرفض")'),
            t("جدولة ثانية بعد التنفيذ", 'd = ScheduledDocument("a"); d.publish(); d.publish("admin")\nd.schedule("b", 1); d.advance(1); d.schedule("c", 2); d.advance(2)\nequal((d.state, d.content), ("published", "c"), "النهاية")'),
        ],
    ),
    dict(
        id="l7-wr-10", title="حالات لا مخرج منها", kind="إضافة دالة", level=2, topics=["conditions", "document"], prelude="",
        prompt=["تسأل «مهمة 4»: هل توجد حالة نصل إليها ولا نخرج منها؟ أجب بالكود بدل الرسم. الجدول: `{(حالة, حدث): حالة تالية}`."],
        requirements=["`reachable(table, start)` تعيد مجموعة كل الحالات التي يمكن بلوغها، ومنها `start`.", "`dead_ends(table, start)` تعيد قائمة مرتبة أبجدياً بالحالات المبلوغة التي لا يخرج منها أي انتقال إلى حالة **أخرى**.", "الدورات في الجدول لا تسبب حلقة لا نهائية."],
        hints=["احتفظ بمجموعة `seen` وقائمة عمل، ولا تضف حالة رأيتها.", "انتقال الحالة إلى نفسها لا يُعد مخرجاً.", "`sorted(...)` تعيد قائمة من المجموعة."],
        starter='''\
def reachable(table: dict, start: str) -> set[str]:
    # اكتب جسم الدالة
    pass


def dead_ends(table: dict, start: str) -> list[str]:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
def reachable(table: dict, start: str) -> set[str]:
    seen, todo = {start}, [start]
    while todo:
        current = todo.pop()
        for (source, _), target in table.items():
            if source == current and target not in seen:
                seen.add(target)
                todo.append(target)
    return seen


def dead_ends(table: dict, start: str) -> list[str]:
    leaving = {source for (source, _), target in table.items() if target != source}
    return sorted(reachable(table, start) - leaving)
''',
        alternatives=['''\
def reachable(table, start):
    seen = {start}
    changed = True
    while changed:
        changed = False
        for (source, _), target in table.items():
            if source in seen and target not in seen:
                seen.add(target)
                changed = True
    return seen

def dead_ends(table, start):
    result = []
    for state in reachable(table, start):
        if all(target == state for (source, _), target in table.items() if source == state):
            result.append(state)
    return sorted(result)
'''],
        explain=["في كود المحاضرة، `published` حالة نهائية: لا خروج منها. هذا مقصود، لأن التعديل المباشر ممنوع. لو أُضيفت `Scheduled` لأصبح لها مخرج.", "الحالة التي لا يمكن بلوغها خطأ تصميم أيضاً، وتكشفها `reachable` بالمقارنة مع كل الأسماء."],
        rubric=["منع التكرار اللانهائي", "استبعاد الانتقال إلى النفس", "الترتيب", "البدء من `start`"],
        tests=[
            t("آلة المستند", 'T = {("draft", "publish"): "moderation", ("draft", "edit"): "draft", ("moderation", "publish"): "published", ("moderation", "edit"): "draft", ("published", "publish"): "published"}\nequal(reachable(T, "draft"), {"draft", "moderation", "published"}, "reachable")\nequal(dead_ends(T, "draft"), ["published"], "dead_ends")'),
            t("دورة بلا نهاية", 'T = {("ready", "play"): "playing", ("playing", "play"): "ready", ("ready", "lock"): "locked", ("locked", "lock"): "ready"}\nequal(dead_ends(T, "ready"), [], "المشغّل")'),
            t("غير مبلوغة وفارغة", 'T = {("a", "x"): "c", ("a", "y"): "b", ("z", "x"): "w"}\nequal((reachable(T, "a"), dead_ends(T, "a")), ({"a", "b", "c"}, ["b", "c"]), "النتيجة")\nequal((reachable({}, "s"), dead_ends({}, "s")), ({"s"}, ["s"]), "جدول فارغ")'),
        ],
    ),
    dict(
        id="l7-wr-11", title="بطاقة تُحجب بعد ثلاث محاولات", kind="تطبيق نمط", level=3, topics=["contract", "refusal"], prelude="",
        prompt=["مثال جديد لم يرد في المحاضرة. اكتب بطاقة صراف بحالات `ready` و `unlocked` و `blocked`."],
        requirements=["`Card(pin)` تبدأ `ready`. `enter(pin)` الصحيحة تنقل إلى `unlocked` وتعيد `True`، والخاطئة تعيد `False`.", "ثلاث محاولات خاطئة **متتالية** تنقل إلى `blocked`. النجاح يصفّر العدّاد.", "`eject()` من `unlocked` تعيد إلى `ready`. في `ready` تُتجاهل، ولا تصفّر المحاولات الخاطئة.", "في `blocked` كل عملية ترفع `PermissionError`، ومنها `enter` بالرقم الصحيح.", "الخاصية `card.state` تعيد الاسم."],
        hints=["أين العدّاد؟ إذا كان في كائن `Ready`، فهو يبدأ من الصفر مع كل `Ready` جديدة، وهذا يناسبنا هنا.", "`Ready.eject` لا تنشئ كائناً جديداً، فالعدّاد يبقى.", "`Unlocked.enter`: قرر سلوكها. الاختبارات لا تفحصها."],
        starter='''\
class Card:
    def __init__(self, pin: str) -> None:
        self._pin = pin
        self.state = "ready"
        self.wrong = 0

    def enter(self, pin: str) -> bool:
        if pin == self._pin:
            self.state = "unlocked"
            return True
        self.wrong += 1
        if self.wrong == 3:
            self.state = "blocked"
        return False
''',
        solution='''\
class Ready:
    name = "ready"

    def __init__(self, card: "Card") -> None:
        self.card = card
        self.wrong = 0

    def enter(self, pin: str) -> bool:
        if pin == self.card.pin:
            self.card.change_state(Unlocked(self.card))
            return True
        self.wrong += 1
        if self.wrong == 3:
            self.card.change_state(Blocked(self.card))
        return False

    def eject(self) -> None: ...


class Unlocked:
    name = "unlocked"

    def __init__(self, card: "Card") -> None:
        self.card = card

    def enter(self, pin: str) -> bool:
        return True

    def eject(self) -> None:
        self.card.change_state(Ready(self.card))


class Blocked:
    name = "blocked"

    def __init__(self, card: "Card") -> None:
        self.card = card

    def enter(self, pin: str) -> bool:
        raise PermissionError("card is blocked")

    def eject(self) -> None:
        raise PermissionError("card is blocked")


class Card:
    def __init__(self, pin: str) -> None:
        self.pin = pin
        self._state = Ready(self)

    @property
    def state(self) -> str:
        return self._state.name

    def change_state(self, state) -> None:
        self._state = state

    def enter(self, pin: str) -> bool:
        return self._state.enter(pin)

    def eject(self) -> None:
        self._state.eject()
''',
        alternatives=['''\
class Card:
    def __init__(self, pin):
        self._pin, self.state, self._wrong = pin, "ready", 0

    def enter(self, pin):
        if self.state == "blocked":
            raise PermissionError("blocked")
        if self.state == "unlocked":
            return True
        if pin == self._pin:
            self.state, self._wrong = "unlocked", 0
            return True
        self._wrong += 1
        if self._wrong >= 3:
            self.state = "blocked"
        return False

    def eject(self):
        if self.state == "blocked":
            raise PermissionError("blocked")
        if self.state == "unlocked":
            self.state = "ready"
'''],
        explain=["الكود الأولي فيه ثلاثة أخطاء: البطاقة المحجوبة تُفتح بالرقم الصحيح، والعدّاد لا يُصفَّر بعد النجاح، و `eject` غائبة.", "الاختبارات تفحص السلوك فقط، لذلك تقبل حلاً بالشروط. لكن في سؤال يطلب نمط State اكتب الأصناف، فالمصحح يقرأ البنية.", "الرفض هنا باستثناء لأن للعملية عواقب."],
        rubric=["ثلاث حالات بسلوك واضح", "العدّاد المتتالي", "رفض كل العمليات بعد الحجب", "لا تصفير بـ `eject`"],
        tests=[
            t("الفتح والإخراج", 'c = Card("1234"); equal((c.state, c.enter("1234"), c.state), ("ready", True, "unlocked"), "الفتح"); c.eject(); equal(c.state, "ready", "eject")'),
            t("ثلاث خاطئة متتالية", 'c = Card("1"); equal([c.enter("x") for _ in range(3)], [False] * 3, "المحاولات"); equal(c.state, "blocked", "الحالة")\nraises(PermissionError, c.enter, "1"); raises(PermissionError, c.eject); equal(c.state, "blocked", "بعد الرفض")'),
            t("النجاح يصفّر", 'c = Card("1"); c.enter("x"); c.enter("x"); c.enter("1"); c.eject(); c.enter("x"); c.enter("x")\nequal(c.state, "ready", "أربع خاطئة غير متتالية")'),
            t("`eject` لا تصفّر", 'c = Card("1"); c.enter("x"); c.enter("x"); c.eject(); c.enter("x")\nequal(c.state, "blocked", "التحايل بإخراج البطاقة")'),
        ],
    ),
]
