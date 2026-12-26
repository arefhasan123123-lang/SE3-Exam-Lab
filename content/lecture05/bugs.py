"""تصحيح الأخطاء — المحاضرة 5."""

from ..helpers import t

BUGS = [
    dict(
        id="l5-bug-01", title="قوس داخل النص", category="أخطاء الصياغة", level=1, topics=["protection-proxy"], prelude="proxy",
        goal="يُحمَّل الملف، ويرفض الوكيل المدينة المحظورة برسالة تذكرها.",
        code='''\
class CityProxy:
    def __init__(self, real, blocked):
        self._real = real
        self._blocked = blocked

    def connect(self, host):
        if host in self._blocked:
            return f"blocked: {host"  #!
        return self._real.connect(host)
''',
        fix=[('{host"', '{host}"')],
        demo='print(CityProxy(RealInternet(), {"a.com"}).connect("a.com"))', shows="SyntaxError",
        explain=["قوس التعبير داخل `f\"...\"` لم يُغلق، فاعتبر Python علامة التنصيص جزءاً من التعبير.", "نص الرسالة يختلف بين إصدارات Python، والمكان واحد. ركّز على رقم السطر."],
        rubric=["تحديد السطر", "إغلاق القوس"],
        tests=[t("الرفض والمرور", 'p = CityProxy(RealInternet(), {"a.com"})\nequal((p.connect("a.com"), p.connect("b.com")), ("blocked: a.com", "connected to b.com"), "connect")')],
    ),
    dict(
        id="l5-bug-02", title="تحميل مع كل عرض", category="أخطاء منطقية", level=1, topics=["virtual-proxy"], prelude="proxy",
        goal="تُحمَّل الصورة مرة واحدة فقط مهما تكرر العرض.",
        code='''\
class ThumbProxy:
    def __init__(self, filename: str) -> None:
        self.filename = filename
        self._real = None

    def display(self) -> str:
        real = self._real  #~
        if real is None:
            real = RealImage(self.filename)  #!
        return real.display()
''',
        fix=[('''\
        real = self._real
        if real is None:
            real = RealImage(self.filename)
        return real.display()
''', '''\
        if self._real is None:
            self._real = RealImage(self.filename)
        return self._real.display()
''')],
        demo='thumb = ThumbProxy("a.png")\nthumb.display()\nthumb.display()', shows="[disk] loading a.png\n[disk] loading a.png",
        explain=["الكائن حُفظ في متغير محلي `real` ينتهي بانتهاء الدالة، و `self._real` بقيت `None`.", "النص المعاد صحيح دائماً، فلا يكشف الخطأ إلا عدد التحميلات. هذا سبب فحص `load_count` في اختبار المحاضرة."],
        rubric=["التمييز بين المحلي وحقل الكائن", "الحفظ في `self._real`", "اختبار عدد التحميلات"],
        tests=[t("تحميل واحد", 'p = ThumbProxy("a"); p.display(); first = p._real; p.display()\nassert first is not None and p._real is first, "الكائن الحقيقي لم يُحفظ بين النداءين"'), t("العرض والكسل", 'p = ThumbProxy("a")\nassert p._real is None, "التحميل يجب أن يتأجل"\nequal(p.display(), "displaying a", "display")')],
    ),
    dict(
        id="l5-bug-03", title="وكيل غير كسول", category="تطبيق نمط", level=2, topics=["virtual-proxy"], prelude="proxy",
        goal="إنشاء مئة وكيل لا يلمس القرص.",
        code='''\
class GalleryProxy:
    def __init__(self, filename: str) -> None:
        self.filename = filename
        self._real = RealImage(filename)  #!

    def display(self) -> str:
        return self._real.display()  #~
''',
        fix=[("self._real = RealImage(filename)", "self._real = None"), ("        return self._real.display()", "        if self._real is None:\n            self._real = RealImage(self.filename)\n        return self._real.display()")],
        demo='gallery = [GalleryProxy(name) for name in ("a", "b")]\nprint("nothing displayed yet")', shows="[disk] loading a",
        explain=["التحميل ما زال مرة واحدة لكل صورة، كما يؤكد سؤال الأتمتة 54. الخسارة هي التأجيل: حُمّل ما لم يُعرض.", "غلاف يمرر النداءات دون أن يتحكم بشيء ليس وكيلاً افتراضياً، بل طبقة زائدة."],
        rubric=["تسمية الخسارة: التأجيل", "نقل الإنشاء إلى `display`", "الحفاظ على التحميل الواحد"],
        tests=[t("الكسل", 'p = GalleryProxy("a")\nassert p._real is None, "الصورة حُمّلت عند إنشاء الوكيل"'), t("مرة واحدة", 'p = GalleryProxy("a")\nequal(p.display(), "displaying a", "display"); first = p._real; p.display()\nassert p._real is first')],
    ),
    dict(
        id="l5-bug-04", title="حارس يفتح ثم يسأل", category="ترتيب التعليمات", level=2, topics=["protection-proxy"], prelude="",
        goal="الدور غير المسموح لا يصل إلى الحساب إطلاقاً.",
        code='''\
class Account:
    def __init__(self) -> None:
        self.balance = 100

    def withdraw(self, amount: int) -> int:
        self.balance -= amount
        return self.balance


class GuardedAccount:
    def __init__(self, account: Account, role: str) -> None:
        self._account = account
        self._role = role

    def withdraw(self, amount: int) -> int:
        result = self._account.withdraw(amount)  #!
        if self._role != "owner":  #~
            raise PermissionError("owner only")
        return result
''',
        fix=[('''\
        result = self._account.withdraw(amount)
        if self._role != "owner":
            raise PermissionError("owner only")
        return result
''', '''\
        if self._role != "owner":
            raise PermissionError("owner only")
        return self._account.withdraw(amount)
''')],
        demo='''\
account = Account()
try:
    GuardedAccount(account, "guest").withdraw(30)
except PermissionError as error:
    print("rejected:", error)
print(account.balance)''', shows="rejected: owner only\n70",
        explain=["المستخدم رأى رسالة رفض، والمال سُحب. اختبار يفحص الاستثناء وحده ينجح ولا يكشف شيئاً.", "في وكيل الحماية: الفحص، ثم التمرير. وعند اختبار الرفض افحص أن الحالة **لم تتغير**."],
        rubric=["ملاحظة الأثر الجانبي", "نقل الفحص إلى البداية", "اختبار الرصيد بعد الرفض"],
        tests=[t("الرفض لا يغيّر الرصيد", 'a = Account()\nraises(PermissionError, GuardedAccount(a, "guest").withdraw, 30)\nequal(a.balance, 100, "الرصيد بعد الرفض")'), t("المالك", 'a = Account()\nequal((GuardedAccount(a, "owner").withdraw(30), a.balance), (70, 70), "السحب")')],
    ),
    dict(
        id="l5-bug-05", title="كل المجلدات بمحتوى واحد", category="المراجع والنسخ", level=2, topics=["composite"], prelude="composite",
        goal="لكل مجلد أبناؤه.",
        code='''\
class Drawer(Node):
    items = []  #!

    def add(self, node: Node) -> None:
        self.items.append(node)  #~

    def size(self) -> int:
        return sum(item.size() for item in self.items)

    def render(self, depth: int = 0) -> str:
        return "  " * depth + self.name
''',
        fix=[("    items = []\n", "    def __init__(self, name: str) -> None:\n        super().__init__(name)\n        self.items: list[Node] = []\n")],
        demo='a, b = Drawer("a"), Drawer("b")\na.add(File("x", 10))\nprint(a.size(), b.size())', shows="10 10",
        explain=["القائمة حقل على الصنف، و `append` تعدّلها في مكانها. كل الأدراج ترى القائمة نفسها.", "في الشجرة يصبح الأثر أسوأ: لو أضفت درجاً إلى درج لاحتوى نفسه، وتحصل على تكرار لا نهائي."],
        rubric=["تحديد حقل الصنف", "إنشاؤه في `__init__`", "عدم نسيان `super().__init__(name)`"],
        tests=[t("استقلال الأدراج", 'a, b = Drawer("a"), Drawer("b"); a.add(File("x", 10))\nequal((a.size(), b.size()), (10, 0), "size")'), t("درج داخل درج", 'a, b = Drawer("a"), Drawer("b"); a.add(File("x", 10)); b.add(a); b.add(File("y", 1))\nequal((b.size(), b.name), (11, "b"), "b")')],
    ),
    dict(
        id="l5-bug-06", title="ملف بلا اسم", category="الوراثة والتجريد", level=1, topics=["composite"], prelude="composite",
        goal="يظهر الملف داخل الشجرة باسمه.",
        code='''\
class Note(Node):
    def __init__(self, name: str, text: str) -> None:
        self.text = text  #!

    def size(self) -> int:
        return len(self.text)

    def render(self, depth: int = 0) -> str:
        return "  " * depth + f"* {self.name}"  #~
''',
        fix=[("        self.text = text\n", "        super().__init__(name)\n        self.text = text\n")],
        alternatives=['''\
class Note(Node):
    def __init__(self, name, text):
        self.name = name
        self.text = text

    def size(self):
        return len(self.text)

    def render(self, depth=0):
        return "  " * depth + f"* {self.name}"
'''],
        demo='print(Note("todo", "abc").size())\nprint(Note("todo", "abc").render())', shows="'Note' object has no attribute 'name'",
        explain=["عندما يعرّف الابن `__init__` فإن مُنشئ الأب لا يعمل تلقائياً. الاسم وصل كمعامل ولم يحفظه أحد.", "`size` تعمل، فيبدو الكائن سليماً حتى أول `render`."],
        rubric=["ربط الرسالة بالمُنشئ", "استدعاء `super().__init__`", "ملاحظة تأخر ظهور الخطأ"],
        tests=[t("داخل شجرة", 'f = Folder("f"); f.add(Note("todo", "abc"))\nequal((f.render(), f.size()), ("+ f/\\n  * todo", 3), "render و size")')],
    ),
    dict(
        id="l5-bug-07", title="المجموع يتعطل مع مجلد", category="أخطاء وقت التنفيذ", level=2, topics=["composite"], prelude="composite",
        goal="يُحسب حجم أي عقدة داخل الأرشيف، ملفاً كانت أو مجلداً.",
        code='''\
class Archive(Folder):
    def size(self) -> int:
        total = 0
        for child in self.children:
            total += child._size  #!
        return total + 10
''',
        fix=[("child._size", "child.size()")],
        demo='box = Archive("zip")\nbox.add(File("a", 5))\nprint(box.size())\nbox.add(Folder("empty"))\nprint(box.size())', shows="'Folder' object has no attribute '_size'",
        explain=["`_size` تفصيل داخلي في `File`. العقد المشترك هو `size()`، وهو ما تملكه كل عقدة.", "الكود يعمل ما دامت الشجرة من مستوى واحد، فاختبر دائماً مجلداً داخل مجلد."],
        rubric=["التمييز بين العقد والتفصيل", "استدعاء `size()`", "اختبار التداخل"],
        tests=[t("تداخل", 'inner = Folder("i"); inner.add(File("b", 7)); box = Archive("z"); box.add(File("a", 5)); box.add(inner)\nequal(box.size(), 22, "size")\nouter = Archive("o"); outer.add(box)\nequal(outer.size(), 32, "أرشيف داخل أرشيف")'), t("ملفات فقط", 'box = Archive("z"); box.add(File("a", 5))\nequal((box.size(), Archive("e").size()), (15, 10), "size")')],
    ),
    dict(
        id="l5-bug-08", title="ذاكرة تنسى الصلاحية", category="أخطاء منطقية", level=3, topics=["protection-proxy", "virtual-proxy"], prelude="",
        goal="كل دور يحصل على جوابه هو، دون تكرار النداء للدور نفسه.",
        code='''\
class Reports:
    def __init__(self) -> None:
        self.calls = 0

    def read(self, role: str, name: str) -> str:
        self.calls += 1
        return f"{name} data" if role == "admin" else "access denied"


class CachedReports:
    def __init__(self, real: Reports) -> None:
        self._real = real
        self._cache: dict = {}

    def read(self, role: str, name: str) -> str:
        if name not in self._cache:  #!
            self._cache[name] = self._real.read(role, name)  #~
        return self._cache[name]  #~
''',
        fix=[('''\
        if name not in self._cache:
            self._cache[name] = self._real.read(role, name)
        return self._cache[name]
''', '''\
        key = (role, name)
        if key not in self._cache:
            self._cache[key] = self._real.read(role, name)
        return self._cache[key]
''')],
        demo='proxy = CachedReports(Reports())\nprint(proxy.read("admin", "salary"))\nprint(proxy.read("guest", "salary"))', shows="salary data\nsalary data",
        explain=["المفتاح لا يشمل كل ما يؤثر في الجواب. أول من يسأل يحدد جواب الجميع، فتسرّبت البيانات للزائر.", "ولو سأل الزائر أولاً لرُفض المدير أيضاً. قاعدة التخزين المؤقت: المفتاح = كل المدخلات التي تغيّر النتيجة."],
        rubric=["كشف التسريب", "إدخال الدور في المفتاح", "ذكر الحالة العكسية"],
        tests=[
            t("كل دور وجوابه", 'p = CachedReports(Reports())\nequal([p.read("admin", "s"), p.read("guest", "s"), p.read("admin", "s")], ["s data", "access denied", "s data"], "admin أولاً")\nq = CachedReports(Reports())\nequal([q.read("guest", "s"), q.read("admin", "s")], ["access denied", "s data"], "guest أولاً")'),
            t("التخزين ما زال يعمل", 'r = Reports(); p = CachedReports(r)\nfor _ in range(3): p.read("admin", "s")\nequal(r.calls, 1, "النداءات")\np.read("admin", "t")\nequal(r.calls, 2, "تقرير آخر")'),
        ],
    ),
    dict(
        id="l5-bug-09", title="حذف يتخطى الجار", category="أخطاء منطقية", level=3, topics=["tree-safety", "composite"], prelude="composite",
        goal="`prune` تحذف كل الأبناء الذين حجمهم صفر.",
        code='''\
class CleanFolder(Folder):
    def prune(self) -> int:
        removed = 0
        for child in self._children:  #!
            if child.size() == 0:
                self.remove(child)  #~
                removed += 1
        return removed
''',
        fix=[("for child in self._children:", "for child in self.children:")],
        alternatives=['''\
class CleanFolder(Folder):
    def prune(self):
        kept = [child for child in self._children if child.size() != 0]
        removed = len(self._children) - len(kept)
        self._children = kept
        return removed
'''],
        demo='folder = CleanFolder("f")\nfor name in ("a", "b", "c"):\n    folder.add(File(name, 0))\nprint(folder.prune(), len(folder.children))', shows="2 1",
        explain=["الحذف أثناء المرور على القائمة نفسها يزيح العناصر، فيُتخطى العنصر الذي يلي المحذوف.", "`self.children` تعيد `tuple` جديدة، فنمر على لقطة ثابتة ونعدّل القائمة الأصلية بأمان."],
        rubric=["تفسير الإزاحة", "المرور على نسخة", "اختبار عنصرين متجاورين"],
        tests=[t("عناصر متجاورة", 'f = CleanFolder("f")\nfor n, s in (("a", 0), ("b", 0), ("c", 5), ("d", 0), ("e", 0)): f.add(File(n, s))\nequal((f.prune(), [c.name for c in f.children]), (4, ["c"]), "prune")'), t("لا شيء للحذف", 'f = CleanFolder("f"); f.add(File("a", 1))\nequal((f.prune(), len(f.children), CleanFolder("e").prune()), (0, 1, 0), "prune")')],
    ),
    dict(
        id="l5-bug-10", title="بحث يتوقف عند الباب الأول", category="الشروط والقيم", level=2, topics=["composite"], prelude="composite",
        goal="`locate` تجد العقدة أينما كانت، أو تعيد `None`.",
        code='''\
def locate(node: Node, name: str) -> Node | None:
    if node.name == name:
        return node
    for child in getattr(node, "children", ()):
        return locate(child, name)  #!
    return None
''',
        fix=[('''\
        return locate(child, name)
''', '''\
        found = locate(child, name)
        if found is not None:
            return found
''')],
        demo='''\
root = Folder("root")
root.add(File("a", 1))
root.add(File("b", 2))
print(locate(root, "a") is not None, locate(root, "b") is not None)''', shows="True False",
        explain=["`return` داخل الحلقة تنهيها في الدورة الأولى مهما كانت النتيجة. الابن الثاني لا يُفحص أبداً.", "النمط الصحيح في كل بحث متكرر: احفظ النتيجة، وأعدها فقط إن وُجدت، وأكمل خلاف ذلك."],
        rubric=["ملاحظة الخروج المبكر", "فحص النتيجة قبل الإعادة", "اختبار غير العنصر الأول"],
        tests=[t("كل المواقع", 'root, sub, b = Folder("r"), Folder("s"), File("b", 2); root.add(File("a", 1)); root.add(sub); sub.add(File("x", 1)); sub.add(b)\nassert locate(root, "b") is b and locate(root, "s") is sub and locate(root, "r") is root'), t("غير موجود", 'root = Folder("r"); root.add(File("a", 1))\nequal((locate(root, "z"), locate(File("a", 1), "z")), (None, None), "locate")')],
    ),
    dict(
        id="l5-bug-11", title="عطل عابر يصير دائماً", category="الاستثناءات", level=2, topics=["virtual-proxy"], prelude="",
        goal="بعد عودة الشبكة يعمل الاتصال من جديد، والمستدعي يعرف بالفشل عند حدوثه.",
        code='''\
class SmartProxy:
    def __init__(self, real) -> None:
        self._real = real
        self._cache: dict[str, str] = {}

    def connect(self, host: str) -> str:
        if host not in self._cache:
            try:
                self._cache[host] = self._real.connect(host)
            except OSError:  #~
                self._cache[host] = "offline"  #!
        return self._cache[host]


class Network:
    up = False

    def connect(self, host: str) -> str:
        if not self.up:
            raise OSError("no route")
        return f"connected to {host}"
''',
        fix=[('''\
            try:
                self._cache[host] = self._real.connect(host)
            except OSError:
                self._cache[host] = "offline"
''', '''\
            self._cache[host] = self._real.connect(host)
''')],
        demo='''\
network = Network()
proxy = SmartProxy(network)
for network.up in (False, True):
    try:
        print(proxy.connect("uni.edu"))
    except OSError as error:
        print("error:", error)''', shows="offline\noffline",
        explain=["الفشل حُفظ كأنه نتيجة ناجحة، فبقي الوكيل «دون اتصال» بعد عودة الشبكة.", "هذا جواب سؤال «كيف تتعامل مع فشل الشبكة؟» في مهمة 1: لا تخزّن الفشل، أو خزّنه لمدة قصيرة ومعلنة."],
        rubric=["كشف تخزين الفشل", "ترك الاستثناء يصل", "اختبار عودة الخدمة"],
        tests=[t("العودة بعد الفشل", 'n = Network(); p = SmartProxy(n)\nraises(OSError, p.connect, "a")\nn.up = True\nequal(p.connect("a"), "connected to a", "بعد العودة")'), t("النجاح محفوظ", 'n = Network(); n.up = True; p = SmartProxy(n); p.connect("a"); n.up = False\nequal(p.connect("a"), "connected to a", "من الذاكرة")')],
    ),
]
