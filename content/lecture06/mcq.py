"""أسئلة الأتمتة 69-84 — منقولة حرفياً من بنك الدكتور (الصفحات 13-16، والمفتاح صفحة 23 و 24)."""

MCQ = [
    dict(
        id="mcq-69", number=69, page=13, topics=["order"],
        text="`ConsoleNotifier.send` يعيد قائمة بسطر واحد، وكل غلاف قناة يضيف سطره إلى نتيجة الداخل. ما ناتج `len(...)`؟",
        code='''\
n = SMSDecorator(EmailDecorator(ConsoleNotifier()))
print(len(n.send("Order", "ok")))''',
        options=["`1`", "`2`", "`4`", "`3`"],
        answer=3,
        key_reason="`ConsoleNotifier` يعيد سطراً، وكل من Email و SMS يضيف سطراً، فالناتج 3 أسطر.",
        explain="عدد الأسطر = الأساس (1) + عدد أغلفة القنوات (2). لا تنسَ سطر الأساس، فهو أشهر خطأ في العد.",
        why_not=["هذا الأساس وحده.", "هذا عدد الأغلفة دون الأساس.", "لا يوجد غلاف رابع.", None],
        verify=dict(prelude="notifier", code='''\
n = SMSDecorator(EmailDecorator(ConsoleNotifier()))
print(len(n.send("Order", "ok")))'''),
    ),
    dict(
        id="mcq-70", number=70, page=14, topics=["order"],
        text="كل غلاف قناة يضيف سطره بعد نتيجة الداخل. عكسنا `SMSDecorator(EmailDecorator(ConsoleNotifier()))` إلى `EmailDecorator(SMSDecorator(ConsoleNotifier()))`. ما الذي يتغير في النتيجة؟",
        options=["عدد الأسطر فقط", "العدد والترتيب معاً", "ترتيب الأسطر فقط", "لا شيء إطلاقاً"],
        answer=2,
        key_reason="كل غلاف يضيف سطره بعد نتيجة الداخل، فالترتيب في السلسلة يحدد ترتيب الأسطر لا مجرد وجودها؛ العدد يبقى 3.",
        explain="سطر الأساس أولاً في الحالتين. الأقرب إلى الداخل يضيف قبل الأبعد. الأولى: console ثم email ثم sms. الثانية: console ثم sms ثم email.",
        why_not=["الأغلفة نفسها موجودة، فالعدد ثابت.", "العدد لم يتغير.", None, "آخر سطرين تبادلا مكانيهما."],
        verify=dict(prelude="notifier", prints="['[console]', '[email]', '[sms]'] ['[console]', '[sms]', '[email]']", code='''\
def kinds(n):
    return [line.split()[0] for line in n.send("O", "m")]
print(kinds(SMSDecorator(EmailDecorator(ConsoleNotifier()))), kinds(EmailDecorator(SMSDecorator(ConsoleNotifier()))))'''),
    ),
    dict(
        id="mcq-71", number=71, page=14, topics=["delegation"],
        text="في نمط Decorator، ماذا يعيد `send` في الغلاف الأساسي `NotifierDecorator` قبل أن تضيف الأغلفة الفرعية أي سلوك؟",
        options=["قائمة فارغة دائماً", "`None` لأنه تفويض", "سطراً جديداً مضافاً", "نتيجة الكائن المغلف"],
        answer=3,
        key_reason="الغلاف الأساسي يفوّض فقط: `return self._wrapped.send(subject, message)`، والأغلفة الفرعية تضيف فوقه.",
        explain="الغلاف الأساسي شفاف تماماً: لو وضعته حول أي مرسل لما لاحظ أحد فرقاً. فائدته أنه يكتب التفويض مرة واحدة لكل الأبناء.",
        why_not=["يعيد ما أعاده الداخل كما هو.", "يوجد `return` صريح.", "الإضافة عمل الأبناء.", None],
        verify=dict(prelude="notifier", prints="True", code='print(NotifierDecorator(ConsoleNotifier()).send("O", "m") == ConsoleNotifier().send("O", "m"))'),
    ),
    dict(
        id="mcq-72", number=72, page=14, topics=["behavior"],
        text="`AuditDecorator` يضيف كل رسالة إلى قائمة `log` ثم يمرر النداء للداخل. ما ناتج الأسطر التالية؟",
        code='''\
a = AuditDecorator(ConsoleNotifier())
a.send("O", "m")
print(len(a.log))''',
        options=["`2`", "`1`", "`3`", "`0`"],
        answer=1,
        key_reason="`AuditDecorator` يضيف إلى `log` سطراً واحداً لكل نداء `send`، ثم يمرر النداء للداخل.",
        explain="السجل يعدّ **النداءات** لا الأسطر المعادة. لو كانت السلسلة خمس قنوات لبقي الجواب 1.",
        why_not=["لا يُسجَّل السطر المعاد.", None, "لا علاقة بعدد الأسطر.", "نُفّذ `send` مرة قبل الطباعة."],
        verify=dict(prelude="notifier", code='''\
a = AuditDecorator(ConsoleNotifier())
a.send("O", "m")
print(len(a.log))'''),
    ),
    dict(
        id="mcq-73", number=73, page=14, topics=["data-source", "order"],
        text="كل غلاف بيانات يعالج البيانات ثم يمررها إلى الغلاف الداخلي. في السلسلة `EncryptionDecorator(CompressionDecorator(FileDataSource()))`، ما ترتيب العمليات عند `write`؟",
        options=["ضغط ← تشفير ← تخزين", "تخزين ← ضغط ← تشفير", "تشفير ← ضغط ← تخزين", "تشفير ← تخزين ← ضغط"],
        answer=2,
        key_reason="الكتابة تمر من الخارج إلى الداخل: الغلاف الخارجي يشفّر ثم يمرر الناتج إلى الضغط ثم التخزين.",
        explain="اقرأ السلسلة من اليسار إلى اليمين عند الكتابة: أول اسم تقرؤه هو أول من يعمل. والأساس يعمل أخيراً دائماً.",
        why_not=["هذا ترتيب السلسلة المعكوسة.", "التخزين آخر خطوة عند الكتابة.", None, "الضغط يسبق التخزين لأنه يلفّه."],
    ),
    dict(
        id="mcq-74", number=74, page=14, topics=["data-source", "order"],
        text="في السلسلة نفسها، ما ترتيب العمليات عند `read`؟",
        options=["ضغط ← تشفير", "فك تشفير ← ضغط", "فك تشفير ← فك ضغط", "فك ضغط ← فك تشفير"],
        answer=3,
        key_reason="عند القراءة ينعكس المسار: من الداخل إلى الخارج، فيُفك الضغط أولاً ثم يُفك التشفير.",
        explain="السلسلة المقصودة هي سلسلة السؤال السابق. الغلاف الخارجي يستدعي `super().read()` أولاً، فلا يبدأ عمله إلا بعد أن ينتهي الداخل. آخر من كتب أول من يفك.",
        why_not=["القراءة تفك ولا تضغط.", "لا يوجد ضغط عند القراءة.", "هذا ترتيب السلسلة المعكوسة.", None],
        verify=dict(prelude="source", prints="decompress decrypt", code='''\
order = []
class C(CompressionDecorator):
    def read(self):
        text = super().read(); order.append("decompress"); return text
class E(EncryptionDecorator):
    def read(self):
        text = super().read(); order.append("decrypt"); return text
s = E(C(FileDataSource())); s.write("Lina"); s.read()
print(*order)'''),
    ),
    dict(
        id="mcq-75", number=75, page=14, topics=["data-source"],
        text="لماذا يجب أن يكون كل غلاف بيانات قادراً على عكس عمليته بدقة؟",
        options=["وإلا زاد عدد الأصناف أسياً", "وإلا أصبح الكائن frozen", "وإلا تغير ترتيب القنوات", "وإلا فشل اختبار round-trip"],
        answer=3,
        key_reason="اختبار round-trip يجب أن يعيد النص الأصلي حرفياً، فإن لم يعكس الغلاف عمليته بدقة فشل.",
        explain="round-trip تعني: اكتب ثم اقرأ، ويجب أن تحصل على النص نفسه حرفاً بحرف. كل غلاف مسؤول عن التراجع عما فعله هو فقط.",
        why_not=["هذه مشكلة الوراثة.", "`frozen` تخص `dataclass`.", "القنوات في مثال الإشعارات.", None],
    ),
    dict(
        id="mcq-76", number=76, page=15, topics=["data-source"],
        text="ما وظيفة السطر التالي داخل `CompressionDecorator.write`؟",
        code='payload = base64.b64encode(zlib.compress(data.encode("utf-8"))).decode("ascii")',
        options=["فك الضغط ثم فك الترميز", "تخزين البيانات في الملف", "ضغط ثم ترميز base64 لنص", "تشفير بعكس النص"],
        answer=2,
        key_reason="يضغط البايتات بـ `zlib` ثم يحولها base64 إلى نص `ascii` ليُمرَّر إلى الغلاف الداخلي.",
        explain="اقرأ التعبير من الداخل إلى الخارج: نص ← بايتات (`encode`) ← بايتات مضغوطة (`compress`) ← بايتات من أحرف آمنة (`b64encode`) ← نص (`decode`).",
        why_not=["هذا ما تفعله `read`.", "التخزين في السطر التالي عبر `super().write`.", None, "عكس النص في `EncryptionDecorator`."],
    ),
    dict(
        id="mcq-77", number=77, page=15, topics=["data-source"],
        text="في `CompressionDecorator.write` تُحوَّل البيانات إلى UTF-8 ثم تُضغط ثم تُرمَّز base64. لماذا يلزم الترميز الأخير قبل تمرير الناتج إلى الغلاف الداخلي؟",
        options=["لأن الضغط لا يعمل على UTF-8", "لأن عقد `write` يستقبل نصاً", "لأن base64 يشفر البيانات", "لأن الملف لا يقبل الضغط"],
        answer=1,
        key_reason="واجهة `DataSource` هي `write(self, data: str)`، وخرج الضغط بايتات، فيُرمَّز base64 ليصبح نصاً يمكن تمريره عبر العقد نفسه.",
        explain="احترام العقد هو ما يسمح بتكديس الأغلفة. لو مرّر الضغط بايتات لفشل الغلاف الداخلي عند `data.encode(...)`، لأن البايتات لا تملك هذه الدالة.",
        why_not=["الضغط يعمل على أي بايتات.", None, "base64 ترميز يفكه أي شخص دون مفتاح.", "السبب هو نوع البيانات في العقد."],
        verify=dict(prelude="source", prints="AttributeError", code='''\
class Raw(DataSourceDecorator):
    def write(self, data):
        return super().write(zlib.compress(data.encode("utf-8")))
try:
    Raw(CompressionDecorator(FileDataSource())).write("Lina")
except Exception as error:
    print(type(error).__name__)'''),
    ),
    dict(
        id="mcq-78", number=78, page=15, topics=["data-source", "order"],
        text="عكسنا ترتيب الضغط والتشفير ونجح round-trip. لماذا لا نعتمد على ذلك؟",
        options=["قد يعمل أحياناً ويفشل أحياناً", "لأن الترتيب لا يؤثر أبداً", "لأن base64 يمنع الفشل دائماً", "لأن الضغط يعكس التشفير"],
        answer=0,
        key_reason="المحاضرة: لو عكست الترتيب فقد يعمل أحياناً ويفشل أحياناً أخرى، وهذا أسوأ أنواع الأخطاء.",
        explain="نجاح تجربة واحدة لا يثبت صحة الترتيب لكل المدخلات. جرّب نصاً عربياً ونصاً فارغاً ونصاً طويلاً قبل أن تحكم.",
        why_not=[None, "الترتيب جزء من التصميم.", "base64 يحوّل البايتات إلى نص فقط.", "كل غلاف يعكس عمليته هو."],
        note="الجواب الرسمي صحيح كقاعدة عامة. وعند التنفيذ وجدنا العكس في التفاصيل: الترتيب **الأصلي** في كود المحاضرة هو الذي يفشل مع النص العربي، لأن `EncryptionDecorator.read` يفك UTF-8 قبل إعادة عكس البايتات. والترتيب المعكوس ينجح معه.",
        verify=dict(prelude="source", prints="lina: True True\narabic: False True", code='''\
def trip(source, text):
    try:
        source.write(text)
        return source.read() == text
    except UnicodeDecodeError:
        return False
for name, text in (("lina", "Lina"), ("arabic", "لينا")):
    print(f"{name}:", trip(EncryptionDecorator(CompressionDecorator(FileDataSource())), text), trip(CompressionDecorator(EncryptionDecorator(FileDataSource())), text))'''),
    ),
    dict(
        id="mcq-79", number=79, page=15, topics=["composition"],
        text="لماذا تفشل الوراثة في إضافة قنوات SMS و Slack وتسجيل التدقيق بينما ينجح Decorator؟",
        options=["لأن الوراثة ديناميكية وقت التشغيل", "لأن Decorator يغير الواجهة", "لأن الوراثة غير مدعومة هنا", "كل تركيبة تصبح صنفاً مستقلاً"],
        answer=3,
        key_reason="كل تركيبة تصبح صنفاً في الوراثة فتنمو الشجرة أسياً، أما Decorator فيكدّس أغلفة رأسية قابلة للتركيب.",
        explain="ثلاث إضافات اختيارية تعطي 8 تركيبات، أي حتى 8 أصناف بالوراثة، وثلاثة أغلفة فقط مع Decorator. ولم نحسب الترتيب بعد.",
        why_not=["العكس: الوراثة ثابتة، والتركيب ديناميكي.", "Decorator يحافظ على الواجهة.", "مدعومة، لكنها تنفجر عددياً.", None],
    ),
    dict(
        id="mcq-80", number=80, page=15, topics=["delegation"],
        text="ما الشرط الذي إذا خالفه الغلاف خرج من نمط Decorator؟",
        options=["تغيير واجهة الكائن الأصلي", "الاحتفاظ بكائن داخلي", "إضافة سلوك قبل التفويض", "تكديس أكثر من غلاف"],
        answer=0,
        key_reason="يجب أن يطبق الغلاف العقد نفسه الذي يطبقه الكائن الأصلي؛ إذا غيّر الواجهة فأنت تبني نمطاً آخر.",
        explain="الخيارات الثلاثة الأخرى هي ما يفعله Decorator عادة. صياغة السؤال مقلوبة قليلاً: المطلوب المخالفة التي تخرجه من النمط.",
        why_not=[None, "هذا أساس النمط.", "مسموح قبل التفويض وبعده.", "هذه فائدته الرئيسية."],
    ),
    dict(
        id="mcq-81", number=81, page=15, topics=["composition"],
        text="لماذا يُعد اختبار يستخدم `ConsoleNotifier` وحده بلا أي غلاف مهماً بقدر اختبار تركيب الأغلفة؟",
        options=["يثبت ترتيب الأسطر في النتيجة", "يثبت أن التدقيق يسجل", "يثبت نجاح round-trip", "يثبت أن الأساس يعمل منفرداً"],
        answer=3,
        key_reason="إذا لم يعمل الأساس منفرداً فالتصميم هش؛ الغلاف ليس شرطاً لاستخدام الكائن الأساسي.",
        explain="الأغلفة اختيارية بالتعريف. إذا احتاج الأساس إلى غلاف كي يعمل، فقد وُضعت مسؤولية أساسية في غير مكانها.",
        why_not=["سطر واحد لا ترتيب فيه.", "لا يوجد غلاف تدقيق في هذا الاختبار.", "يخص مصادر البيانات.", None],
    ),
    dict(
        id="mcq-82", number=82, page=15, topics=["behavior"],
        text="أضفنا `RateLimitDecorator` يرفض الرسائل الزائدة. هل يجب أن يمرر النداء عند الرفض؟",
        options=["يمرر النداء ثم يحذف الرسالة", "نعم، دائماً يمرر النداء", "لا، يوقف السلسلة عند الرفض", "يغير الواجهة عند الرفض"],
        answer=2,
        key_reason="التحدي: الغلاف قد يوقف السلسلة، وعند الرفض لا ينبغي تمرير النداء إلى الداخل وإلا أُرسلت الرسالة.",
        explain="الإيقاف يشمل ما في **داخل** الغلاف فقط. القنوات التي تلفّه من الخارج ستضيف أسطرها رغم الرفض، لذلك ضعه في أقصى الخارج.",
        why_not=["الرسالة المرسلة لا تُسترجع.", "عندها لا معنى للحد.", None, "يعيد القيمة من النوع نفسه، مثل قائمة فارغة."],
        verify=dict(prelude="notifier", prints="[]\n['[email] O: m']", code='''\
class Block(NotifierDecorator):
    def send(self, subject, message):
        return []
print(Block(EmailDecorator(ConsoleNotifier())).send("O", "m"))
print(EmailDecorator(Block(ConsoleNotifier())).send("O", "m"))'''),
    ),
    dict(
        id="mcq-83", number=83, page=16, topics=["behavior"],
        text="في سلسلة إشعارات، غلاف تدقيق يسجّل كل رسالة في `log` ثم يمرر النداء ويعيد نتيجة الداخل دون تغيير. كيف نصف ما يضيفه؟",
        options=["قناة إرسال جديدة", "أثر جانبي لا قناة جديدة", "Protection Proxy يمنع النداء", "تغيير لواجهة المرسِل"],
        answer=1,
        key_reason="غلاف التدقيق يضيف أثراً جانبياً (تسجيلاً في `log`) ويعيد نتيجة الداخل كما هي، فلا يضيف سطراً ولا يغيّر الواجهة.",
        explain="أثر جانبي: شيء يحدث غير القيمة المعادة. من ينظر إلى ناتج `send` وحده لن يعرف أن التدقيق موجود.",
        why_not=["لا يضيف سطراً إلى النتيجة.", None, "النداء يمر دائماً.", "`send` بالتوقيع نفسه."],
    ),
    dict(
        id="mcq-84", number=84, page=16, topics=["data-source"],
        text="`EncryptionDecorator` في المثال يعكس النص ثم يرمّزه base64. لماذا لا يصلح للإنتاج؟",
        options=["لأنه يغير واجهة DataSource", "لأنه لا يدعم UTF-8", "لأنه يمنع الضغط", "ترميز لا تشفير حقيقي"],
        answer=3,
        key_reason="عكس النص ثم base64 قابل للعكس دون مفتاح، فهو مثال تعليمي لتوضيح النمط لا خوارزمية تشفير آمنة.",
        explain="التشفير يعني أن من لا يملك المفتاح لا يستطيع القراءة. هنا لا يوجد مفتاح أصلاً، فأي شخص يفك النص بسطرين.",
        why_not=["الواجهة كما هي.", "انظر التنبيه: هذا الخيار صحيح جزئياً في الكود المرافق، لكنه ليس السبب المقصود.", "يعمل مع غلاف الضغط.", None],
        note="الخيار «ب» ليس بعيداً عن الواقع: عند التنفيذ تفشل قراءة نص عربي بـ `UnicodeDecodeError` في هذا الغلاف. لكن السبب الرسمي والأعمق هو غياب التشفير الحقيقي، وإصلاح دعم العربية لا يجعله صالحاً للإنتاج.",
        verify=dict(prelude="source", prints="UnicodeDecodeError\nLina", code='''\
source = EncryptionDecorator(FileDataSource())
source.write("لينا")
try:
    source.read()
except UnicodeDecodeError as error:
    print(type(error).__name__)
stored = source.write("Lina")
print(base64.b64decode(stored)[::-1].decode())'''),
    ),
]
