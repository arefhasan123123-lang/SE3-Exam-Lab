"""استنتاج الخرج — المحاضرة 7."""

from ..helpers import step

OUTPUTS = [
    dict(
        id="l7-out-01", title="طريق المستند إلى النشر", level=1, topics=["document"], prelude="document",
        code='''\
doc = Document("v1")
doc.publish("<<role>>")  #@one
print(doc.state)  #@p1
doc.edit("v2")  #@edit
print(doc.state, doc.content)  #@p2
doc.publish()  #@two
doc.publish("admin")  #@three
doc.publish()  #@four
print(doc.state)  #@p3
''',
        steps=[
            step("one p1", "النشر من المسودة يذهب إلى المراجعة مهما كان الدور، حتى لو كان مديراً.", [0, 1]),
            step("edit p2", "التعديل في المراجعة يطبع رسالته، ويغيّر النص، ويعيد المستند إلى المسودة.", [2, 3]),
            step("two three", "المسار من جديد: مراجعة، ثم نشر بدور المدير.", [4, 5]),
            step("four p3", "نشر المنشور لا يرفع استثناءً. يطبع رسالة وتبقى الحالة.", [6, 7]),
        ],
        variants=[dict(role="admin")],
        trap="المدير لا يقفز من المسودة إلى النشر. `Draft.publish` لا تنظر إلى الدور أصلاً.",
    ),
    dict(
        id="l7-out-02", title="القفل أثناء التشغيل", level=1, topics=["player"], prelude="player",
        code='''\
p = AudioPlayer(["A", "B", "C"])
for _ in range(<<n>>):  #@for
    p.click_play()  #@play
print(p.state, p.playing)  #@p1
p.click_lock()  #@lock
p.click_play()  #@ignored
p.click_next()  #@ignored2
print(p.state, p.playing, p.playlist[p.index])  #@p2
p.click_lock()  #@unlock
print(p.state)  #@p3
''',
        variants=[dict(n=1), dict(n=2)],
        derive=lambda v: dict(state="playing" if v["n"] == 1 else "ready", flag=v["n"] == 1),
        steps=[
            step("for play p1", "زر التشغيل يبدّل بين Ready و Playing. بعد <<n>> من الضغطات: `<<state>>`.", [0]),
            step("lock ignored ignored2 p2", "الحالة المقفلة تتجاهل التشغيل والتخطي. لم يتغير `playing` ولا الأغنية.", [1]),
            step("unlock p3", "فك القفل يقرأ `player.playing` وهي `<<flag>>`، فيعود إلى `<<state>>`.", [2]),
        ],
        trap="القفل لا يوقف الموسيقى. المعلومة محفوظة في السياق، والحالة المقفلة تسأل عنها عند الخروج.",
    ),
    dict(
        id="l7-out-03", title="شروط متتالية", level=1, topics=["conditions"],
        code='''\
class Doc:
    def __init__(self):
        self.state = "draft"

    def loose(self):
        if self.state == "draft":  #@l1
            self.state = "moderation"
        if self.state == "moderation":  #@l2
            self.state = "published"

    def strict(self):
        if self.state == "draft":  #@s1
            self.state = "moderation"
        elif self.state == "moderation":  #@s2
            self.state = "published"

a, b = Doc(), Doc()
a.loose()  #@a
b.strict()  #@b
print(a.state, b.state)  #@p1
b.<<name>>()  #@again
print(b.state)  #@p2
b.state = "draft"
b.strict(); b.loose(); b.strict()  #@many
print(b.state)  #@p3
''',
        steps=[
            step("a l1 l2 b s1 p1", "`if` الثانية فحصت القيمة **الجديدة** فمرّ المستند بمرحلتين في نداء واحد. مع `elif` يُنفَّذ فرع واحد.", [0]),
            step("again s2 p2", "نداء ثانٍ ينقل من المراجعة إلى النشر.", [1]),
            step("many p3", "مراجعة، ثم نشر، ثم لا فرع مطابق فلا يتغير شيء.", [2]),
        ],
        variants=[dict(name="strict")],
        trap="بعد تغيير الحالة داخل الدالة، كل `if` لاحقة ترى القيمة الجديدة. نمط State يمنع هذا الخطأ من الأساس.",
    ),
    dict(
        id="l7-out-04", title="مرجع إلى حالة قديمة", level=3, topics=["contract"], prelude="document",
        code='''\
doc = Document("v1")
old = doc._state  #@old
doc.publish()  #@one
review = doc._state  #@review
doc.publish("admin")  #@two
print(old.name, review.name, doc.state)  #@p1
print(old.document is doc, old is doc._state)  #@p2
old.edit("<<c>>")  #@oldedit
print(doc.state, doc.content)  #@p3
old.publish("x")  #@oldpub
print(doc.state, doc._state is review)  #@p4
''',
        variants=[dict(c="v9"), dict(c="oops")],
        steps=[
            step("one two", "المسار العادي حتى النشر.", [0, 1]),
            step("old review p1", "المتغيران يحتفظان بكائني الحالة السابقين. تغيّر المستند لا يغيّر الكائنات القديمة.", [2]),
            step("p2", "الحالة القديمة ما زالت تعرف المستند نفسه، لكن المستند لم يعد يستخدمها.", [3]),
            step("oldedit p3", "نادينا `Draft.edit` مباشرة، فغيّرت محتوى مستند منشور! الحماية في `Published`، ونحن تجاوزناها.", [4]),
            step("oldpub p4", "والأسوأ: `Draft.publish` تنقل المستند إلى **كائن مراجعة جديد**.", [5, 6]),
        ],
        trap="نادِ السياق دائماً ولا تحتفظ بكائن حالة. الشرطة السفلية في `_state` تحذير من هذا بالذات.",
    ),
    dict(
        id="l7-out-05", title="عدّاد داخل الحالة", level=2, topics=["contract"],
        code='''\
class Idle:
    name = "idle"

    def __init__(self, door):
        self.door = door
        self.tries = 0  #@reset

    def push(self):
        self.tries += 1  #@inc
        self.door.total += 1
        if self.tries == <<n>>:  #@chk
            self.door.state = Open(self.door)  #@open

class Open:
    name = "open"

    def __init__(self, door):
        self.door = door

    def push(self):
        self.door.total += 1
        self.door.state = Idle(self.door)  #@idle

class Door:
    def __init__(self):
        self.total = 0
        self.state = Idle(self)

door, path = Door(), []
for _ in range(6):  #@loop
    door.state.push()
    path.append(door.state.name)
print(*path)  #@p1
print(door.total, getattr(door.state, "tries", "none"))  #@p2
''',
        variants=[dict(n=2), dict(n=3)],
        prints_rules=lambda v: {"path": [0], "sum": [1]},
        derive=lambda v: {2: dict(cycle="idle ثم open ثم idle", last="آخر ضغطة أنشأت `Idle` جديدة، فعدّادها 0"),
                          3: dict(cycle="idle ثم idle ثم open ثم idle", last="بعد العودة إلى `Idle` جاءت ضغطتان، فالعدّاد 2")}[v["n"]],
        steps=[
            step("inc chk open idle loop p1", "تتكرر الدورة: <<cycle>>.", "path"),
            step("reset p2", "`total` في السياق فيبقى عبر الانتقالات. أما `tries` ففي كائن الحالة، ويبدأ من الصفر مع كل كائن جديد: <<last>>.", "sum"),
        ],
        trap="ما يجب أن يبقى بعد الانتقال مكانه السياق. وما يخص زيارة واحدة للحالة مكانه الحالة.",
    ),
    dict(
        id="l7-out-06", title="السطر الذي بعد الانتقال", level=3, topics=["contract", "document"],
        code='''\
class State:
    def __init__(self, doc):
        self.doc = doc

class Draft(State):
    name = "draft"
    def publish(self):
        self.doc.go(Review(self.doc))  #@go
        print(self.name, self.doc.state.name)  #@after

class Review(State):
    name = "review"
    def publish(self):
        self.doc.go(Final(self.doc))
        return self.doc.state.name  #@ret

class Final(State):
    name = "final"
    def publish(self):
        return "done"

class Doc:
    def __init__(self):
        self.state = Draft(self)
        self.path = [self.state.name]

    def go(self, state):
        self.path.append(f"{self.state.name}>{state.name}")  #@path
        self.state = state

    def publish(self):
        return self.state.publish()  #@deleg

doc = Doc()
for _ in range(<<n>>):  #@loop
    print(doc.publish())  #@p1
print(doc.path)  #@p2
''',
        variants=[dict(n=2), dict(n=3)],
        prints_rules=lambda v: {"after": [0], "none": [1], "ret": [2], "done": [3] if v["n"] == 3 else [], "path": [v["n"] + 1]},
        steps=[
            step("go after", "الانتقال غيّر `doc.state`، لكن الدالة الجارية تخص كائن `Draft` القديم، و `self` ما زالت تشير إليه.", "after"),
            step("deleg loop p1", "`Draft.publish` لا تعيد شيئاً، فيُطبع `None`.", "none"),
            step("ret", "بعد `go` صارت حالة المستند `final`.", "ret"),
            step("loop", "عدد النداءات في هذه النسخة <<n>>. الحالة النهائية تعيد `done` عند كل نداء ولا تنتقل.", "done"),
            step("path p2", "المسار سُجّل قبل الإسناد، لذلك يحوي الاسم القديم والجديد.", "path"),
        ],
        trap="`change_state` لا توقف الدالة ولا تغيّر `self`. كل ما بعدها يُنفَّذ باسم الحالة القديمة.",
    ),
    dict(
        id="l7-out-07", title="حالة لا تعرّف شيئاً", level=2, topics=["player", "refusal"], prelude="player",
        code='''\
class Muted(PlayerState):
    name = "muted"

    def click_play(self):
        self.player.change_state(ReadyState(self.player))  #@play

p = AudioPlayer(["A", "B"])
p.click_play()  #@start
p.change_state(Muted(p))  #@muted
print(p.click_next(), p.click_lock(), p.state)  #@p1
print(p.playlist[p.index], p.playing)  #@p2
p.click_play()  #@back
print(p.state, p.playing)  #@p3
for _ in range(<<n>>):
    p.click_next()  #@next
print(p.playlist[p.index], PlayerState(p).name)  #@p4
''',
        variants=[dict(n=1), dict(n=2)],
        steps=[
            step("muted p1", "الدوال الموروثة جسمها `...` فتعيد `None` ولا تغيّر شيئاً.", [0]),
            step("start p2", "الأغنية لم تتغير، والتشغيل ما زال مستمراً من قبل.", [1]),
            step("play back p3", "الحالة الجديدة تنتقل إلى Ready **دون** `stop_playback`، فنتج وضع متناقض: `ready` و `playing=True`.", [2]),
            step("next p4", "في Ready يعمل التخطي. و `PlayerState` نفسها تُنشأ دون خطأ لأنها بلا دوال مجردة، واسمها `?`.", [3]),
        ],
        trap="كل انتقال يجب أن يترك بيانات السياق متسقة مع الحالة الجديدة. وراثة `ABC` وحدها لا تمنع إنشاء الصنف.",
    ),
    dict(
        id="l7-out-08", title="جدول انتقالات", level=2, topics=["conditions", "refusal"],
        code='''\
TABLE = {
    ("draft", "publish"): "review",
    ("review", "publish"): "live",
    ("review", "edit"): "draft",
}

def ignore(state, event):
    return TABLE.get((state, event), state)  #@get

def refuse(state, event):
    return TABLE[state, event]  #@idx

state = "draft"
for event in ("edit", "publish", "<<e>>", "publish"):  #@loop
    state = ignore(state, event)
    print(event, state)  #@p1
try:
    refuse(state, "delete")  #@ref
except KeyError as error:
    print("no", error)  #@p2
print(state)  #@p3
''',
        variants=[dict(e="edit"), dict(e="publish")],
        prints_rules=lambda v: {"a": [0], "b": [1], "c": [2], "d": [3], "e": [4, 5]},
        derive=lambda v: {"edit": dict(third="التعديل في المراجعة يعيد إلى المسودة", fourth="والنشر بعدها يعود إلى المراجعة"),
                          "publish": dict(third="النشر من المراجعة يصل إلى `live`", fourth="ولا يوجد انتقال من `live`، فتبقى الحالة")}[v["e"]],
        steps=[
            step("get loop p1", "لا يوجد مفتاح `(draft, edit)`، فتعيد `get` الحالة نفسها: تجاهل.", "a"),
            step("p1", "انتقال موجود في الجدول.", "b"),
            step("p1", "<<third>>.", "c"),
            step("p1", "<<fourth>>.", "d"),
            step("ref idx p2 p3", "القراءة بالأقواس ترفع `KeyError` للمفتاح الغائب: رفض. والمفتاح هنا `tuple` فتُطبع كما هي، والحالة لم تتغير.", "e"),
        ],
        trap="`get` مع قيمة افتراضية = تجاهل. `[...]` = رفض. الفرق بين المفهومين سطر واحد.",
    ),
    dict(
        id="l7-out-09", title="دخول وخروج", level=2, topics=["contract"],
        code='''\
class State:
    def enter(self, ctx): print("enter", type(self).__name__)  #@enter
    def exit(self, ctx): print("exit", type(self).__name__)  #@exit

class Off(State): pass
class On(State): pass

class Boot(State):
    def enter(self, ctx):
        super().enter(ctx)
        ctx.go(On())  #@auto

class Lamp:
    def __init__(self):
        self.state = Off()  #@init

    def go(self, state):
        self.state.exit(self)  #@g1
        self.state = state  #@g2
        state.enter(self)  #@g3

lamp = Lamp()
lamp.go(<<first>>())  #@go
print(type(lamp.state).__name__)  #@p
''',
        variants=[dict(first="Boot"), dict(first="On")],
        prints_rules=lambda v: {"off": [0], "in": [1], "auto": [2, 3] if v["first"] == "Boot" else [], "end": [4 if v["first"] == "Boot" else 2]},
        derive=lambda v: dict(auto="`Boot` تنتقل فور دخولها، فيبدأ `go` ثانٍ قبل أن ينتهي الأول." if v["first"] == "Boot" else "`On` لا تنتقل عند الدخول، فلا سطور إضافية في هذه النسخة."),
        steps=[
            step("init go g1 exit", "الإنشاء وضع `Off` مباشرة دون `enter`. وأول سطر يأتي من الخروج منها.", "off"),
            step("g2 g3 enter", "الإسناد أولاً ثم الدخول إلى `<<first>>`.", "in"),
            step("auto", "<<auto>>", "auto"),
            step("p", "الحالة الأخيرة `On` في الحالتين.", "end"),
        ],
        trap="لو كُتب الإسناد بعد `enter` لألغى الانتقال الداخلي، وعاد المصباح إلى `Boot`.",
    ),
    dict(
        id="l7-out-10", title="رفض في منتصف الدالة", level=2, topics=["refusal", "document"],
        code='''\
class Doc:
    def __init__(self):
        self.state, self.log = "review", []

    def safe(self, role):
        if role != "admin":  #@s1
            raise PermissionError(role)  #@s2
        self.state = "live"
        self.log.append("safe")

    def risky(self, role):
        self.state = "live"  #@r1
        if role != "admin":
            raise PermissionError(role)  #@r2
        self.log.append("risky")

for name in ("safe", "risky"):  #@loop
    for role in ("<<who>>", "admin"):
        doc = Doc()  #@new
        try:
            getattr(doc, name)(role)  #@call
        except PermissionError as error:
            doc.log.append(f"no:{error}")  #@ex
        print(name, doc.state, doc.log)  #@p
''',
        variants=[dict(who="author"), dict(who="guest")],
        steps=[
            step("loop new call s1 s2 ex p", "الفحص أولاً: الاستثناء منع التغيير.", [0]),
            step("p", "المدير يمر بكل الأسطر.", [1]),
            step("r1 r2 ex p", "الحالة تغيّرت **قبل** الفحص. الاستثناء لا يتراجع عما نُفّذ.", [2]),
            step("p", "مع المدير لا يظهر فرق بين الدالتين، لذلك لا يكشف الاختبار الناجح هذا الخطأ.", [3]),
        ],
        trap="رفع الاستثناء لا يعيد القيم القديمة. افحص كل الشروط قبل أول تغيير.",
    ),
    dict(
        id="l7-out-11", title="حالة مشتركة بين كائنين", level=3, topics=["contract"],
        code='''\
class Off:
    def __init__(self): self.owner = None
    def press(self): self.owner.state = ON; ON.owner = self.owner  #@offp

class On:
    def __init__(self): self.owner = None
    def press(self): self.owner.state = OFF; OFF.owner = self.owner  #@onp

OFF, ON = Off(), On()  #@single

class Lamp:
    def __init__(self, name):
        self.name, self.state = name, OFF
        OFF.owner = self  #@own

    def press(self): self.state.press()
    def show(self): return f"{self.name}:{type(self.state).__name__}"

a, b = Lamp("<<x>>"), Lamp("b")  #@two
a.press()  #@p1
print(a.show(), b.show())  #@s1
a.press()  #@p2
print(a.show(), b.show())  #@s2
print(a.state is OFF, ON.owner.name)  #@s3
''',
        variants=[dict(x="a"), dict(x="room")],
        steps=[
            step("single own two p1 offp s1", "كائن `OFF` واحد لمصباحين، وآخر من كتب `owner` هو `b`. ضغطنا `<<x>>` فاشتعل `b`!", [0]),
            step("p2 s2", "حالة `<<x>>` ما زالت `OFF`، ومالك `OFF` ما زال `b`، فلا يتغير شيء جديد.", [1]),
            step("s3", "الكائن المشترك يحفظ آخر مالك فقط.", [2]),
        ],
        trap="إذا كانت الحالة تحمل مرجع السياق فلا تشاركها بين كائنين. أنشئ كائناً جديداً، أو مرّر السياق كمعامل في كل نداء.",
    ),
]
