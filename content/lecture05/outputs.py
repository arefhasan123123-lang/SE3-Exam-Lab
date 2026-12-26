"""استنتاج الخرج — المحاضرة 5."""

from ..helpers import step

OUTPUTS = [
    dict(
        id="l5-out-01", title="متى يعمل القرص؟", level=1, topics=["virtual-proxy"], prelude="proxy",
        code='''\
a = ImageProxy("<<a>>")
b = ImageProxy("<<b>>")
print("created")  #@created
print(b.display())  #@b1
print(b.display())  #@b2
print(a._real is None, b._real.load_count)  #@p
''',
        variants=[dict(a="one.png", b="two.png"), dict(a="logo.png", b="map.png")],
        steps=[
            step("created", "إنشاء الوكيلين لا يطبع شيئاً عن القرص.", [0]),
            step("b1", "أول عرض للثاني يحمّل الصورة. رسالة القرص تُطبع **أثناء** تنفيذ `display`، أي قبل النص الذي أعادته.", [1, 2]),
            step("b2", "الكائن الحقيقي محفوظ، فلا تحميل.", [3]),
            step("p", "الوكيل الأول لم يُستخدم قط، فلم يُنشأ له كائن حقيقي.", [4]),
        ],
        trap="وسيط `print` يُنفَّذ قبل `print` نفسها. لذلك تسبق رسائل الدالة الداخلية ناتجها.",
    ),
    dict(
        id="l5-out-02", title="وكيل متعجل ووكيل كسول", level=1, topics=["virtual-proxy"], prelude="proxy",
        code='''\
class EagerProxy:
    def __init__(self, filename):
        self._real = RealImage(filename)  #@eager

    def display(self):
        return self._real.display()

images = [EagerProxy("A"), ImageProxy("B"), ImageProxy("C")]  #@make
print("---")  #@line
for image in images[:<<n>>]:
    print(image.display())  #@show
print(sum(1 for image in images if image._real))  #@p
''',
        variants=[dict(n=2), dict(n=1)],
        prints_rules=lambda v: {"show_a": [2], "show_b": [3, 4] if v["n"] == 2 else [], "end": [5] if v["n"] == 2 else [3]},
        steps=[
            step("make eager", "المتعجل يحمّل صورته فور إنشاء القائمة، قبل أن يطلبها أحد.", [0]),
            step("line", "الخط الفاصل يأتي بعد رسالة التحميل الأولى.", [1]),
            step("show", "الصورة A محمّلة سابقاً، فتُعرض دون رسالة قرص.", "show_a"),
            step("show", "المقطع `images[:<<n>>]` يحدد من يُعرض بعدها. إن وصل الدور إلى B فهي تُحمَّل الآن ثم تُعرض.", "show_b"),
            step("p", "نعدّ من يملك كائناً حقيقياً: المتعجل دائماً، ومن عُرض من الكسالى.", "end"),
        ],
        trap="كلاهما يحمّل مرة واحدة على الأكثر. الفرق أن المتعجل يحمّل حتى ما لا يُعرض.",
    ),
    dict(
        id="l5-out-03", title="زائر ثم مدير", level=2, topics=["protection-proxy", "virtual-proxy"], prelude="proxy",
        code='''\
image = ImageProxy("<<file>>")
guard = ProtectedImageProxy(image, {"admin", "<<role>>"})

print(guard.display())  #@g1
print(image._real is None)  #@p1
print(guard.display("<<role>>"))  #@g2
print(guard.display("Admin"))  #@g3
print(guard.display("admin"), image._real.load_count)  #@g4
''',
        variants=[dict(role="editor", file="plan.png"), dict(role="teacher", file="exam.png")],
        steps=[
            step("g1", "الدور الافتراضي `guest` غير مسموح. الحارس يعيد رسالة ولا يستدعي الصورة.", [0]),
            step("p1", "الرفض حدث قبل الوصول، فلم يُحمَّل شيء.", [1]),
            step("g2", "أول وصول مسموح يحمّل الصورة ثم يعرضها.", [2, 3]),
            step("g3", "المقارنة حساسة لحالة الأحرف.", [4]),
            step("g4", "وصول ثانٍ دون تحميل، والعداد 1.", [5]),
        ],
        trap="وكيلان متداخلان: الحارس يقرر **هل**، والكسول يقرر **متى**.",
    ),
    dict(
        id="l5-out-04", title="قائمة فارغة أم لا قائمة؟", level=2, topics=["protection-proxy"], prelude="proxy",
        code='''\
hosts = ["ads.example.com", "uni.edu"]
for blocked in (None, {"uni.edu"}, set()):  #@loop
    proxy = ProxyInternet(blocked)
    print([proxy.connect(host).split()[0] for host in hosts])  #@p

shared = {"x.com"}
proxy = ProxyInternet(shared)  #@share
shared.add("uni.edu")  #@add
print(proxy.connect("uni.edu"), proxy.connect("UNI.edu"))  #@p2
''',
        steps=[
            step("loop p", "`None` تعطي القائمة الافتراضية، وفيها موقع الإعلانات.", [0]),
            step("p", "القائمة الممررة تستبدل الافتراضية بالكامل.", [1]),
            step("p", "المجموعة الفارغة قيمة خاطئة منطقياً، فتختار `or` القائمة الافتراضية. أردنا «لا تحجب شيئاً» وحصلنا على العكس.", [2]),
            step("share add p2", "الوكيل يحمل مرجع المجموعة نفسها، فالإضافة اللاحقة أثرت فيه. والمطابقة حرفية، فالأحرف الكبيرة تمر.", [3]),
        ],
        trap="`x or default` لا تفرّق بين «لم يُمرَّر» و «مُرِّر فارغاً». استخدم `if x is None`.",
    ),
    dict(
        id="l5-out-05", title="ذاكرة لا تحفظ الفشل", level=2, topics=["virtual-proxy"],
        code='''\
class Net:
    def __init__(self):
        self.calls = 0

    def connect(self, host):
        self.calls += 1  #@call
        if self.calls == <<bad>>:
            raise OSError("down")  #@down
        return f"{host}#{self.calls}"

class CachingProxy:
    def __init__(self, real):
        self.real = real
        self.cache = {}

    def connect(self, host):
        if host not in self.cache:  #@miss
            self.cache[host] = self.real.connect(host)  #@store
        return self.cache[host]

net = Net()
proxy = CachingProxy(net)
for host in ("a", "b", "a", "b"):
    try:
        print(proxy.connect(host))  #@p
    except OSError as error:
        print("error:", error)  #@err
print(net.calls, sorted(proxy.cache))  #@end
''',
        variants=[dict(bad=2), dict(bad=1)],
        prints_rules=lambda v: {"one": [0], "two": [1], "three": [2], "four": [3]},
        derive=lambda v: (dict(t1="النداء الأول ينجح ويُحفظ.", t2="النداء الثاني للشبكة يفشل. الاستثناء يخرج قبل الإسناد فلا يُحفظ شيء للمضيف `b`.", t3="`a` محفوظ، ولا نداء للشبكة. الرقم بقي 1.", t4="`b` غير محفوظ، فتُعاد المحاولة وتنجح بالنداء الثالث.")
                          if v["bad"] == 2 else
                          dict(t1="النداء الأول للشبكة يفشل، ولا يُحفظ شيء للمضيف `a`.", t2="`b` ينجح بالنداء الثاني ويُحفظ.", t3="`a` غير محفوظ، فتُعاد المحاولة وتنجح بالنداء الثالث.", t4="`b` محفوظ، ولا نداء للشبكة. الرقم بقي 2.")),
        steps=[
            step("call down miss store", "<<t1>>", "one"),
            step("miss store", "<<t2>>", "two"),
            step("miss p", "<<t3>>", "three"),
            step("miss p", "<<t4>>", "four"),
            step("end", "ثلاثة نداءات حقيقية لأربعة طلبات، والمضيفان محفوظان في النهاية.", [4]),
        ],
        trap="في `cache[k] = f()` تُنفَّذ `f()` أولاً. إذا رفعت استثناءً فلا يُكتب شيء، وهذا سلوك جيد هنا.",
    ),
    dict(
        id="l5-out-06", title="ارسم الشجرة", level=1, topics=["composite"], prelude="composite",
        code='''\
root = Folder("lab")
docs = Folder("docs")
root.add(File("run.py", <<a>>))  #@add1
root.add(docs)  #@add2
docs.add(File("plan.md", <<b>>))  #@add3
docs.add(Folder("old"))  #@add4
print(root.render())  #@render
print(root.size(), len(root.children))  #@p1
root.remove(docs)  #@rm
print(root.size(), docs.size())  #@p2
''',
        variants=[dict(a=30, b=12), dict(a=100, b=5)],
        derive=lambda v: dict(total=v["a"] + v["b"]),
        steps=[
            step("add1 add2 add3 add4 render", "الأبناء يظهرون بترتيب الإضافة، وكل مستوى يزيد مسافتين. المجلد الفارغ يظهر بسطره فقط. الملف يبدأ بـ `-` والمجلد بـ `+` وينتهي بـ `/`.", [0, 1, 2, 3, 4]),
            step("p1", "الحجم الكلي <<total>>، والمجلد الفارغ يضيف صفراً. وللجذر ابنان مباشران فقط.", [5]),
            step("rm p2", "الحذف فصل `docs` عن الجذر، والمجلد نفسه ما زال موجوداً بمحتواه.", [6]),
        ],
        trap="إضافة `docs` إلى الجذر **قبل** تعبئته لا تغيّر شيئاً، فالجذر يحمل مرجعاً والحجم يُحسب عند الطلب.",
    ),
    dict(
        id="l5-out-07", title="ملف في مجلدين", level=2, topics=["composite", "tree-safety"], prelude="composite",
        code='''\
shared = File("logo.png", 50)
a, b, root = Folder("a"), Folder("b"), Folder("root")
a.add(shared)
b.add(shared)  #@twice
b.add(File("b.txt", 5))
root.add(a)
root.add(b)
print(root.size())  #@p1

shared._size = <<n>>  #@edit
print(a.size(), b.size(), root.size())  #@p2
b.remove(shared)  #@rm
kids = b.children  #@kids
b.add(File("c.txt", 1))
print(len(kids), len(b.children), root.size())  #@p3
''',
        variants=[dict(n=10), dict(n=0)],
        steps=[
            step("twice p1", "الملف نفسه في مجلدين، والجمع يمر عليه مرتين: 50 + 50 + 5.", [0]),
            step("edit p2", "التعديل على كائن واحد يظهر في المكانين.", [1]),
            step("rm kids p3", "الحذف من `b` لا يحذفه من `a`. و `children` تعيد `tuple` أُخذت الآن، فلا ترى ما يُضاف بعدها.", [2]),
        ],
        trap="العقد لا يمنع مشاركة العقدة بين أبوين. عندها تصبح الشجرة شبكة، ويُحسب الحجم أكثر من مرة.",
    ),
    dict(
        id="l5-out-08", title="دورة لا يراها الفحص", level=3, topics=["tree-safety"], prelude="composite",
        code='''\
a, b = Folder("a"), Folder("b")

def attempt(parent, child):
    try:
        parent.add(child)
        return "added"  #@ok
    except ValueError as error:
        return str(error)  #@no

print(attempt(a, a))  #@p1
print(attempt(a, b), attempt(b, a))  #@p2
try:
    print(a.size())  #@size
except RecursionError:
    print("endless")  #@rec
b.remove(a)  #@rm
print(a.size(), b in a.children, a in b.children)  #@p3
''',
        steps=[
            step("no p1", "الإضافة الذاتية المباشرة مرفوضة برسالة.", [0]),
            step("ok p2", "الفحص `node is self` لا يرى أن `a` يحتوي `b` سابقاً، فتُقبل الإضافتان وتتكوّن دورة.", [1]),
            step("size rec", "`a` يسأل `b`، و `b` يسأل `a`. Python يوقف التكرار بـ `RecursionError`.", [2]),
            step("rm p3", "كسر الدورة يعيد كل شيء إلى طبيعته. المجموع صفر لعدم وجود ملفات.", [3]),
        ],
        trap="الفحص المباشر يغلق باباً واحداً. لمنع الدورات كلها يجب فحص أحفاد العقدة المضافة.",
    ),
    dict(
        id="l5-out-09", title="ترتيب وكيلين", level=3, topics=["protection-proxy", "proxy-or-decorator"],
        code='''\
log = []

class Real:
    def get(self, user):
        return f"data for {user}"

class LogProxy:
    def __init__(self, inner):
        self.inner = inner

    def get(self, user):
        log.append(user)  #@log
        return self.inner.get(user)

class GuardProxy:
    def __init__(self, inner):
        self.inner = inner

    def get(self, user):
        if user == "guest":
            return "denied"  #@deny
        return self.inner.get(user)

for service in (LogProxy(GuardProxy(Real())), GuardProxy(LogProxy(Real()))):  #@two
    log.clear()
    answers = [service.get("guest"), service.get("<<user>>")]  #@ask
    print(answers, log)  #@p
print(type(service.inner).__name__, hasattr(service, "log"))  #@last
''',
        variants=[dict(user="lina"), dict(user="omar")],
        steps=[
            step("two log ask p", "السجل في الخارج: كل محاولة تُسجَّل، حتى المرفوضة.", [0]),
            step("deny ask p", "الحارس في الخارج: المرفوض لا يصل إلى السجل. الإجابات نفسها، والأثر مختلف.", [1]),
            step("last", "بعد الحلقة يبقى `service` آخر تركيبة: الحارس وداخله السجل. و `log` متغير عام وليس حقلاً.", [2]),
        ],
        trap="الناتج المعاد متطابق في الترتيبين. الفرق يظهر في الآثار الجانبية، وهي ما يسأل عنه السؤال المتقدم.",
    ),
    dict(
        id="l5-out-10", title="تحديث الصورة", level=2, topics=["virtual-proxy"], prelude="proxy",
        code='''\
class FreshProxy(ImageProxy):
    total = 0

    def display(self):
        if self._real is None:
            FreshProxy.total += 1  #@tot
        return super().display()  #@sup

    def invalidate(self):
        self._real = None  #@inv

one, two = FreshProxy("a.png"), FreshProxy("a.png")
one.display()  #@d1
two.display()  #@d2
old = one._real
one.invalidate()  #@i1
one.invalidate()  #@i2
one.display()  #@d3
print(FreshProxy.total, old is one._real, one._real.load_count)  #@p
''',
        steps=[
            step("d1 tot sup", "الوكيل الأول يحمّل صورته.", [0]),
            step("d2", "الوكيل الثاني لا يشارك الأول، حتى لو كان الملف نفسه.", [1]),
            step("inv i1 i2 d3", "الإلغاء مرتين لا يختلف عن مرة. التحميل يحدث عند العرض التالي فقط.", [2]),
            step("p", "ثلاثة تحميلات في المجموع. الكائن الحقيقي جديد، وعدّاده الخاص بدأ من 1.", [3]),
        ],
        trap="`load_count` يخص كائن `RealImage` الحالي. بعد `invalidate` يبدأ كائن جديد بعداد جديد.",
    ),
    dict(
        id="l5-out-11", title="عقدة من نوع ثالث", level=3, topics=["composite"], prelude="composite",
        code='''\
class Shortcut(Node):
    def __init__(self, target):
        super().__init__("@" + target.name)  #@init
        self.target = target

    def size(self):
        return 1  #@one

    def render(self, depth=0):
        return self.target.render(depth).replace(self.target.name, self.name)  #@ren

class Zip(Folder):
    def size(self):
        return super().size() // 2  #@zip

box = Zip("box")
box.add(File("a", <<n>>))
root = Folder("root")
root.add(box)
root.add(Shortcut(box))  #@short
print(root.size())  #@p1
print(root.render())  #@p2
print([type(child).__name__ for child in root.children])  #@p3
''',
        variants=[dict(n=100), dict(n=61)],
        derive=lambda v: dict(half=v["n"] // 2, total=v["n"] // 2 + 1),
        steps=[
            step("zip one p1", "الجذر يجمع دون أن يسأل عن الأنواع: المضغوط يعيد نصف محتواه (<<half>>)، والاختصار يعيد 1. المجموع <<total>>.", [0]),
            step("init ren short p2", "الاختصار يرسم هدفه كاملاً بالعمق نفسه، ثم يستبدل الاسم `box` بـ `@box`. أبناء الهدف يظهرون مرة ثانية.", [1, 2, 3, 4, 5]),
            step("p3", "ترتيب الإضافة، وأسماء الأصناف الفعلية.", [6]),
        ],
        trap="أنواع جديدة دخلت الشجرة دون تعديل `Folder`. هذه قوة العقد الموحد، وانتبه إلى أن كل نوع يحسب بطريقته.",
    ),
]
