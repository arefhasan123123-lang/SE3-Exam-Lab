"""الشرح التفاعلي للمحاضرة 5."""

from ..helpers import analogy, bullets, callout, check, code, erratum, h, p, practice, section, table, trace, whatif

STUDY = [
    section(
        "wrappers", "لماذا نغلّف كائناً؟", 6, ["proxy-or-decorator"],
        "أن تحدد دافع الغلاف من جملة واحدة: تحكم، أم إضافة، أم شجرة.",
        analogy("سكرتيرة المدير", "تتصل بمكتب المدير فترد السكرتيرة بالرقم نفسه. قد تقول «المدير مشغول»، أو تجيب من ملاحظاتها، أو تحوّلك إليه. أنت تطلب بالطريقة نفسها، وهي تقرر هل ومتى يصل طلبك.",
                ["الرقم نفسه", "الواجهة نفسها"], ["السكرتيرة", "Proxy"], ["المدير", "الكائن الحقيقي"], ["قرار التحويل", "التحكم في الوصول"]),
        p("الغلاف كائن يحمل كائناً آخر ويقدّم الواجهة نفسها. لأن الواجهة لم تتغير، يستطيع العميل أن يستقبل الغلاف مكان الأصل دون أن يعلم."),
        table(["النمط", "الدافع", "السؤال الكاشف"],
              ["Proxy", "التحكم في الوصول: تحميل، صلاحية، شبكة، ذاكرة مؤقتة", "هل يقرر الغلاف هل ومتى يمر النداء؟"],
              ["Decorator", "إضافة مسؤولية: قناة إشعار، ضغط", "هل يمر النداء دائماً ويُضاف إليه شيء؟"],
              ["Composite", "معاملة الجزء والكل بالطريقة نفسها", "هل يحمل الكائن **عدة** كائنات من نوعه؟"]),
        code("الواجهة نفسها هي الشرط", '''\
def show(image):                       # العميل لا يعرف مع من يتكلم
    return image.display()

print(show(RealImage("a.png")))
print(show(ImageProxy("b.png")))
''', prelude="proxy", note="لو احتاج العميل إلى `if` ليعرف نوع الصورة، لفقد الغلاف فائدته."),
        whatif("ماذا لو غيّر الغلاف الواجهة؟",
               ("سمّى الدالة `show` بدل `display`", '''\
class Wrapper:
    def __init__(self, image):
        self.image = image
    def show(self):
        return self.image.display()

try:
    Wrapper(ImageProxy("a.png")).display()
except AttributeError as error:
    print(error)''', "العميل القديم تعطل. تغيير الواجهة يخرجك من Proxy و Decorator معاً (سؤال الأتمتة 65).", "proxy")),
        check("غلاف يعيد النتيجة المحفوظة بدل استدعاء الشبكة. ما هو؟", ["Decorator", "Proxy", "Composite"], 1,
              ["لا يضيف شيئاً إلى النتيجة.", "صحيح. يتحكم في وصول النداء إلى الشبكة.", "لا توجد شجرة."]),
        practice("mcq-59", "mcq-65"),
    ),
    section(
        "virtual-proxy", "Virtual Proxy: لا تحمّل قبل الحاجة", 11, ["virtual-proxy"],
        "أن تعدّ مرات التحميل وتحدد موقع رسالة القرص بين الأسطر.",
        analogy("قائمة طعام بصور", "القائمة تعرض اسم الطبق. المطبخ لا يبدأ الطهي حتى تطلب. وإذا طلب جارك الطبق نفسه من القدر الموجود، فلا يُطهى من جديد.",
                ["اسم الطبق", "`ImageProxy(\"cover.png\")`"], ["الطلب الأول", "أول `display()`"], ["القدر الموجود", "`self._real`"]),
        trace("من الإنشاء إلى العرض الثاني", '''\
class Real:
    def __init__(self, name):
        print("loading", name)  #@load
        self.name = name

    def display(self):
        return "show " + self.name

class Proxy:
    def __init__(self, name):
        self.name = name
        self._real = None  #@none

    def display(self):
        if self._real is None:  #@chk
            self._real = Real(self.name)  #@make
        return self._real.display()  #@pass

image = Proxy("cover")  #@new
print("ready")  #@ready
print(image.display())  #@d1
print(image.display())  #@d2
''',
              ("none", 1, ["self.name"], "الوكيل يحفظ الاسم فقط. لا قرص ولا كائن حقيقي."),
              ("ready", 1, ["image._real"], "طُبعت `ready` قبل أي تحميل."),
              ("chk", 1, ["self._real"], "أول طلب: لا يوجد كائن حقيقي."),
              ("load", 1, ["name"], "المُنشئ الحقيقي يعمل الآن، فتُطبع رسالة التحميل **قبل** نتيجة العرض."),
              ("pass", 1, ["type(self._real).__name__"], "الكائن محفوظ في الوكيل، والنداء يُمرَّر إليه."),
              ("chk", 2, ["self._real is None"], "الطلب الثاني: الشرط خاطئ، فيُتخطى الإنشاء.")),
        erratum("«لتحمّلت الصورة مرتين»", "4",
                "نص المحاضرة يقول إن إنشاء `RealImage` داخل `__init__` الوكيل يجعل الصورة تُحمَّل مرتين. التنفيذ يعطي تحميلاً واحداً، لأن الكائن يُنشأ مرة ويُعاد استخدامه. ومفتاح البنك (سؤال 54) يؤكد: مرة واحدة عند الإنشاء.",
                '''\
class EagerProxy:
    def __init__(self, filename):
        self._real = RealImage(filename)

    def display(self):
        return self._real.display()

image = EagerProxy("cover.png")
print("created")
image.display()
image.display()
print("real loads:", image._real.load_count)''',
                '''\
image = ImageProxy("cover.png")
print("created")
image.display()
image.display()
print("real loads:", image._real.load_count)''',
                "العدد واحد في الحالتين. الفرق في **التوقيت**: المتعجل يحمّل قبل `created`، والكسول بعدها. أجب في الامتحان: مرة واحدة، والخسارة هي التأجيل.", prelude="proxy"),
        whatif("ماذا لو غيّرنا الوكيل؟",
               ("حفظنا الكائن في متغير محلي", '''\
class Proxy:
    def __init__(self, name):
        self.name, self._real = name, None
    def display(self):
        real = self._real or RealImage(self.name)
        return real.display()

image = Proxy("a")
image.display()
image.display()''', "تحميل مع كل عرض، لأن `self._real` لم تتغير قط.", "proxy"),
               ("أضفنا `invalidate`", '''\
class Proxy(ImageProxy):
    def invalidate(self):
        self._real = None

image = Proxy("a")
image.display()
image.invalidate()
print("invalidated")
image.display()''', "التحميل الثاني يحدث عند العرض التالي، لا عند `invalidate`.", "proxy")),
        callout("why", "اختبار `test_lazy_loading_happens_once` يفحص `load_count` لأن النص المعاد لا يكشف شيئاً: `displaying cover.png` تظهر سواء حُمّلت الصورة مرة أو عشراً. وعد النمط لا يُرى إلا في الحالة الداخلية."),
        check("أنشأنا 100 وكيل وعرضنا 3 منها مرتين. كم تحميلاً؟", ["100", "6", "3"], 2,
              ["هذا عدد الوكيل المتعجل.", "العرض الثاني لا يحمّل.", "صحيح."]),
        practice("l5-out-01", "l5-out-02", "l5-out-05", "l5-out-10", "l5-wr-01", "l5-wr-02", "l5-bug-02", "l5-bug-03", "l5-bug-11", "mcq-53", "mcq-54", "mcq-64", "mcq-67", "mcq-68"),
    ),
    section(
        "protection-proxy", "Protection Proxy: هل يُسمح لك؟", 9, ["protection-proxy"],
        "أن تتتبع القائمة المستخدمة فعلاً، وتضع الفحص قبل التمرير.",
        analogy("حارس القاعة", "الحارس يحمل قائمة أسماء. من في القائمة يُمنع عند الباب ولا يدخل القاعة أصلاً. ولو سأله بعد خروجك «هل أنت ممنوع؟» لما نفع السؤال.",
                ["القائمة", "`_blocked`"], ["المنع عند الباب", "`return` قبل `self._real`"], ["القاعة", "`RealInternet`"]),
        code("مسموح وممنوع", '''\
proxy = ProxyInternet()
for host in ("university.edu", "ads.example.com", "ADS.example.com"):
    print(proxy.connect(host))
''', prelude="proxy", source="proxy.py، صفحة 5", note="الرفض نص يُعاد وليس استثناءً. والمطابقة حرفية، فالأحرف الكبيرة تتجاوز الحجب."),
        erratum("المجموعة الفارغة تعود إلى القائمة الافتراضية", "5",
                "السطر `blocked or {...}` يعامل المجموعة الفارغة كأنها لم تُمرَّر. من يكتب `ProxyInternet(set())` يريد «لا تحجب شيئاً» ويحصل على الحجب الافتراضي. الكود يعمل كما كُتب، لكن هذا السلوك مفاجئ.",
                '''\
print(ProxyInternet(set()).connect("ads.example.com"))''',
                '''\
class StrictInternet(ProxyInternet):
    def __init__(self, blocked=None):
        super().__init__()
        if blocked is not None:
            self._blocked = set(blocked)

print(StrictInternet(set()).connect("ads.example.com"))
print(StrictInternet().connect("ads.example.com"))''',
                "`is None` تفرّق بين «لم يُمرَّر» و «مُرِّر فارغاً». في الامتحان أجب حسب كود المحاضرة.", prelude="proxy", note=True),
        whatif("ماذا لو تغيّر الترتيب أو القائمة؟",
               ("مررنا قائمة أخرى", '''\
proxy = ProxyInternet({"university.edu"})
print(proxy.connect("ads.example.com"))''', "القائمة الممررة تستبدل الافتراضية ولا تُدمج معها (سؤال الأتمتة 57).", "proxy"),
               ("فحصنا بعد التنفيذ", '''\
class Safe:
    money = 100
    def take(self, n):
        self.money -= n
        return self.money

class Guard:
    def __init__(self, safe, role):
        self.safe, self.role = safe, role
    def take(self, n):
        result = self.safe.take(n)
        return result if self.role == "owner" else "denied"

safe = Safe()
print(Guard(safe, "guest").take(30), safe.money)''', "ظهر الرفض، والمال نقص. الفحص بعد التمرير لا يحمي شيئاً.")),
        callout("trap", "وكيل عند العميل يسهّل التجربة وليس جدار حماية. من يملك العميل يستطيع تجاوزه. إذا كان الأمان مهماً فالتحقق في الخادم أيضاً (سؤال الأتمتة 58)."),
        check("ما الذي يعيده `ProtectedImageProxy.display()` لزائر، وكم تحميلاً يحدث؟", ["رسالة رفض، وتحميل واحد", "رسالة رفض، ولا تحميل", "استثناء `PermissionError`"], 1,
              ["الفحص يسبق استدعاء الصورة.", "صحيح. النداء لم يصل إلى الصورة.", "الكود يعيد نصاً."]),
        practice("l5-out-03", "l5-out-04", "l5-out-09", "l5-wr-03", "l5-wr-06", "l5-wr-09", "l5-bug-01", "l5-bug-04", "l5-bug-08", "mcq-55", "mcq-56", "mcq-57", "mcq-58"),
    ),
    section(
        "composite", "Composite: الجزء والكل", 12, ["composite"],
        "أن تتتبع التكرار في `size` و `render`، وتضيف عملية جديدة في مكانها الصحيح.",
        analogy("صناديق الانتقال", "تسأل: كم وزن هذا الصندوق؟ إن كان كتاباً تقرأ وزنه. وإن كان صندوقاً فيه صناديق، تسأل كل واحد منها السؤال نفسه وتجمع. السؤال واحد مهما كان ما في يدك.",
                ["الكتاب", "`File` (ورقة)"], ["الصندوق", "`Folder` (مركّب)"], ["السؤال الواحد", "العقد `Node.size()`"]),
        trace("كيف يُجمع الحجم؟", '''\
class File:
    def __init__(self, name, n):
        self.name, self.n = name, n

    def size(self):
        return self.n  #@leaf

class Folder:
    def __init__(self, name, *children):
        self.name, self.children = name, children

    def size(self):
        total = 0  #@zero
        for child in self.children:
            total += child.size()  #@ask
        return total  #@ret

src = Folder("src", File("app", 1200), File("models", 800))
root = Folder("project", src, File("readme", 400))
print(root.size())  #@p
''',
              ("zero", 1, ["self.name"], "الجذر يبدأ من صفر."),
              ("ask", 1, ["self.name", "child.name", "type(child).__name__"], "الابن الأول مجلد. لا يسأل الجذر عن نوعه، بل يطلب حجمه."),
              ("zero", 2, ["self.name"], "دخلنا نداءً جديداً داخل `src`، وله `total` خاصة به."),
              ("leaf", 1, ["self.name", "self.n"], "الورقة تعيد رقمها، وهنا يتوقف التكرار."),
              ("ret", 1, ["self.name", "total"], "`src` جمع ملفيه وعاد بالنتيجة إلى الجذر."),
              ("ret", 2, ["self.name", "total"], "الجذر أضاف الملف الأخير.")),
        code("render يمرر العمق إلى الأبناء", '''\
root = Folder("project")
src = Folder("src")
root.add(src)
root.add(File("README.md", 400))
src.add(File("app.py", 1200))
print(root.render())
print(repr(src.render(2)))
''', prelude="composite", source="composite.py، صفحة 6", note="كل مستوى مسافتان. الجذر يبدأ من صفر، وكل نزول يستدعي `child.render(depth + 1)`."),
        whatif("ماذا لو كسرنا التكرار؟",
               ("نسينا زيادة العمق", '''\
class Flat(Folder):
    def render(self, depth=0):
        lines = ["  " * depth + self.name]
        lines += [child.render(depth) for child in self.children]
        return "\\n".join(lines)

root, sub = Flat("root"), Flat("sub")
root.add(sub)
sub.add(File("a", 1))
print(root.render())''', "كل الأسطر على حافة واحدة، وضاعت البنية.", "composite"),
               ("قرأنا `_size` بدل `size()`", '''\
class Bad(Folder):
    def size(self):
        return sum(child._size for child in self.children)

root = Bad("root")
root.add(Folder("sub"))
try:
    root.size()
except AttributeError as error:
    print(error)''', "`_size` تفصيل يخص `File`. العقد هو `size()`.", "composite"),
               ("استخدمنا `isinstance` في العميل", '''\
def total(node):
    if isinstance(node, File):
        return node._size
    if isinstance(node, Folder):
        return sum(total(child) for child in node.children)

class Link(Node):
    def size(self): return 1
    def render(self, depth=0): return self.name

print(total(Link("x")))''', "نوع جديد لم يعرفه العميل فعاد `None`. تعدد الأشكال يمنع هذا.", "composite")),
        callout("exam", "«أضف عملية إلى الشجرة» لها إجابة ثابتة الشكل: دالة مجردة في `Node`، وتنفيذ بسيط في الورقة، وتكرار مع جمع في المركّب. اكتب الثلاثة."),
        erratum("الشكل والكود يضعان `README.md` في مكانين مختلفين", "5",
                "في الشكل يقع `README.md` داخل مجلد `docs`. وفي كود التشغيل وناتجه يقع مباشرة تحت `project` ولا يوجد `docs`. المجموع 2400 في الحالتين.",
                '''\
root, src = Folder("project"), Folder("src")
src.add(File("app.py", 1200))
src.add(File("models.py", 800))
root.add(src)
root.add(File("README.md", 400))
print(root.render())
print(root.size())''',
                '''\
root, src, docs = Folder("project"), Folder("src"), Folder("docs")
src.add(File("app.py", 1200))
src.add(File("models.py", 800))
docs.add(File("README.md", 400))
root.add(src)
root.add(docs)
print(root.render())
print(root.size())''',
                "سؤال الأتمتة 60 يعتمد صيغة الشكل (`docs` فيها ملف). اقرأ البنية من السؤال ولا تعتمد على ذاكرتك.", prelude="composite", note=True),
        check("أين يُكتب جمع أحجام الأبناء؟", ["في العميل", "في `Node`", "في `Folder`"], 2,
              ["عندها يحتاج العميل إلى معرفة الأنواع.", "العقد يعلن الدالة، والورقة ليس لها أبناء.", "صحيح."]),
        practice("l5-out-06", "l5-out-07", "l5-out-11", "l5-wr-04", "l5-wr-05", "l5-wr-08", "l5-wr-10", "l5-bug-05", "l5-bug-06", "l5-bug-07", "l5-bug-10", "mcq-60", "mcq-62", "mcq-63"),
    ),
    section(
        "tree-safety", "فخاخ الشجرة", 8, ["tree-safety"],
        "أن تكتشف الدورة قبل أن تتكوّن، وتحدد سلوك العمليات التي لا معنى لها على الورقة.",
        analogy("قاموس يحيلك إلى نفسه", "تبحث عن كلمة فتجد «انظر: كلمة ب»، وتحت «ب» تجد «انظر: الأولى». لن تصل أبداً. الشجرة التي تحتوي نفسها تفعل الشيء نفسه بـ `size()`.",
                ["الإحالة", "إضافة ابن"], ["الدوران", "`RecursionError`"]),
        code("الفحص يمنع الدورة المباشرة فقط", '''\
a, b = Folder("a"), Folder("b")
try:
    a.add(a)
except ValueError as error:
    print(error)
a.add(b)
b.add(a)                               # لم يعترض أحد
try:
    a.size()
except RecursionError:
    print("RecursionError")
''', prelude="composite", note="هذا نقص حقيقي في كود المحاضرة. تمرين «شجرة بلا دورات» يطلب إغلاقه."),
        whatif("ثلاث حالات حدية",
               ("مجلد فارغ (مهمة 4)", '''\
print(Folder("empty").size(), Folder("empty").render())''', "`sum` على لا شيء تعطي صفراً، والرسم سطر واحد دون سطر فارغ بعده.", "composite"),
               ("`add` على ملف", '''\
try:
    File("a", 1).add(File("b", 1))
except AttributeError as error:
    print(error)''', "كود المحاضرة لم يضع `add` في `Node`، فالخطأ واضح. لو وُضعت في العقد لوجب توثيق سلوك الورقة: استثناء أم تجاهل.", "composite"),
               ("حذف أثناء المرور", '''\
items = ["a", "b", "c", "d"]
for item in items:
    items.remove(item)
print(items)''', "العناصر تنزاح فيُتخطى نصفها. مرّ على `self.children` لأنها `tuple` جديدة.")),
        callout("why", "`children` تعيد `tuple` وليس القائمة نفسها، فلا يستطيع أحد من الخارج أن يضيف ابناً دون المرور بـ `add` وفحصها."),
        check("أضفنا الملف نفسه إلى مجلدين تحت الجذر. كم مرة يُحسب حجمه؟", ["مرة", "مرتين", "يُرفع خطأ"], 1,
              ["لا أحد يتذكر ما حُسب سابقاً.", "صحيح. كل مجلد يسأل ابنه دون علم بالآخر.", "`add` لا تفحص ذلك."]),
        practice("l5-out-08", "l5-wr-07", "l5-bug-09", "mcq-61", "mcq-66"),
    ),
    section(
        "review", "ورقة المراجعة: Proxy و Composite", 6, ["virtual-proxy", "protection-proxy", "proxy-or-decorator", "composite", "tree-safety"],
        "أن تراجع الفخاخ والتعريفات قبل الامتحان.",
        table(["إذا رأيت", "تذكّر"],
              ["`print(proxy.display())`", "رسالة القرص تُطبع قبل النص المعاد"],
              ["`self._real = RealImage(...)` في المُنشئ", "تحميل واحد، وضاع التأجيل"],
              ["`blocked or {...}`", "المجموعة الفارغة تعطي القائمة الافتراضية"],
              ["وكيلان متداخلان", "الأثر الجانبي يعتمد على الترتيب، والناتج قد لا يتغير"],
              ["`return` داخل حلقة بحث", "يُفحص الابن الأول فقط"],
              ["`a.add(b)` ثم `b.add(a)`", "دورة غير مكتشفة"],
              ["`children`", "`tuple` جديدة، لقطة ثابتة"]),
        h("تعريفات بجملة واحدة"),
        table(["المصطلح", "الجملة"],
              ["Proxy", "غلاف بالواجهة نفسها يتحكم في الوصول إلى الكائن الحقيقي"],
              ["Virtual Proxy", "يؤجل إنشاء الكائن المكلف حتى أول استخدام"],
              ["Protection Proxy", "يفحص الصلاحية قبل تمرير النداء"],
              ["Caching Proxy", "يعيد نتيجة محفوظة بدل تكرار النداء"],
              ["Composite", "عقد واحد للورقة والمركّب، والعمليات تتكرر على الشجرة"],
              ["Leaf", "عقدة بلا أبناء، وعندها يتوقف التكرار"]),
        h("قبل أن تسلّم الورقة"),
        bullets("في أسئلة الوكيل: اكتب قيمة `_real` بعد كل سطر.", "في أسئلة الشجرة: ارسمها أولاً، ثم اجمع من الأوراق إلى الأعلى.", "في أسئلة الرفض: هل هو نص أم استثناء؟ كود المحاضرة يعيد نصاً."),
        check("ما الجملة الصحيحة؟", ["Proxy يغيّر الواجهة", "Decorator يتحكم في الوصول", "Composite يحمل عدة عقد من النوع نفسه"], 2,
              ["يحافظ عليها.", "يضيف مسؤولية.", "صحيح."]),
    ),
]
