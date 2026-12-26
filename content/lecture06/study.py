"""الشرح التفاعلي للمحاضرة 6."""

from ..helpers import analogy, bullets, callout, check, code, erratum, h, p, practice, section, table, trace, whatif

STUDY = [
    section(
        "composition", "الوراثة أم التركيب؟", 7, ["composition"],
        "أن تحسب عدد الأصناف في كل طريقة، وتعرف متى تنفجر الوراثة.",
        analogy("طبقات الملابس في الشتاء", "لا تشتري «قميصاً مع سترة مع معطف» كقطعة واحدة لكل طقس. ترتدي قميصاً، ثم تضيف سترة إن بردت، ثم معطفاً إن أمطرت. كل طبقة تلفّ ما قبلها، وتنزعها متى شئت.",
                ["القميص", "`ConsoleNotifier` (الأساس)"], ["السترة والمعطف", "أغلفة"], ["قطعة لكل طقس", "صنف لكل تركيبة بالوراثة"]),
        p("خدمة ترسل إشعاراً. يطلب العميل SMS، ثم Slack، ثم سجل تدقيق. بالوراثة نكتب صنفاً لكل تركيبة. مع ثلاث إضافات اختيارية نصل إلى 8 تركيبات، ومع خمس إلى 32."),
        table(["المقارنة", "الوراثة", "Decorator"],
              ["الوحدة", "صنف لكل تركيبة", "غلاف صغير لكل سلوك"],
              ["وقت التركيب", "ثابت عند كتابة الكود", "عند بناء السلسلة وقت التشغيل"],
              ["الترتيب", "ثابت", "تختاره أنت"],
              ["الاختبار", "تركيبات كاملة", "كل غلاف وحده"]),
        code("سلسلة تُبنى من قائمة إعدادات", '''\
chain = ConsoleNotifier()
for wrapper in (EmailDecorator, SlackDecorator):     # قد تأتي من ملف إعدادات
    chain = wrapper(chain)
for line in chain.send("Lab", "at 9"):
    print(line)
''', prelude="notifier", note="حاول أن تفعل هذا بالوراثة: ستحتاج صنفاً مكتوباً مسبقاً لكل قائمة ممكنة."),
        whatif("فرق عملي بين الطريقتين",
               ("نداء داخلي في الأساس مع الوراثة", '''\
class Sender:
    def send(self, text): return text
    def both(self, text): return [self.send(text), self.send(text)]

class Loud(Sender):
    def send(self, text): return super().send(text.upper())

print(Loud().both("hi"))''', "`self` هو الابن، فتُستدعى النسخة الجديدة."),
               ("النداء نفسه مع غلاف", '''\
class Sender:
    def send(self, text): return text
    def both(self, text): return [self.send(text), self.send(text)]

class Loud:
    def __init__(self, inner): self.inner = inner
    def send(self, text): return self.inner.send(text.upper())
    def both(self, text): return self.inner.both(text)

print(Loud(Sender()).both("hi"))''', "داخل الأساس `self` هو الأساس، فلا يمر النداء بالغلاف.")),
        callout("why", "اختبار `test_base_notifier_can_be_used_alone` يثبت أن الأساس يعمل دون أغلفة. إذا احتاج الأساس إلى غلاف كي يعمل، فالتصميم هش (سؤال الأتمتة 81)."),
        check("أربع إضافات اختيارية مستقلة. كم غلافاً نكتب، وكم تركيبة ممكنة دون حساب الترتيب؟", ["4 أغلفة و 16 تركيبة", "16 غلافاً و 4 تركيبات", "4 أغلفة و 4 تركيبات"], 0,
              ["صحيح. كل إضافة موجودة أو غائبة: 2 مرفوعة إلى 4.", "الأغلفة بعدد الإضافات.", "يمكن الجمع بينها."]),
        practice("l6-out-05", "l6-out-11", "l6-wr-06", "l6-wr-09", "mcq-79", "mcq-81"),
    ),
    section(
        "delegation", "فوّض ثم أضف", 10, ["delegation"],
        "أن تكتب غلافاً كاملاً بالعقد نفسه، وتميّز بين `self.send` و `super().send` و `self._wrapped.send`.",
        analogy("ترجمة رسالة", "المترجم يستلم الرسالة، ويوصلها إلى صاحبها، ثم يضيف ملاحظة في أسفل الرد. إن نسي التوصيل ضاعت الرسالة. وإن أوصلها إلى نفسه دار في حلقة لا تنتهي.",
                ["التوصيل", "`self._wrapped.send(...)`"], ["الملاحظة", "`+ [سطر]`"], ["التوصيل إلى نفسه", "`self.send(...)`"]),
        p("`NotifierDecorator` يحفظ الكائن الداخلي ويفوّض إليه، ولا يضيف شيئاً. الأغلفة الفرعية ترثه وتستدعي `super().send(...)` ثم تضيف سطرها. العميل ينادي `send` مرة واحدة ولا يعرف عدد الطبقات."),
        trace("نداء واحد يمر بثلاث طبقات", '''\
class Console:
    def send(self, text):
        return ["console:" + text]  #@base

class Decorator:
    def __init__(self, wrapped):
        self._wrapped = wrapped

    def send(self, text):
        return self._wrapped.send(text)  #@pass

class Email(Decorator):
    def send(self, text):
        lines = super().send(text)  #@e1
        return lines + ["email:" + text]  #@e2

class SMS(Decorator):
    def send(self, text):
        lines = super().send(text)  #@s1
        return lines + ["sms:" + text]  #@s2

chain = SMS(Email(Console()))
print(chain.send("hi"))  #@p
''',
              ("s1", 1, ["type(self).__name__", "type(self._wrapped).__name__"], "الغلاف الخارجي يعمل أولاً، لكنه يبدأ بطلب نتيجة الداخل."),
              ("pass", 1, ["type(self).__name__"], "`super().send` وصلت إلى الغلاف الأساسي، وهو يمرر النداء إلى `_wrapped`."),
              ("e1", 1, ["type(self._wrapped).__name__"], "البريد يفعل الشيء نفسه مع الأساس."),
              ("base", 1, ["text"], "وصلنا إلى آخر الطبقات. أول سطر يُنشأ هنا."),
              ("e2", 1, ["lines"], "في طريق العودة يضيف البريد سطره."),
              ("s2", 1, ["lines"], "ثم يضيف SMS سطره. الخارجي آخر من يضيف.")),
        whatif("ماذا لو تغيّر سطر التفويض؟",
               ("حذفناه", '''\
class Pager(NotifierDecorator):
    def send(self, subject, message):
        return [f"[pager] {subject}"]

print(Pager(EmailDecorator(ConsoleNotifier())).send("A", "b"))''', "القنوات الداخلية لم تُستدعَ. ضاعت الرسالة عنها بصمت.", "notifier"),
               ("كتبنا `self.send`", '''\
class Push(NotifierDecorator):
    def send(self, subject, message):
        return self.send(subject, message)

try:
    Push(ConsoleNotifier()).send("A", "b")
except RecursionError:
    print("RecursionError")''', "الدالة تستدعي نفسها بلا نهاية.", "notifier"),
               ("نسينا `super().__init__`", '''\
class Count(NotifierDecorator):
    def __init__(self, wrapped):
        self.n = 0

try:
    Count(ConsoleNotifier()).send("A", "b")
except AttributeError as error:
    print(error)''', "`_wrapped` يُنشأ في مُنشئ الأب، ولم يُستدعَ.", "notifier"),
               ("استخدمنا `append` بدل `+`", '''\
class Base:
    lines = ["base"]
    def get(self): return self.lines

class Push:
    def __init__(self, inner): self.inner = inner
    def get(self):
        result = self.inner.get()
        result.append("x")
        return result

wrapped = Push(Base())
wrapped.get()
print(wrapped.get())''', "عدّلنا القائمة التي يملكها الداخل، فتكبر مع كل نداء. `+` تبني قائمة جديدة.")),
        callout("trap", "إذا أضاف الغلاف معاملاً إلزامياً إلى `send` فقد كسر العقد، ولا يمكن تغليفه بغيره. ضع الإعدادات الإضافية في المُنشئ."),
        check("ماذا يعيد `NotifierDecorator(ConsoleNotifier()).send(\"A\", \"b\")`؟", ["قائمة فارغة", "نتيجة الأساس كما هي", "سطرين"], 1,
              ["الغلاف الأساسي يفوّض ويعيد النتيجة.", "صحيح. غلاف شفاف.", "لا يضيف سطراً."]),
        practice("l6-out-02", "l6-out-08", "l6-out-09", "l6-wr-01", "l6-wr-02", "l6-wr-10", "l6-bug-01", "l6-bug-02", "l6-bug-03", "l6-bug-05", "l6-bug-09", "mcq-71", "mcq-80"),
    ),
    section(
        "order", "الترتيب جزء من التصميم", 8, ["order"],
        "أن تكتب ترتيب الأسطر من شكل السلسلة مباشرة.",
        analogy("تغليف هدية", "تضع العطر على الهدية ثم تغلّفها، أو تغلّفها ثم ترش العطر على الورق. الخطوات نفسها، والنتيجة مختلفة.",
                ["العطر ثم الورق", "`Paper(Perfume(gift))`"], ["الورق ثم العطر", "`Perfume(Paper(gift))`"]),
        table(["ما يفعله الغلاف", "متى ينفَّذ", "الاتجاه"],
              ["قبل استدعاء الداخل", "في الذهاب", "من الخارج إلى الداخل"],
              ["بعد استدعاء الداخل", "في العودة", "من الداخل إلى الخارج"]),
        code("العدد نفسه، والترتيب مختلف", '''\
def tags(chain):
    return [line.split()[0] for line in chain.send("O", "m")]

print(tags(SMSDecorator(EmailDecorator(ConsoleNotifier()))))
print(tags(EmailDecorator(SMSDecorator(ConsoleNotifier()))))
''', prelude="notifier", note="الأساس أولاً دائماً، لأن كل غلاف يضيف بعد نتيجة الداخل."),
        erratum("«أنشئ السلسلة بترتيب معاكس» والسلسلة ليست معكوسة", "4",
                "نقطة التحقق 1 تطلب ترتيباً معاكساً ثم تكتب `SMSDecorator(EmailDecorator(ConsoleNotifier()))`. هذا هو الترتيب نفسه المستخدم في مثال الصفحة، فلن ترى أي فرق.",
                '''\
printed = SMSDecorator(EmailDecorator(ConsoleNotifier()))
print([line.split()[0] for line in printed.send("O", "m")])''',
                '''\
reversed_chain = EmailDecorator(SMSDecorator(ConsoleNotifier()))
print([line.split()[0] for line in reversed_chain.send("O", "m")])''',
                "السلسلة المعكوسة فعلاً هي `EmailDecorator(SMSDecorator(...))`، وهي التي يسأل عنها سؤال الأتمتة 70. العدد يبقى 3، والترتيب وحده يتغير.", prelude="notifier"),
        whatif("غلاف يعدّل المدخلات",
               ("وضعنا التكبير في الداخل", '''\
class Upper(NotifierDecorator):
    def send(self, subject, message):
        return super().send(subject, message.upper())

print(SMSDecorator(Upper(ConsoleNotifier())).send("A", "hi"))''', "التعديل يصل إلى ما هو أعمق من الغلاف فقط. SMS في الخارج فلم يتأثر.", "notifier"),
               ("وضعناه في الخارج", '''\
class Upper(NotifierDecorator):
    def send(self, subject, message):
        return super().send(subject, message.upper())

print(Upper(SMSDecorator(ConsoleNotifier())).send("A", "hi"))''', "الآن كل الطبقات ترى النص المعدّل.", "notifier")),
        check("في `A(B(base))` يضيف كل غلاف سطره بعد الداخل. ما الترتيب؟", ["base ثم B ثم A", "A ثم B ثم base", "base ثم A ثم B"], 0,
              ["صحيح.", "هذا ترتيب الدخول، لا ترتيب الإضافة.", "B أقرب إلى الأساس."]),
        practice("l6-out-01", "l6-out-03", "mcq-69", "mcq-70"),
    ),
    section(
        "behavior", "أغلفة السلوك: تسجيل وإيقاف وإعادة", 9, ["behavior"],
        "أن تكتب غلافاً يعمل قبل النداء أو بعده أو يمنعه، دون أن يخفي الفشل.",
        analogy("بوابة المبنى", "دفتر الزوار يسجل من دخل ولا يغيّر شيئاً. الحارس قد يمنع الدخول. وموظف الاستقبال يعيد الاتصال بالمكتب إن لم يرد. ثلاثة أدوار على الباب نفسه.",
                ["الدفتر", "`AuditDecorator`"], ["الحارس", "`RateLimitDecorator`"], ["إعادة الاتصال", "غلاف إعادة المحاولة"]),
        p("`AuditDecorator` لا يضيف قناة، بل يضيف أثراً جانبياً: يكتب في `log` ثم يمرر النداء ويعيد النتيجة كما هي. السجل يعدّ النداءات، لا الأسطر."),
        trace("غلاف يوقف ما بداخله فقط", '''\
class Base:
    def send(self, text):
        return ["base"]

class Quiet:
    def __init__(self, inner):
        self.inner = inner

    def send(self, text):
        if text == "spam":  #@chk
            return []  #@stop
        return self.inner.send(text)

class Email:
    def __init__(self, inner):
        self.inner = inner

    def send(self, text):
        lines = self.inner.send(text)
        return lines + ["email"]  #@email

print(Quiet(Email(Base())).send("spam"))
print(Email(Quiet(Base())).send("spam"))
''',
              ("chk", 1, ["text", "type(self.inner).__name__"], "غلاف الإيقاف في الخارج، وكل القنوات داخله."),
              ("stop", 1, [], "يعيد قائمة فارغة من النوع نفسه، ولا يمرر النداء."),
              ("chk", 2, ["type(self.inner).__name__"], "الآن غلاف الإيقاف في الداخل. البريد يلفّه."),
              ("stop", 2, [], "الأساس لم يُستدعَ."),
              ("email", 1, ["lines"], "البريد لا يعرف أن الداخل رفض، فأضاف سطره. الرسالة المرفوضة أُرسلت بالبريد!")),
        whatif("ماذا لو أخطأنا في موضع السطر؟",
               ("كتبنا التسجيل بعد `return`", '''\
class Audit(NotifierDecorator):
    log = []
    def send(self, subject, message):
        return super().send(subject, message)
        self.log.append(subject)

audit = Audit(ConsoleNotifier())
audit.send("A", "b")
print(audit.log)''', "سطر ميت لا يُنفَّذ أبداً. احفظ النتيجة، ثم سجّل، ثم أعد.", "notifier"),
               ("نسينا `return`", '''\
class Audit(NotifierDecorator):
    def send(self, subject, message):
        super().send(subject, message)

try:
    SMSDecorator(Audit(ConsoleNotifier())).send("A", "b")
except TypeError as error:
    print("TypeError")''', "الغلاف أعاد `None`، والخطأ ظهر في `SMSDecorator` السليم.", "notifier"),
               ("سجّلنا قبل الإرسال ثم فشل", '''\
class Offline:
    def send(self, subject, message):
        raise OSError("down")

audit = AuditDecorator(Offline())
try:
    audit.send("A", "b")
except OSError:
    print(audit.log)''', "السجل يقول إن الرسالة موجودة، وهي لم تُرسل. «قبل» تعني طُلب، و «بعد» تعني تم (مهمة 3).", "notifier")),
        callout("exam", "إذا طُلب غلاف يرفض: أعد قيمة من **النوع نفسه** (قائمة فارغة)، ولا تستدعِ الداخل، وضع الغلاف في أقصى الخارج. اذكر النقاط الثلاث."),
        check("`AuditDecorator(SMSDecorator(EmailDecorator(ConsoleNotifier())))` ونداء `send` مرتين. كم عنصراً في `log`؟", ["2", "6", "3"], 0,
              ["صحيح. عنصر لكل نداء.", "هذا مجموع الأسطر المعادة.", "هذا عدد أسطر نداء واحد."]),
        practice("l6-out-04", "l6-out-10", "l6-wr-03", "l6-wr-04", "l6-wr-07", "l6-bug-04", "l6-bug-06", "l6-bug-08", "l6-bug-10", "mcq-72", "mcq-82", "mcq-83"),
    ),
    section(
        "data-source", "الضغط والتشفير: ذهاب وعودة", 12, ["data-source"],
        "أن تكتب خطوات القراءة من خطوات الكتابة بترتيب معكوس، وتكشف غلافاً لا يعكس عمله.",
        analogy("جوارب ثم حذاء", "ترتدي الجوارب ثم الحذاء. عند الخلع يجب أن تبدأ بالحذاء. من يحاول خلع الجوارب أولاً لن ينجح.",
                ["الارتداء", "`write` من الخارج إلى الداخل"], ["الخلع", "`read` من الداخل إلى الخارج"], ["آخر ما لبست", "أول ما تفك"]),
        table(["السلسلة `Encryption(Compression(File))`", "الترتيب الفعلي"],
              ["`write(data)`", "تشفير ← ضغط ← تخزين"], ["`read()`", "فك ضغط ← فك تشفير ← النص"], ["round-trip", "النص الأصلي حرفياً"]),
        trace("نسخة مبسطة: علامة ثم عكس", '''\
class Store:
    def write(self, text):
        self.text = text  #@save

    def read(self):
        return self.text

class Tag:
    def __init__(self, inner):
        self.inner = inner

    def write(self, text):
        self.inner.write("#" + text)  #@tw

    def read(self):
        return self.inner.read()[1:]  #@tr

class Reverse:
    def __init__(self, inner):
        self.inner = inner

    def write(self, text):
        self.inner.write(text[::-1])  #@rw

    def read(self):
        raw = self.inner.read()  #@r1
        return raw[::-1]  #@r2

source = Reverse(Tag(Store()))
source.write("abc")  #@w
print(source.read())  #@p
''',
              ("rw", 1, ["text", "text[::-1]"], "الخارجي يعمل أولاً عند الكتابة: يعكس النص."),
              ("tw", 1, ["text"], "وصل النص معكوساً إلى `Tag`، فأضاف العلامة."),
              ("save", 1, ["text"], "هذا ما خُزّن فعلاً."),
              ("tr", 1, ["self.inner.text"], "عند القراءة يعمل الداخلي أولاً: يحذف العلامة."),
              ("r2", 1, ["raw"], "ثم يعكس الخارجي. عاد النص الأصلي.")),
        p("سطر الضغط يُقرأ من الداخل إلى الخارج: نص، ثم بايتات بـ `encode`، ثم بايتات مضغوطة، ثم بايتات آمنة بـ `b64encode`، ثم نص بـ `decode`. الخطوة الأخيرة موجودة لأن عقد `write` يستقبل `str`."),
        code("كل غلاف يعكس عمله هو", '''\
file = FileDataSource()
source = EncryptionDecorator(CompressionDecorator(file))
source.write("Name,Salary\\nLina,100000\\n")
print("Lina" in file.read())
print(source.read() == "Name,Salary\\nLina,100000\\n")
''', prelude="source", source="decorator.py، صفحة 5", note="المخزن لا يحوي النص المقروء، والقراءة عبر السلسلة نفسها تعيده كاملاً."),
        erratum("غلاف التشفير يفشل مع النص العربي", "5",
                "الكتابة تعكس **البايتات**، والقراءة تفك UTF-8 قبل إعادة عكسها. الحرف الإنجليزي بايت واحد فلا يظهر الخلل، والحرف العربي بايتان فيفشل الفك. اختبارات المحاضرة كلها بالإنجليزية فلم تكشفه.",
                '''\
source = EncryptionDecorator(FileDataSource())
source.write("لينا")
print(source.read())''',
                '''\
class FixedEncryption(EncryptionDecorator):
    def read(self):
        return base64.b64decode(self._wrapped.read())[::-1].decode("utf-8")

source = FixedEncryption(FileDataSource())
source.write("لينا")
print(source.read())''',
                "أعد عكس البايتات أولاً ثم فك الترميز. وهذا يفسر نقطة التحقق 2: السلسلة المعكوسة `Compression(Encryption(...))` تنجح حتى مع العربية، لأن ما يصل إلى التشفير نص base64 لاتيني. نجاح ترتيب وفشل آخر حسب المدخلات هو ما تقصده المحاضرة بـ «يعمل أحياناً ويفشل أحياناً».", prelude="source"),
        whatif("ماذا لو كسرنا العقد النصي؟",
               ("مررنا بايتات بدل نص", '''\
class Raw(DataSourceDecorator):
    def write(self, data):
        return super().write(zlib.compress(data.encode("utf-8")))

try:
    Raw(CompressionDecorator(FileDataSource())).write("Lina")
except AttributeError as error:
    print(error)''', "الغلاف الداخلي ينتظر نصاً. هذا سبب base64 في كود المحاضرة.", "source")),
        callout("trap", "base64 **ترميز** لا تشفير: لا يوجد مفتاح، وأي شخص يفكه. الغلاف هنا يوضح النمط فقط، ولا يُستخدم في الإنتاج (سؤال الأتمتة 84)."),
        check("كتبنا بالسلسلة `A(B(file))` وقرأنا بـ `B(A(file))`. هل يعود النص؟", ["دائماً", "لا يمكن الاعتماد على ذلك"], 1,
              ["فقط إذا كانت العمليتان قابلتين للتبديل.", "صحيح. اقرأ بالسلسلة نفسها التي كتبت بها."]),
        practice("l6-out-06", "l6-out-07", "l6-wr-05", "l6-wr-08", "l6-bug-07", "l6-bug-11", "mcq-73", "mcq-74", "mcq-75", "mcq-76", "mcq-77", "mcq-78", "mcq-84"),
    ),
    section(
        "review", "ورقة المراجعة: Decorator", 6, ["composition", "delegation", "order", "behavior", "data-source"],
        "أن تراجع الفخاخ والتعريفات قبل الامتحان.",
        table(["إذا رأيت", "تذكّر"],
              ["`super().send(...) + [...]`", "الأساس أولاً، والخارجي أخيراً"],
              ["غلاف يعيد `[]`", "يوقف ما بداخله فقط"],
              ["`return` ثم سطر آخر", "السطر لا يُنفَّذ"],
              ["`self.send` داخل `send`", "`RecursionError`"],
              ["`append` على نتيجة الداخل", "تعديل قائمة قد يملكها غيرك"],
              ["كتابة بخطوتين", "القراءة بعكس الخطوتين بترتيب معكوس"],
              ["`len(audit.log)`", "عدد النداءات، لا الأسطر"]),
        h("متى يكون Decorator خياراً سيئاً؟"),
        p("هذه إجابة مقترحة منا لـ «مهمة 5»، وليست من نص المحاضرة:"),
        table(["العلامة", "البديل"],
              ["الغلاف يحتاج دوال ليست في العقد", "نمط آخر يغيّر الواجهة عمداً، أو صنف مستقل"],
              ["كل المستخدمين يضعون الأغلفة نفسها دائماً", "ضع السلوك في الأساس"],
              ["النتيجة خاطئة إلا بترتيب واحد", "صنف واحد يجمع الخطوات بترتيبها الصحيح"]),
        h("تعريفات بجملة واحدة"),
        table(["المصطلح", "الجملة"],
              ["Decorator", "غلاف بالعقد نفسه يضيف مسؤولية ثم يفوّض إلى الداخل"],
              ["التفويض", "استدعاء الدالة نفسها على الكائن المغلّف"],
              ["round-trip", "كتابة ثم قراءة تعيدان النص الأصلي حرفياً"],
              ["أثر جانبي", "تغيير يحدث غير القيمة المعادة، مثل التسجيل"]),
        h("قبل أن تسلّم الورقة"),
        bullets("في أسئلة الخرج: اكتب السلسلة كطبقات بعضها داخل بعض، ثم انزل واصعد.", "في أسئلة الكتابة: `super().__init__(wrapped)` ثم `return super().send(...)`.", "في أسئلة المقارنة مع Proxy: Decorator يضيف، و Proxy يتحكم."),
        check("ما الجملة الصحيحة؟", ["Decorator يغيّر واجهة الأساس", "عكس ترتيب القنوات يغيّر العدد", "كل غلاف بيانات يعكس عمله هو فقط"], 2,
              ["يحافظ عليها.", "يغيّر الترتيب فقط.", "صحيح."]),
    ),
]
