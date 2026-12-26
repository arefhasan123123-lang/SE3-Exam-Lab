"""أسئلة الأتمتة 53-68 — منقولة حرفياً من بنك الدكتور (الصفحات 11-13، والمفتاح صفحة 22 و 23)."""

MCQ = [
    dict(
        id="mcq-53", number=53, page=11, topics=["virtual-proxy"],
        text="`ImageProxy` وكيل افتراضي (Virtual Proxy) لصورة على القرص. أنشأنا `ImageProxy(\"cover.png\")` ثم نادينا `display()` ثلاث مرات. كم مرة تُحمَّل الصورة من القرص؟",
        options=["مرة واحدة", "أربع مرات", "لا تُحمَّل من القرص أبداً", "ثلاث مرات"],
        answer=0,
        key_reason="Virtual Proxy يؤجل التحميل حتى أول `display`، ثم يعيد استخدام الكائن الحقيقي، لذلك `real loads: 1`.",
        explain="إنشاء الوكيل لا يحمّل شيئاً. أول `display` تجد `_real` فارغة فتنشئ الصورة، والندائان التاليان يجدانها جاهزة.",
        why_not=[None, "هذا لو حمّل الوكيل عند الإنشاء ومع كل نداء.", "أول `display` تحتاج الصورة الحقيقية.", "هذا لو لم يحفظ الوكيل الكائن."],
        verify=dict(prelude="proxy", prints="[disk] loading cover.png\n1", code='''\
image = ImageProxy("cover.png")
for _ in range(3):
    image.display()
print(image._real.load_count)'''),
    ),
    dict(
        id="mcq-54", number=54, page=11, topics=["virtual-proxy"],
        text="`RealImage` تحمّل الصورة من القرص في مُنشئها. لو أنشأ `ImageProxy` كائن `RealImage` في مُنشئه مباشرة، ثم نادينا `display()` مرتين، كم تحميلاً يحدث؟",
        options=["صفر، لا تُحمَّل", "مرة واحدة عند الإنشاء", "ثلاث مرات مع الإنشاء", "مرتان، مرة لكل نداء"],
        answer=1,
        key_reason="`RealImage.__init__` يستدعي `_load()`، فالتحميل يحدث مرة عند إنشاء الغلاف، والنداءات اللاحقة تعيد استخدام النسخة المحمّلة.",
        explain="عدد التحميلات بقي واحداً، والذي ضاع هو **التأجيل**: الصورة تُحمَّل حتى لو لم يعرضها أحد. هذا هو الضرر الحقيقي.",
        why_not=["المُنشئ يحمّل فوراً.", None, "النداءات لا تنشئ كائناً جديداً.", "`display` لا تحمّل، بل تعرض فقط."],
        note="نص المحاضرة (صفحة 4) يقول إن الصورة ستُحمَّل **مرتين** في هذه الحالة. التنفيذ الفعلي يعطي تحميلاً واحداً، وهو ما يعتمده مفتاح البنك. أجب: مرة واحدة.",
        verify=dict(prelude="proxy", prints="[disk] loading cover.png\n1", code='''\
class EagerProxy:
    def __init__(self, filename):
        self._real = RealImage(filename)

    def display(self):
        return self._real.display()

image = EagerProxy("cover.png")
image.display(); image.display()
print(image._real.load_count)'''),
    ),
    dict(
        id="mcq-55", number=55, page=11, topics=["protection-proxy"],
        text="وكيل حماية يعيد `access denied: <host>` للمضيف المحظور، ويمرر غيره إلى الإنترنت الحقيقي الذي يعيد `connected to <host>`. ما ناتج السطرين التاليين؟",
        code='''\
proxy = ProxyInternet(blocked={"ads.example.com"})
print(proxy.connect("ads.example.com"))''',
        options=["`connected to ads.example.com`", "`PermissionError`", "`None` دون رسالة", "`access denied: ads.example.com`"],
        answer=3,
        key_reason="`ads.example.com` ضمن القائمة المحظورة الافتراضية، فيعيد وكيل الحماية رسالة الرفض دون تمرير النداء.",
        explain="الرفض هنا **نص يُعاد** وليس استثناءً. والنداء لا يصل إلى `RealInternet` إطلاقاً.",
        why_not=["المضيف في القائمة، فلا يُمرَّر.", "الكود يعيد نصاً ولا يرفع شيئاً.", "يوجد `return` في المسارين.", None],
        note="التعليل الرسمي يذكر القائمة «الافتراضية»، بينما السؤال يمرر القائمة صراحة. المضيف موجود في الاثنتين، فالجواب لا يتغير.",
        verify=dict(prelude="proxy", code='''\
proxy = ProxyInternet(blocked={"ads.example.com"})
print(proxy.connect("ads.example.com"))'''),
    ),
    dict(
        id="mcq-56", number=56, page=11, topics=["protection-proxy"],
        text="وكيل حماية يعيد `access denied: <host>` للمضيف المحظور، ويمرر غيره إلى الإنترنت الحقيقي الذي يعيد `connected to <host>`. ما ناتج السطرين التاليين؟",
        code='''\
proxy = ProxyInternet(blocked={"ads.example.com"})
print(proxy.connect("university.edu"))''',
        options=["`university.edu` فقط", "`KeyError` للمضيف", "`connected to university.edu`", "`access denied: university.edu`"],
        answer=2,
        key_reason="الموقع غير محظور، فيمرر الوكيل النداء إلى `self._real.connect(host)`.",
        explain="الوكيل لا يضيف شيئاً إلى الناتج في المسار المسموح. يعيد ما أعاده الكائن الحقيقي كما هو.",
        why_not=["النص كاملاً يأتي من `RealInternet.connect`.", "الفحص `in` على مجموعة لا يرفع استثناءً.", None, "المضيف ليس في القائمة."],
        verify=dict(prelude="proxy", code='''\
proxy = ProxyInternet(blocked={"ads.example.com"})
print(proxy.connect("university.edu"))'''),
    ),
    dict(
        id="mcq-57", number=57, page=11, topics=["protection-proxy"],
        text="`ProxyInternet` يستخدم قائمة حجب افتراضية فيها ads.example.com فقط عندما لا نمرر قائمة. مررنا قائمة فيها university.edu فقط. ما نتيجة `connect(\"ads.example.com\")`؟",
        options=["تُدمج مع القائمة الافتراضية", "`access denied: ads.example.com`", "`connected to ads.example.com`", "`PermissionError`"],
        answer=2,
        key_reason="القائمة الافتراضية تُستخدم فقط عند عدم تمرير قائمة؛ القائمة الممررة تستبدلها، و `ads.example.com` ليس فيها فيُمرَّر النداء إلى `RealInternet`.",
        explain="`blocked or {...}` تختار أحد الطرفين ولا تجمعهما. القائمة الممررة غير فارغة فهي المستخدمة وحدها.",
        why_not=["`or` لا تدمج. الدمج يحتاج `|`.", "هذا لو استُخدمت القائمة الافتراضية.", None, "الوكيل لا يرفع استثناءات."],
        verify=dict(prelude="proxy", code='print(ProxyInternet({"university.edu"}).connect("ads.example.com"))'),
    ),
    dict(
        id="mcq-58", number=58, page=12, topics=["protection-proxy"],
        text="لماذا لا يُعد Protection Proxy بديلاً عن التحقق داخل الخدمة نفسها إذا كان الأمان مهماً؟",
        options=["لأنه يحمل الكائن بشكل مؤجل", "لأنه لا يستطيع حجب المواقع", "لأن التحقق يلزم في الخادم أيضاً", "لأنه يغير واجهة الكائن الأصلي"],
        answer=2,
        key_reason="المحاضرة: الوكيل عند حدود العميل يسهّل التجربة لكنه ليس جدار حماية، فالتحقق يجب أن يكون في الخادم أيضاً.",
        explain="من يملك العميل يستطيع تجاوز الوكيل واستدعاء الخدمة مباشرة. الوكيل يعطي رسالة سريعة، والخادم يمنع فعلاً.",
        why_not=["هذا وصف Virtual Proxy ولا يخص الأمان.", "يستطيع، وهذا ما يفعله `ProxyInternet`.", None, "الوكيل يحافظ على الواجهة."],
    ),
    dict(
        id="mcq-59", number=59, page=12, topics=["proxy-or-decorator"],
        text="ما الفرق الحاسم بين Proxy و Decorator؟",
        options=["إضافة مسؤولية / التحكم في الوصول", "تغيير الواجهة / الحفاظ عليها", "التحكم في الوصول / إضافة مسؤولية", "بناء شجرة / نسخ كائن"],
        answer=2,
        key_reason="كلاهما غلاف بنفس الواجهة، لكن Proxy يتحكم في الوصول (تحميل، صلاحية، شبكة) بينما Decorator يضيف مسؤولية.",
        explain="البنية متطابقة تقريباً، والدافع مختلف. اسأل: هل يقرر الغلاف **هل ومتى** يصل النداء؟ أم يضيف شيئاً إلى نتيجة النداء؟",
        why_not=["الوصفان صحيحان بترتيب معكوس.", "كلاهما يحافظ على الواجهة.", None, "هذا وصف Composite و Prototype."],
    ),
    dict(
        id="mcq-60", number=60, page=12, topics=["composite"],
        text="المجلد `project` يحوي مجلدين: `src` (ملفان حجماهما 1200 و 800) و `docs` (ملف حجمه 400). ما ناتج `project.size()`؟",
        code='''\
def size(self) -> int:
    return sum(child.size() for child in self._children)''',
        options=["`2000`", "`2403`", "`2400`", "`1200`"],
        answer=2,
        key_reason="حجم المجلد مجموع أحجام أبنائه بشكل متكرر: `size(src) + size(docs) = 2000 + 400 = 2400`.",
        explain="المجلد نفسه لا يضيف شيئاً إلى الحجم. الخيار 2403 يفترض أن كل مجلد يُحسب بايتاً واحداً.",
        why_not=["هذا حجم `src` وحده.", "المجلدات لا حجم لها في هذا التصميم.", None, "هذا أكبر ملف فقط."],
        verify=dict(prelude="composite", code='''\
project, src, docs = Folder("project"), Folder("src"), Folder("docs")
src.add(File("app.py", 1200)); src.add(File("models.py", 800))
docs.add(File("README.md", 400))
project.add(src); project.add(docs)
print(project.size())'''),
    ),
    dict(
        id="mcq-61", number=61, page=12, topics=["tree-safety"],
        text="في Composite تجمع `size()` أحجام الأبناء بشكل متكرر. لماذا يجب أن يرفض `Folder.add` إضافة المجلد إلى نفسه؟",
        options=["لأن الملفات لا تقبل أبناء", "لتسريع حساب الحجم", "لأن العقد يمنع `add`", "لمنع دوران لا نهائي"],
        answer=3,
        key_reason="المجلد الذي يحتوي نفسه يجعل `size()` و `render()` تستدعيان نفسيهما بلا نهاية، لذلك يرفض `add` هذا الربط برفع `ValueError`.",
        explain="في Python لا يستمر الدوران إلى الأبد، بل يتوقف بـ `RecursionError`. وانتبه: فحص المحاضرة يمنع الإضافة **المباشرة** فقط، والدورة غير المباشرة (أ داخل ب، و ب داخل أ) تمر.",
        why_not=["السؤال عن إضافة مجلد إلى مجلد.", "الرفض للصحة لا للسرعة.", "`add` جزء أساسي من `Folder`.", None],
        verify=dict(prelude="composite", prints="ValueError", code='''\
folder = Folder("a")
try:
    folder.add(folder)
except ValueError as error:
    print(type(error).__name__)'''),
    ),
    dict(
        id="mcq-62", number=62, page=12, topics=["composite"],
        text="لماذا يستطيع `Folder.size()` جمع `child.size()` دون أن يسأل إن كان الطفل ملفاً أم مجلداً؟",
        options=["لأن Folder يخزن الأحجام مسبقاً", "لأن العقد Node مشترك بينهما", "لأن الوكيل يحسب الحجم بدلاً منه", "لأن الملفات لا تملك دالة size"],
        answer=1,
        key_reason="Composite يعرّف عقداً مشتركاً (`Node`) يطبقه `File` و `Folder`، فالعمليات نفسها تعمل على الاثنين.",
        explain="كل عقدة تعرف كيف تحسب حجمها. الملف يعيد رقمه، والمجلد يجمع. تعدد الأشكال يختار الدالة المناسبة دون `isinstance`.",
        why_not=["الحجم يُحسب عند كل نداء.", None, "لا يوجد وكيل في هذا الكود.", "تملكها، وهي تنفيذ الورقة للعقد."],
    ),
    dict(
        id="mcq-63", number=63, page=12, topics=["composite"],
        text="ما وظيفة المعامل `depth` في الدالة `render` التالية في شجرة Composite؟",
        code='''\
print("  " * depth + self.name)
for child in self._children:
    child.render(depth + 1)''',
        options=["تحديد حجم المجلد بالبايت", "تحديد عدد الملفات المطبوعة", "تحديد عمق البحث الأقصى", "تحديد عدد المسافات البادئة"],
        answer=3,
        key_reason="كل مستوى يضيف مسافتين، والأبناء يُستدعون بـ `depth + 1` لرسم الشجرة بمسافات بصرية.",
        explain="الجذر يبدأ من صفر، وكل نزول يزيد واحداً. لا يوجد حد أقصى، فالشجرة تُرسم كاملة مهما كان عمقها.",
        why_not=["الحجم تحسبه `size`.", "كل الأبناء يُطبعون.", "لا يوجد شرط توقف يعتمد على `depth`.", None],
        note="كود المحاضرة لا يطبع داخل `render`، بل يعيد نصاً كاملاً تفصله أسطر جديدة. وظيفة `depth` واحدة في الصيغتين.",
    ),
    dict(
        id="mcq-64", number=64, page=13, topics=["virtual-proxy"],
        text="اختبار للوكيل الافتراضي يفحص عداداً داخلياً `load_count` بدل الاكتفاء بالنص المطبوع. لماذا يفحص حالة داخلية؟",
        options=["لأن النص المطبوع غير موجود", "لأن الوكيل يغير الواجهة", "لأنها جزء من وعد نمط Proxy", "لأن التحميل يتم في الخادم"],
        answer=2,
        key_reason="درس التصميم: الاختبار يفحص حالة داخلية لأنها جزء من وعد Proxy، فهو يوثق قراراً تصميمياً لا مجرد مخرجات.",
        explain="النص المعاد من `display` واحد سواء حُمّلت الصورة مرة أو مئة مرة. وعد النمط هو «مرة واحدة وعند الحاجة»، ولا يُرى إلا في العداد.",
        why_not=["النص موجود، لكنه لا يكشف عدد التحميلات.", "الوكيل يحافظ على الواجهة.", None, "التحميل محلي في المثال."],
    ),
    dict(
        id="mcq-65", number=65, page=13, topics=["proxy-or-decorator"],
        text="إذا غيّر غلافٌ واجهة الكائن الذي يغلفه، فماذا يعني ذلك وفق المحاضرة؟",
        options=["أصبح الغلاف Virtual Proxy", "أنت خارج Proxy و Decorator", "أصبح الغلاف Protection Proxy", "أصبح الغلاف Composite"],
        answer=1,
        key_reason="Proxy و Decorator يحافظان على الواجهة؛ إذا تغيرت الواجهة نفسها فأنت خارج هذين النمطين.",
        explain="بقاء الواجهة هو ما يسمح للعميل بأن يستقبل الغلاف مكان الأصل دون أن يعلم. إذا تغيرت فعلى العميل أن يتغير. النمط الذي يغيّر الواجهة عمداً اسمه Adapter.",
        why_not=["يحافظ على الواجهة ويؤجل التحميل.", None, "يحافظ على الواجهة ويفحص الصلاحية.", "Composite عن الشجرة لا عن تغيير الواجهة."],
        note="المقارنة مع Adapter إضافة منا للتوضيح، ولم ترد في المحاضرة.",
    ),
    dict(
        id="mcq-66", number=66, page=13, topics=["tree-safety"],
        text="ما الخطر في العقد الموحد عندما نستدعي `add` على ملف؟",
        options=["يتحول الملف إلى مجلد", "يُحذف الملف تلقائياً", "قد يرمي استثناء أو يتجاهل", "يتغير حجم الملف تلقائياً"],
        answer=2,
        key_reason="فخاخ Composite: العقد الموحد قد يجعل استدعاء `add` على ملف سهلاً، وبعض التنفيذات ترمي استثناء وبعضها يتجاهل، فيجب اختيار سلوك موثق.",
        explain="في كود المحاضرة لا توجد `add` في `File` أصلاً، فالاستدعاء يرفع `AttributeError`. السؤال يتحدث عن التصميم الذي يضع `add` في `Node`.",
        why_not=["نوع الكائن لا يتغير.", "لا يوجد حذف تلقائي.", None, "الحجم ثابت منذ الإنشاء."],
        verify=dict(prelude="composite", prints="AttributeError", code='''\
try:
    File("a", 1).add(File("b", 1))
except Exception as error:
    print(type(error).__name__)'''),
    ),
    dict(
        id="mcq-67", number=67, page=13, topics=["virtual-proxy"],
        text="في الوكيل الافتراضي `ImageProxy` أضفنا `invalidate()` تعيد مرجع الكائن الحقيقي إلى `None`، ثم نادينا `display()`. ماذا يحدث؟",
        options=["لا يتغير عدد مرات التحميل من القرص", "يُرفع خطأ لأن الكائن محرر", "يُحمَّل الكائن مرتين مباشرة", "يُعاد التحميل عند display التالية"],
        answer=3,
        key_reason="بعد تحرير الكائن يعود `_real` إلى `None`، فأول `display` تالية تعيد إنشاء `RealImage` وتحمّله من جديد.",
        explain="`invalidate` نفسها لا تحمّل شيئاً، بل تعيد الوكيل إلى حالته الأولى. تحتاجها عندما يتغير الملف على القرص أو تريد تحرير الذاكرة.",
        why_not=["التحميل يتكرر فعلاً.", "الشرط `if self._real is None` يعالج الحالة.", "مرة واحدة عند النداء التالي.", None],
        verify=dict(prelude="proxy", prints="[disk] loading a.png\n[disk] loading a.png", code='''\
class P(ImageProxy):
    def invalidate(self):
        self._real = None
image = P("a.png")
image.display(); image.display(); image.invalidate(); image.display()'''),
    ),
    dict(
        id="mcq-68", number=68, page=13, topics=["virtual-proxy", "proxy-or-decorator"],
        text="نريد تخزين نتيجة `connect(host)` وإعادتها دون استدعاء الشبكة مرة أخرى. أي نوع من التحكم يناسب الغلاف؟",
        options=["تخزين مؤقت داخل Proxy", "تغيير واجهة RealInternet", "إضافة قناة عبر Decorator", "بناء شجرة Composite"],
        answer=0,
        key_reason="Proxy يتحكم في الوصول ويشمل التحميل المؤجل والتخزين المؤقت والصلاحيات، مع الحفاظ على العقد `connect(host)`. والتحدي يطلب `CachingProxy`.",
        explain="الغلاف يقرر هل يصل النداء إلى الشبكة أم تكفي النتيجة المحفوظة. هذا تحكم في الوصول، والواجهة لم تتغير.",
        why_not=[None, "العميل يجب ألا يلاحظ أي تغيير.", "لا نضيف مسؤولية إلى النتيجة، بل نمنع نداءً زائداً.", "لا يوجد جزء وكل هنا."],
    ),
]
