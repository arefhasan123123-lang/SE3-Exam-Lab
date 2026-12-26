"""أسئلة الأتمتة 85-100 — منقولة حرفياً من بنك الدكتور (الصفحات 16-19، والمفتاح صفحة 24 و 25)."""

MCQ = [
    dict(
        id="mcq-85", number=85, page=16, topics=["document"],
        text="مستند في حالة Draft، وهذه دالة النشر فيها. ما حالة المستند بعد `doc.publish(\"author\")`؟",
        code='''\
def publish(self, role):  # in Draft
    self.document.change_state(Moderation(self.document))''',
        options=["`moderation`", "`PermissionError`", "`published`", "`draft` كما هي"],
        answer=0,
        key_reason="النشر من المسودة ينقل إلى المراجعة بغض النظر عن الدور: `change_state(Moderation(...))`.",
        explain="المعامل `role` يصل إلى الدالة ولا يُستخدم فيها. حتى `publish(\"admin\")` من المسودة تذهب إلى المراجعة فقط، لا إلى النشر.",
        why_not=[None, "لا يوجد فحص صلاحية في `Draft`.", "النشر النهائي يحتاج نداءً ثانياً من مدير.", "نُفّذ `change_state`."],
        verify=dict(prelude="document", prints="draft -> moderation\nmoderation", code='doc = Document("x")\ndoc.publish("author")\nprint(doc.state)'),
    ),
    dict(
        id="mcq-86", number=86, page=16, topics=["document", "refusal"],
        text="مستند في حالة Moderation، وهذه دالة النشر فيها. ماذا يحدث عند `doc.publish(\"author\")`؟",
        code='''\
def publish(self, role):  # in Moderation
    if role != "admin": raise PermissionError(role)
    self.document.change_state(Published(self.document))''',
        options=["لا يحدث شيء", "ينتقل إلى `published`", "يعود إلى `draft`", "`PermissionError`"],
        answer=3,
        key_reason="`Moderation.publish` يتحقق `if role != \"admin\"` ويرمي `PermissionError`.",
        explain="الاستثناء يوقف الدالة قبل `change_state`، فتبقى الحالة `moderation`. هذا «رفض» لا «تجاهل».",
        why_not=["التجاهل يعني عدم رفع استثناء.", "السطر الأخير لم يُنفَّذ.", "التعديل هو ما يعيده إلى المسودة.", None],
        verify=dict(prelude="document", prints="draft -> moderation\nPermissionError moderation", code='''\
doc = Document("x")
doc.publish()
try:
    doc.publish("author")
except PermissionError as error:
    print(type(error).__name__, doc.state)'''),
    ),
    dict(
        id="mcq-87", number=87, page=16, topics=["document"],
        text="مستند في حالة Moderation، وهذه دالة التعديل فيها. ما حالته بعد `doc.edit(\"new\")`؟",
        code='''\
def edit(self, content):  # in Moderation
    self.document.content = content
    self.document.change_state(Draft(self.document))''',
        options=["`published`", "`draft` من جديد", "`moderation`", "`PermissionError`"],
        answer=1,
        key_reason="التعديل في المراجعة يغير المحتوى ويعيد المستند إلى المسودة.",
        explain="القاعدة منطقية: ما راجعه المدير لم يعد هو النص الحالي، فيجب أن تبدأ المراجعة من جديد.",
        why_not=["النشر يحتاج مديراً.", None, "السطر الثاني غيّر الحالة.", "الرفض في حالة Published فقط."],
        verify=dict(prelude="document", prints="draft -> moderation\nediting in moderation sends the document back to draft\ndraft new", code='doc = Document("x")\ndoc.publish()\ndoc.edit("new")\nprint(doc.state, doc.content)'),
    ),
    dict(
        id="mcq-88", number=88, page=17, topics=["document", "refusal"],
        text="مستند في حالة Published، وهذه دالة التعديل فيها. ماذا يحدث عند `doc.edit(\"x\")`؟",
        code='''\
def edit(self, content):  # in Published
    raise PermissionError("published documents are read-only")''',
        options=["`PermissionError`", "يتغير المحتوى فقط", "يعود إلى `draft`", "ينتقل إلى `moderation`"],
        answer=0,
        key_reason="`Published.edit` يرمي `PermissionError` لأن المستندات المنشورة لا تُعدَّل مباشرة.",
        explain="الدالة سطر واحد يرفع الاستثناء، فلا يتغير المحتوى ولا الحالة.",
        why_not=[None, "لا يوجد إسناد للمحتوى.", "هذا سلوك Moderation.", "لا يوجد انتقال."],
        note="نص الرسالة في السؤال `published documents are read-only` يختلف عن كود المحاضرة: `published documents cannot be edited directly`. نوع الاستثناء واحد، والجواب لا يتأثر. إذا سُئلت عن الخرج فاكتب نص الكود المعطى أمامك.",
        verify=dict(prelude="document", prints="draft -> moderation\nmoderation -> published\nPermissionError: published documents cannot be edited directly", code='''\
doc = Document("x")
doc.publish()
doc.publish("admin")
try:
    doc.edit("y")
except PermissionError as error:
    print(f"{type(error).__name__}: {error}")'''),
    ),
    dict(
        id="mcq-89", number=89, page=17, topics=["document", "refusal"],
        text="مستند في حالة Published، وهذه دالة النشر فيها. ماذا يحدث عند `doc.publish(\"admin\")`؟",
        code='''\
def publish(self, role):  # in Published
    print("already published: nothing to do")''',
        options=["يعود إلى حالة `draft`", "يعود إلى `moderation`", "يطبع أنه منشور ولا يتغير", "`PermissionError` للدور"],
        answer=2,
        key_reason="`Published.publish` لا يرمي استثناء؛ يطبع «already published: nothing to do»، وهي عملية idempotent.",
        explain="idempotent: تكرار العملية لا يغيّر النتيجة بعد المرة الأولى. نشر المنشور لا ضرر منه، فلا داعي لاستثناء.",
        why_not=["لا يوجد `change_state`.", "لا يوجد `change_state`.", None, "لا يُفحص الدور هنا."],
        verify=dict(prelude="document", prints="draft -> moderation\nmoderation -> published\nalready published: nothing to do\npublished", code='doc = Document("x")\ndoc.publish()\ndoc.publish("admin")\ndoc.publish("admin")\nprint(doc.state)'),
    ),
    dict(
        id="mcq-90", number=90, page=17, topics=["contract"],
        text="لماذا يفوّض `Document.publish` إلى `self._state.publish(role)` بدل فحص الحالة؟",
        code='''\
def publish(self, role: str = "author") -> None:
    self._state.publish(role)''',
        options=["لتسريع الطباعة على الشاشة", "لأن الحالة تقرر الانتقال", "لأن Document لا يملك حالة", "لمنع تغيير المحتوى"],
        answer=1,
        key_reason="السياق يحمل الحالة ويفوض، وكل حالة تطبق العقد وتستدعي `change_state` عند الانتقال، فلا توجد شروط نوع في السياق.",
        explain="السياق يعرف **من** الحالة الحالية، ولا يعرف **ماذا** تفعل. لذلك لا تحتاج إلى تعديل `publish` عند إضافة حالة جديدة تطبق العقد نفسه.",
        why_not=["لا علاقة بالأداء.", None, "يملكها في `_state`.", "المحتوى يتغير في `edit`."],
    ),
    dict(
        id="mcq-91", number=91, page=17, topics=["contract"],
        text="لماذا يُمرَّر `self` عند إنشاء `Moderation(self.document)` داخل Draft؟",
        options=["للتحقق من صلاحية admin", "لنسخ محتوى المستند الحالي", "لتعرف الحالة الجديدة سياقها", "لإعادة الحالة إلى draft"],
        answer=2,
        key_reason="كل حالة تحتفظ بمرجع إلى السياق `self.document` لتستدعي `change_state` وتعدل المحتوى.",
        explain="الحالة الجديدة ستحتاج إلى تغيير حالة المستند لاحقاً، فلا بد أن تعرف أي مستند تخدم.",
        why_not=["الفحص داخل `Moderation.publish`.", "يُمرَّر مرجع لا نسخة.", None, "الاتجاه هنا إلى المراجعة."],
        note="صياغة السؤال تقول «يُمرَّر `self`»، لكن الكود يمرر `self.document` أي **المستند**، لا كائن الحالة. لو مررت `self` فعلاً لفشل أول انتقال تالٍ، لأن كائن `Draft` لا يملك `change_state`.",
        verify=dict(prelude="document", prints="moderation -> published\nAttributeError: 'Draft' object has no attribute 'change_state'", code='''\
wrong = Moderation(Draft(Document("x")))
try:
    wrong.publish("admin")
except AttributeError as error:
    print(f"{type(error).__name__}: {error}")'''),
    ),
    dict(
        id="mcq-92", number=92, page=17, topics=["player", "refusal"],
        text="في مشغل موسيقى بنمط State، لا تعرّف الحالة Locked أي انتقال لزر التشغيل (تتجاهله). ماذا يحدث عند `click_play()` وهو مقفل؟",
        options=["ينتقل إلى `playing`", "`PermissionError` لأنه مقفل", "لا تغيير، الانتقال غير معرّف", "ينتقل إلى `ready`"],
        answer=2,
        key_reason="الحالة المقفلة لا تعرّف هذا الانتقال أصلاً، فالزر يُتجاهل، وهذا «تجاهل» مناسب لتفاعل الواجهة.",
        explain="`LockedState` ترث `click_play` من `PlayerState`، وجسمها `...` لا يفعل شيئاً. لا حالة تتغير ولا يبدأ التشغيل.",
        why_not=["لا يوجد `change_state`.", "لا يوجد `raise`.", None, "الخروج من القفل بزر القفل فقط."],
        verify=dict(prelude="player", prints="locked False", code='p = AudioPlayer(["A"])\np.click_lock()\np.click_play()\nprint(p.state, p.playing)'),
    ),
    dict(
        id="mcq-93", number=93, page=18, topics=["player"],
        text="المشغل في Locked وكان `playing` يساوي True. إلى أي حالة ينتقل عند `click_lock()`؟",
        code='''\
self.player.change_state(
    PlayingState(self.player) if self.player.playing else ReadyState(self.player)
)''',
        options=["`LockedState`", "`PlayingState`", "`ReadyState`", "يبقى في `LockedState`"],
        answer=1,
        key_reason="Locked تعرف إلى أين تعود: Playing إن كان المشغل يعمل، وإلا Ready؛ وحالة التشغيل محفوظة في السياق.",
        explain="اقرأ التعبير الشرطي هكذا: القيمة الأولى **إذا** تحقق الشرط، والثانية **وإلا**. القفل لا يوقف الموسيقى.",
        why_not=["هذه الحالة الحالية.", None, "لو كان `playing` يساوي False.", "زر القفل يخرج من القفل."],
        verify=dict(prelude="player", prints="PlayingState", code='p = AudioPlayer(["A"])\np.click_play()\np.click_lock()\np.click_lock()\nprint(type(p._state).__name__)'),
    ),
    dict(
        id="mcq-94", number=94, page=18, topics=["player"],
        text="المشغل في Ready، و `start_playback()` تجعل `playing = True`. ما الحالة وقيمة `playing` بعد `click_play()`؟",
        code='''\
def click_play(self):  # in ReadyState
    self.player.start_playback()
    self.player.change_state(PlayingState(self.player))''',
        options=["`playing` و `False`", "`locked` و `True`", "`playing` و `True`", "`ready` و `True`"],
        answer=2,
        key_reason="`ReadyState.click_play` يبدأ التشغيل `start_playback()` ثم ينتقل إلى PlayingState.",
        explain="سطران، وكل سطر يغيّر شيئاً: الأول `player.playing`، والثاني كائن الحالة. اسم الحالة `playing` وخاصية السياق `playing` شيئان مختلفان.",
        why_not=["السطر الأول جعلها True.", "لم يُضغط زر القفل.", None, "السطر الثاني غيّر الحالة."],
        verify=dict(prelude="player", prints="playing True", code='p = AudioPlayer(["A"])\np.click_play()\nprint(p.state, p.playing)'),
    ),
    dict(
        id="mcq-95", number=95, page=18, topics=["player"],
        text="المشغل في Playing. ماذا يفعل زر التشغيل وفق الدالة التالية؟",
        code='''\
def click_play(self):  # in PlayingState
    self.player.stop_playback()
    self.player.change_state(ReadyState(self.player))''',
        options=["ينتقل إلى الحالة Locked مباشرة", "يعيد التشغيل من البداية", "يوقف التشغيل ويعود إلى Ready", "ينتقل إلى الأغنية التالية"],
        answer=2,
        key_reason="في Playing يوقفه زر التشغيل ويعود إلى Ready، كما في الخرج: `state: ready playing: False`.",
        explain="الزر نفسه، والنتيجة عكس ما كانت في Ready. هذا هو النمط: السلوك يتبع الحالة لا اسم الزر.",
        why_not=["هذا زر القفل.", "لا يتغير `index`.", None, "هذا `click_next`."],
        verify=dict(prelude="player", prints="state: ready playing: False", code='p = AudioPlayer(["A"])\np.click_play()\np.click_play()\nprint("state:", p.state, "playing:", p.playing)'),
    ),
    dict(
        id="mcq-96", number=96, page=18, topics=["refusal"],
        text="ما الفرق بين «تجاهل» و«رفض» الانتقال، ومتى يناسب كل منهما؟",
        options=["رفض للواجهة / تجاهل للعواقب", "كلاهما يغير الحالة", "تجاهل للواجهة / رفض للعواقب", "كلاهما يرمي استثناءً"],
        answer=2,
        key_reason="التجاهل مناسب لتفاعل واجهة (الزر لا يستجيب)، والرفض باستثناء مناسب لعملية لها عواقب.",
        explain="اسأل: هل يضر المستخدم أن يظن أن العملية نجحت؟ في النشر نعم، فنرفض. في زر مقفل لا، فنتجاهل.",
        why_not=["معكوس.", "لا يغيّرها أي منهما.", None, "التجاهل لا يرمي شيئاً."],
    ),
    dict(
        id="mcq-97", number=97, page=18, topics=["conditions"],
        text="ما الذي يحدث عند إضافة حالة جديدة في التنفيذ الساذج مقابل State؟",
        options=["تعديل كل دالة / صنف واحد", "لا فرق جوهري بينهما", "تعديل العميل فقط / لا شيء", "إضافة صنف / تعديل كل دالة"],
        answer=0,
        key_reason="جدول المقارنة: التنفيذ الساذج يعدّل كل دالة، ومع State تضيف صنفاً واحداً.",
        explain="في التنفيذ الساذج كل دالة فيها سلسلة `if` على الحالة، فكل واحدة تحتاج فرعاً جديداً.",
        why_not=[None, "الفرق في عدد المواضع المعدّلة.", "العميل لا يتغير في الحالتين.", "معكوس."],
        note="«صنف واحد» دقيقة عندما لا تأتي الحالة بحدث جديد. ولكي يصل المستند إليها يجب أن تنتقل إليها حالة موجودة، وإذا احتاجت دالة جديدة مثل `archive` فستعدّل العقد والسياق أيضاً. الجواب الرسمي هو المطلوب في الامتحان.",
    ),
    dict(
        id="mcq-98", number=98, page=19, topics=["contract"],
        text="لماذا يُعد اختبار كل حالة بمعزل ممكناً مع State؟",
        options=["لأن الحالات frozen", "لأن السياق لا يحمل حالة", "لأن سلوك الحالة في صنف مستقل", "لأن الانتقالات ممنوعة"],
        answer=2,
        key_reason="مع State يُختبر كل حالة بمعزل، بينما التنفيذ الساذج يحتاج تجهيز السياق كاملاً.",
        explain="تستطيع إنشاء `Published(fake_document)` مباشرة واختبار `edit` دون المرور بالمسودة والمراجعة.",
        why_not=["لا علاقة بـ `dataclass`.", "السياق يحملها في `_state`.", None, "الانتقالات أساس النمط."],
        verify=dict(prelude="document", prints="PermissionError", code='''\
try:
    Published(None).edit("x")
except PermissionError as error:
    print(type(error).__name__)'''),
    ),
    dict(
        id="mcq-99", number=99, page=19, topics=["conditions"],
        text="وجدنا الشرط `if self.playing` مكرراً في عدة حالات. ماذا يعني ذلك وفق تنبيه المحاضرة؟",
        options=["أن الزر يجب أن يرمي استثناء", "أن الحالة يجب أن تكون published", "أن نمط State غير مناسب", "إشارة إلى حدود خاطئة"],
        answer=3,
        key_reason="التكرار إشارة إلى حدود خاطئة؛ نسأل هل هذا منطق حالة أم منطق سياق.",
        explain="الشرط المتكرر يعني أن قراراً واحداً موزع على أصناف كثيرة. انقله إلى دالة واحدة في السياق، أو اجعله حالة مستقلة.",
        why_not=["لا علاقة بالاستثناءات.", "هذا مثال المستند.", "المشكلة في التقسيم لا في النمط.", None],
    ),
    dict(
        id="mcq-100", number=100, page=19, topics=["contract"],
        text="ما الذي يميز State عن مجرد اختيار كائن مساعد من الخارج في كل نداء؟",
        options=["السياق يفحص نوع الحالة", "الكائن ينتقل بين حالاته بنفسه", "الكائن لا يغير سلوكه أبداً", "الحالة لا تعرف الحالة التالية"],
        answer=1,
        key_reason="في State الكائن ينتقل بين حالاته بنفسه استجابة للأحداث، والحالة تعرف الحالة التالية.",
        explain="العميل ينادي `publish()` ولا يمرر حالة ولا يختارها. النداء نفسه بعد قليل يعطي سلوكاً مختلفاً لأن الكائن تغيّر من الداخل.",
        why_not=["غياب الفحص هو هدف النمط.", None, "تغيير السلوك هو تعريف النمط.", "تعرفها وتنشئها."],
    ),
]
