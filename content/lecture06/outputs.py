"""استنتاج الخرج — المحاضرة 6."""

from ..helpers import step

OUTPUTS = [
    dict(
        id="l6-out-01", title="من يكتب أولاً؟", level=1, topics=["order"], prelude="notifier",
        code='''\
chain = <<outer>>Decorator(<<inner>>Decorator(ConsoleNotifier()))  #@chain
for line in chain.send("Lab", "at 9"):  #@send
    print(line)
print(len(chain.send("Lab", "at 9")), len(ConsoleNotifier().send("Lab", "at 9")))  #@p
''',
        variants=[dict(outer="Slack", inner="Email"), dict(outer="Email", inner="Slack")],
        steps=[
            step("send", "الأساس أولاً: كل غلاف يستدعي الداخل قبل أن يضيف سطره.", [0]),
            step("chain", "الأقرب إلى الأساس هو `<<inner>>`، فيضيف سطره قبل الخارجي.", [1]),
            step("chain", "الخارجي يضيف أخيراً.", [2]),
            step("p", "ثلاثة أسطر مع الأغلفة، وسطر واحد للأساس وحده.", [3]),
        ],
        trap="تُقرأ السلسلة من اليمين إلى اليسار لمعرفة ترتيب الأسطر، لأن الإضافة تأتي بعد نتيجة الداخل.",
    ),
    dict(
        id="l6-out-02", title="قبل وبعد", level=1, topics=["delegation", "order"],
        code='''\
class Base:
    def run(self):
        print("run")  #@run
        return 1

class Layer:
    def __init__(self, inner, name):
        self.inner = inner
        self.name = name

    def run(self):
        print("in", self.name)  #@in
        result = self.inner.run()  #@call
        print("out", self.name)  #@out
        return result * <<k>>  #@ret

print(Layer(Layer(Base(), "A"), "B").run())  #@p
''',
        variants=[dict(k=2), dict(k=3)],
        derive=lambda v: dict(total=v["k"] ** 2),
        steps=[
            step("in call", "نبدأ من الخارج: B ثم A. كل طبقة تطبع ثم تستدعي ما بداخلها.", [0, 1]),
            step("run", "وصلنا إلى الأساس.", [2]),
            step("out", "في العودة ينعكس الترتيب: A ينتهي قبل B.", [3, 4]),
            step("ret p", "كل طبقة تضرب بـ <<k>>، فالناتج 1 × <<k>> × <<k>> = <<total>>.", [5]),
        ],
        trap="ما يُكتب قبل النداء الداخلي ينفَّذ من الخارج إلى الداخل، وما بعده من الداخل إلى الخارج.",
    ),
    dict(
        id="l6-out-03", title="تدقيق في الداخل وفي الخارج", level=2, topics=["behavior", "order"], prelude="notifier",
        code='''\
class UpperDecorator(NotifierDecorator):
    def send(self, subject, message):
        return super().send(subject, message.upper())  #@up

inside = AuditDecorator(ConsoleNotifier())  #@inside
outside = AuditDecorator(SMSDecorator(UpperDecorator(inside)))  #@outside

print(outside.send("Quiz", "<<m>>"))  #@send
print(outside.log, inside.log)  #@log
inside.send("Direct", "x")  #@direct
print(len(outside.log), len(inside.log))  #@p
''',
        variants=[dict(m="now"), dict(m="room 5")],
        steps=[
            step("up send", "الغلاف `UpperDecorator` يغيّر الرسالة **للداخل** فقط. الأساس يرى الأحرف الكبيرة، و `SMSDecorator` يلفّه من الخارج فيستخدم الرسالة الأصلية.", [0]),
            step("outside inside log", "كل مدقق يسجل ما وصل إليه: الخارجي قبل التغيير، والداخلي بعده.", [1]),
            step("direct p", "النداء المباشر على الداخلي لا يمر بالخارجي.", [2]),
        ],
        trap="تعديل المدخلات يؤثر في كل ما هو أعمق من الغلاف، ولا يؤثر في ما يحيط به.",
    ),
    dict(
        id="l6-out-04", title="غلاف يوقف السلسلة", level=3, topics=["behavior", "order"], prelude="notifier",
        code='''\
class QuietDecorator(NotifierDecorator):
    def send(self, subject, message):
        if "spam" in message:
            return []  #@stop
        return super().send(subject, message)

audit = AuditDecorator(ConsoleNotifier())
chain = <<outer>>Decorator(QuietDecorator(SMSDecorator(audit)))  #@chain

for message in ("hello", "spam offer"):
    lines = chain.send("A", message)  #@send
    print([line.split("]")[0] + "]" for line in lines])  #@p
print(len(audit.log))  #@log
print(QuietDecorator(chain).send("A", "spam") == [], len(audit.log))  #@last
''',
        variants=[dict(outer="Email"), dict(outer="Slack")],
        steps=[
            step("chain send p", "الرسالة العادية تمر بكل الطبقات: الأساس، ثم SMS، ثم `<<outer>>`.", [0]),
            step("stop p", "الإيقاف منع ما بداخله: لا أساس ولا SMS ولا تدقيق. لكن `<<outer>>` **خارج** غلاف الإيقاف فأضاف سطره.", [1]),
            step("log", "المدقق رأى الرسالة الأولى فقط.", [2]),
            step("last", "وضع الإيقاف في أقصى الخارج يمنع الجميع، والسجل لم يتغير.", [3]),
        ],
        trap="«يوقف السلسلة» تعني يوقف ما في داخله. الغلاف الخارجي لا يعرف أن الداخل رفض.",
    ),
    dict(
        id="l6-out-05", title="سعر فوق سعر", level=1, topics=["composition", "order"],
        code='''\
class Coffee:
    def cost(self): return 10
    def name(self): return "coffee"

class Extra:
    def __init__(self, drink, title, price):
        self.drink, self.title, self.price = drink, title, price

    def cost(self): return self.drink.cost() + self.price  #@add
    def name(self): return self.drink.name() + "+" + self.title  #@name

class Half:
    def __init__(self, drink):
        self.drink = drink

    def cost(self): return self.drink.cost() / 2  #@half
    def name(self): return f"half({self.drink.name()})"

a = Half(Extra(Coffee(), "milk", <<m>>))  #@a
b = Extra(Half(Coffee()), "milk", <<m>>)  #@b
print(a.name(), a.cost())  #@p1
print(b.name(), b.cost())  #@p2
print(Extra(Extra(Coffee(), "milk", 1), "milk", 1).name())  #@p3
''',
        variants=[dict(m=4), dict(m=6)],
        derive=lambda v: dict(x=(10 + v["m"]) / 2, y=5.0 + v["m"], s=10 + v["m"]),
        steps=[
            step("a half add p1", "الخصم في الخارج، فيشمل الحليب: <<s>> / 2 = <<x>>.", [0]),
            step("b p2", "الخصم على القهوة وحدها: 5.0 ثم + <<m>> = <<y>>.", [1]),
            step("name p3", "الغلاف نفسه مرتين مسموح، وكل كائن يضيف مرة.", [2]),
        ],
        trap="القسمة `/` تعطي `float` دائماً. والأقواس المتداخلة هي ترتيب العمليات.",
    ),
    dict(
        id="l6-out-06", title="ما الذي خُزّن فعلاً؟", level=2, topics=["data-source", "order"],
        code='''\
class Store:
    def write(self, text): self.text = text
    def read(self): return self.text

class Reverse:
    def __init__(self, inner): self.inner = inner
    def write(self, text): self.inner.write(text[::-1])  #@rw
    def read(self): return self.inner.read()[::-1]

class Tag:
    def __init__(self, inner): self.inner = inner
    def write(self, text): self.inner.write("#" + text)  #@tw
    def read(self): return self.inner.read()[1:]  #@tr

one, two = Store(), Store()
a = Reverse(Tag(one))  #@a
b = Tag(Reverse(two))  #@b
for source in (a, b):
    source.write("<<w>>")  #@write
print(one.text, two.text)  #@p1
print(a.read(), b.read())  #@p2
print(Tag(two).read(), Reverse(one).read())  #@p3
''',
        variants=[dict(w="abc"), dict(w="exam")],
        steps=[
            step("a b write rw tw p1", "الأول يعكس ثم يضيف العلامة. الثاني يضيف العلامة ثم يعكس الكل، فتصبح العلامة في النهاية.", [0]),
            step("p2", "كل سلسلة تفك عملياتها بعكس الترتيب، فيعود النص كاملاً.", [1]),
            step("tr p3", "القراءة بغلاف واحد من سلسلة مختلفة: `Tag` يحذف أول حرف وليس العلامة، و `Reverse` يعكس العلامة مع النص.", [2]),
        ],
        trap="النص المخزن يعتمد على الترتيب، والقراءة تنجح فقط بالسلسلة نفسها التي كتبت.",
    ),
    dict(
        id="l6-out-07", title="العربية تكشف الخلل", level=3, topics=["data-source"], prelude="source",
        code='''\
def trip(source, text):
    source.write(text)  #@write
    try:
        return source.read() == text  #@read
    except UnicodeDecodeError:
        return "broken"  #@bad

def chains():
    yield EncryptionDecorator(FileDataSource())
    yield EncryptionDecorator(CompressionDecorator(FileDataSource()))
    yield CompressionDecorator(EncryptionDecorator(FileDataSource()))  #@third

for text in ("Lina", "", "لينا"):
    print([trip(source, text) for source in chains()])  #@p
print(CompressionDecorator(FileDataSource()).write("a") == "a")  #@last
''',
        steps=[
            step("write read p", "النص الإنجليزي والنص الفارغ يعودان سليمين في كل الترتيبات، لأن كل حرف بايت واحد.", [0, 1]),
            step("bad third p", "الحرف العربي بايتان. القراءة تفك UTF-8 والبايتات ما زالت معكوسة، فتفشل. في السلسلة الثالثة يصل إلى التشفير نص base64 لاتيني من الضغط، فلا مشكلة.", [2]),
            step("last", "`write` تعيد ما خُزّن فعلاً، وهو نص base64 لا الأصل.", [3]),
        ],
        trap="اختبار round-trip بنص إنجليزي فقط لا يثبت شيئاً عن العربية. هذا عيب حقيقي في الكود المرافق.",
    ),
    dict(
        id="l6-out-08", title="أين اختفى السجل؟", level=2, topics=["delegation", "behavior"], prelude="notifier",
        code='''\
audit = AuditDecorator(ConsoleNotifier())
chain = SMSDecorator(audit)  #@wrap
chain.send("A", "1")
print(hasattr(chain, "log"), chain._wrapped.log)  #@p1

layer, names = chain, []
while hasattr(layer, "_wrapped"):  #@while
    names.append(type(layer).__name__[:3])  #@name
    layer = layer._wrapped  #@next
print(names, type(layer).__name__)  #@p2
print(isinstance(chain, AuditDecorator), isinstance(chain, NotifierDecorator))  #@p3
audit._wrapped = SlackDecorator(ConsoleNotifier())  #@swap
print(len(chain.send("<<s>>", "2")), audit.log[-1])  #@p4
''',
        variants=[dict(s="B"), dict(s="Quiz")],
        steps=[
            step("wrap p1", "الغلاف الخارجي لا يملك `log`. نصل إليه عبر الكائن الداخلي أو باحتفاظنا بمرجع إليه.", [0]),
            step("while name next p2", "نزلنا طبقة بعد طبقة حتى وصلنا إلى كائن بلا `_wrapped`، وهو الأساس.", [1]),
            step("p3", "`chain` من نوع `SMSDecorator`. احتواؤه على مدقق لا يجعله مدققاً: تركيب لا وراثة.", [2]),
            step("swap p4", "استبدال الداخل وقت التشغيل أضاف قناة دون تعديل `chain`: الأساس و Slack و SMS.", [3]),
        ],
        trap="تغليف كائن يخفي خصائصه الإضافية. احتفظ بمرجع للمدقق قبل تغليفه.",
    ),
    dict(
        id="l6-out-09", title="قائمة تكبر وحدها", level=3, topics=["delegation"],
        code='''\
class Base:
    def __init__(self):
        self.lines = ["base"]

    def get(self):
        return self.lines  #@same

class Plus:
    def __init__(self, inner): self.inner = inner
    def get(self):
        return self.inner.get() + ["plus"]  #@new

class Push:
    def __init__(self, inner): self.inner = inner
    def get(self):
        lines = self.inner.get()
        lines.append("push")  #@push
        return lines

base = Base()
plus, push = Plus(base), Push(base)
print(len(plus.get()), len(plus.get()), base.lines)  #@p1
print(len(push.get()), len(push.get()))  #@p2
print(base.lines, len(plus.get()))  #@p3
print(push.get() is base.lines, len(Push(Plus(base)).get()))  #@p4
''',
        steps=[
            step("new p1", "`+` تبني قائمة جديدة في كل مرة، والأصل لا يتغير.", [0]),
            step("same push p2", "`append` تعدّل القائمة التي يملكها الأساس، فتكبر مع كل نداء.", [1]),
            step("p3", "الأثر باقٍ في الأساس، ويراه كل غلاف آخر.", [2]),
            step("p4", "`get` أعادت القائمة نفسها بعد إضافة ثالثة (أربعة عناصر). ثم `Plus` يبني قائمة جديدة من خمسة، و `Push` يضيف إليها سادساً دون لمس الأصل.", [3]),
        ],
        trap="كود المحاضرة يستخدم `+` لا `append`. الفرق ليس أسلوباً، بل حماية لحالة الداخل.",
    ),
    dict(
        id="l6-out-10", title="محاولة ثانية", level=2, topics=["behavior"],
        code='''\
class Flaky:
    def __init__(self, bad):
        self.bad = bad
        self.calls = 0

    def send(self, text):
        self.calls += 1  #@call
        if self.calls <= self.bad:
            raise OSError(f"try {self.calls}")  #@boom
        return f"ok:{text}"

class Retry:
    def __init__(self, inner, times):
        self.inner, self.times = inner, times

    def send(self, text):
        for attempt in range(self.times):  #@for
            try:
                return self.inner.send(text)  #@ret
            except OSError as error:
                last = str(error)  #@save
        return f"gave up: {last}"  #@give

for bad in (0, <<b>>, 5):  #@loop
    base = Flaky(bad)
    print(Retry(base, 3).send("hi"), base.calls)  #@p
base = Flaky(3)
print(Retry(Retry(base, 2), 2).send("x"), base.calls)  #@nest
''',
        variants=[dict(b=1), dict(b=2)],
        derive=lambda v: dict(n=v["b"] + 1),
        steps=[
            step("ret p", "النجاح من أول مرة: `return` تنهي الحلقة فوراً.", [0]),
            step("call boom save p", "فشل <<b>> ثم نجاح في المحاولة <<n>>.", [1]),
            step("for give p", "ثلاث محاولات فاشلة، ثم تُعاد رسالة آخر خطأ.", [2]),
            step("nest", "الغلاف الداخلي حاول مرتين ثم **أعاد نصاً** ولم يرفع استثناءً. الخارجي يظنه نجاحاً فلا يعيد المحاولة.", [3]),
        ],
        trap="غلاف يحوّل الفشل إلى قيمة عادية يخدع كل غلاف خارجه. رفع آخر استثناء أفضل.",
    ),
    dict(
        id="l6-out-11", title="غلاف يرث الأساس", level=3, topics=["composition", "delegation"],
        code='''\
class Sender:
    def __init__(self):
        self.sent = []

    def send(self, text):
        self.sent.append(text)  #@app
        return len(self.sent)  #@len

    def send_all(self, texts):
        return [self.send(text) for text in texts]  #@all

class Loud(Sender):
    def send(self, text):
        return super().send(text.upper())  #@loud

class LoudWrapper:
    def __init__(self, inner):
        self.inner = inner

    def send(self, text):
        return self.inner.send(text.upper())

    def send_all(self, texts):
        return self.inner.send_all(texts)  #@pass

child = Loud()
base = Sender()
wrapper = LoudWrapper(base)
print(child.send_all(["a", "b"]), child.sent)  #@p1
print(wrapper.send("c"), wrapper.send_all(["d"]), base.sent)  #@p2
print(isinstance(child, Sender), isinstance(wrapper, Sender))  #@p3
''',
        steps=[
            step("all loud app len p1", "في الوراثة `self` هو الابن، فـ `send_all` الموروثة تستدعي `send` الجديدة.", [0]),
            step("pass p2", "في التركيب `send_all` تعمل داخل الكائن الأساسي، و `self` فيه هو الأساس. لذلك لا تمر `d` بالغلاف.", [1]),
            step("p3", "الغلاف ليس ابناً للأساس. اتفاقهما على الواجهة يكفي في Python.", [2]),
        ],
        trap="النداءات الداخلية بين دوال الأساس لا تعود إلى الغلاف. هذا أهم فرق عملي بين الوراثة والتركيب.",
    ),
]
