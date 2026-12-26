"""كتابة وتعديل الأكواد — المحاضرة 5."""

from ..helpers import t

TREE = '''\
from abc import ABC, abstractmethod


class Node(ABC):
    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def size(self) -> int: ...


class File(Node):
    def __init__(self, name: str, size_bytes: int) -> None:
        super().__init__(name)
        self._size = size_bytes

    def size(self) -> int:
        return self._size


class Folder(Node):
    def __init__(self, name: str, *children: Node) -> None:
        super().__init__(name)
        self._children = list(children)

    def size(self) -> int:
        return sum(child.size() for child in self._children)
'''


def tree(node="", file="", folder=""):
    text = TREE
    text = text.replace("    def size(self) -> int: ...\n", "    def size(self) -> int: ...\n" + node)
    text = text.replace("        return self._size\n", "        return self._size\n" + file)
    return text + folder


WRITING = [
    dict(
        id="l5-wr-01", title="تحرير الصورة", kind="إضافة دالة", level=1, topics=["virtual-proxy"], prelude="proxy",
        prompt=["من «نقطة تحقق 1»: أضف `invalidate()` التي تحرّر الكائن الحقيقي، وخاصية تخبر هل الصورة محمّلة."],
        requirements=["`invalidate()` تجعل العرض التالي يحمّل من جديد، ولا تحمّل هي شيئاً.", "استدعاؤها قبل أي عرض أو مرتين متتاليتين لا يسبب خطأ.", "الخاصية `loaded` تعيد `True` أو `False`."],
        hints=["ما القيمة التي تجعل الشرط في `display` صحيحاً؟", "`loaded` خاصية بـ `@property` تقارن `self._real` مع `None`."],
        starter='''\
class RefreshableProxy(ImageProxy):
    # أضف الخاصية والدالة
    pass
''',
        solution='''\
class RefreshableProxy(ImageProxy):
    @property
    def loaded(self) -> bool:
        return self._real is not None

    def invalidate(self) -> None:
        self._real = None
''',
        explain=["الوكيل يعود إلى حالته الأولى، ومنطق `display` الموروث يكمل العمل دون تعديل.", "نحتاجها في التطبيق الحقيقي عندما يتغير الملف على القرص، أو لتحرير الذاكرة."],
        rubric=["إعادة `_real` إلى `None`", "عدم التحميل داخل `invalidate`", "`loaded` خاصية منطقية"],
        tests=[
            t("إعادة التحميل", 'p = RefreshableProxy("a"); p.display(); first = p._real; p.invalidate()\nequal(p.loaded, False, "loaded بعد التحرير")\np.display()\nassert p._real is not first, "يجب إنشاء كائن حقيقي جديد"\nequal(p.loaded, True, "loaded بعد العرض")'),
            t("استدعاء آمن", 'p = RefreshableProxy("a"); p.invalidate(); p.invalidate()\nequal(p.loaded, False, "loaded")\nequal(p.display(), "displaying a", "display")'),
        ],
    ),
    dict(
        id="l5-wr-02", title="وكيل يتذكر الاتصال", kind="تطبيق نمط", level=2, topics=["virtual-proxy"], prelude="proxy",
        prompt=["من «مهمة 1» وسؤال الأتمتة 68: اكتب `CachingProxy` حول أي كائن له `connect(host)`."],
        requirements=["المضيف نفسه لا يصل إلى الشبكة أكثر من مرة بعد نجاحه.", "الفشل (استثناء) يصل إلى المستدعي ولا يُحفظ.", "`forget(host)` تحذف نتيجة مضيف، ولا تفشل إن لم تكن محفوظة.", "الواجهة `connect(host)` كما هي."],
        hints=["استقبل الكائن الحقيقي في المُنشئ، واحفظ النتائج في قاموس.", "لا حاجة إلى `try`: إذا فشل النداء فلن يصل التنفيذ إلى سطر الحفظ.", "`dict.pop(key, None)` تحذف دون خطأ."],
        starter='''\
class CachingProxy:
    def __init__(self, real) -> None:
        self._real = real

    def connect(self, host: str) -> str:
        return self._real.connect(host)
''',
        solution='''\
class CachingProxy:
    def __init__(self, real) -> None:
        self._real = real
        self._cache: dict[str, str] = {}

    def connect(self, host: str) -> str:
        if host not in self._cache:
            self._cache[host] = self._real.connect(host)
        return self._cache[host]

    def forget(self, host: str) -> None:
        self._cache.pop(host, None)
''',
        explain=["الفحص `host not in self._cache` أفضل من `if not self._cache.get(host)`، لأن الثاني يعيد النداء إذا كانت النتيجة نصاً فارغاً.", "مدة الصلاحية سؤال مفتوح في المهمة. `forget` أبسط صورة لها: القرار يبقى عند من يعرف أن النتيجة قديمة."],
        rubric=["حقن الكائن الحقيقي", "نداء واحد لكل مضيف", "عدم حفظ الفشل", "الحفاظ على الواجهة"],
        tests=[
            t("نداء واحد لكل مضيف", '''\
class Net:
    def __init__(self): self.calls = []
    def connect(self, host):
        self.calls.append(host)
        return "" if host == "empty" else "ok " + host
net = Net(); p = CachingProxy(net)
equal([p.connect("a"), p.connect("a"), p.connect("b"), p.connect("empty"), p.connect("empty")], ["ok a", "ok a", "ok b", "", ""], "النتائج")
equal(net.calls, ["a", "b", "empty"], "نداءات الشبكة")'''),
            t("الفشل لا يُحفظ", '''\
class Flaky:
    n = 0
    def connect(self, host):
        self.n += 1
        if self.n == 1: raise OSError("down")
        return "ok"
p = CachingProxy(Flaky())
raises(OSError, p.connect, "a")
equal(p.connect("a"), "ok", "المحاولة الثانية")'''),
            t("forget", '''\
class Net:
    n = 0
    def connect(self, host):
        self.n += 1
        return str(self.n)
p = CachingProxy(Net()); p.forget("x"); p.connect("a"); p.connect("b"); p.forget("a")
equal((p.connect("a"), p.connect("b")), ("3", "2"), "بعد forget")'''),
        ],
    ),
    dict(
        id="l5-wr-03", title="قائمة حجب دون مفاجآت", kind="تغيير سلوك", level=1, topics=["protection-proxy"], prelude="proxy",
        prompt=["`ProxyInternet(set())` تحجب المواقع الافتراضية رغم أننا طلبنا عدم حجب شيء. أصلح ذلك في `StrictInternet`."],
        requirements=["`None` تعني القائمة الافتراضية نفسها، والمجموعة الفارغة تعني لا حجب.", "تعديل المجموعة الممررة بعد الإنشاء لا يؤثر في الوكيل.", "المقارنة تتجاهل حالة الأحرف، والرسالة تعرض المضيف كما كُتب."],
        hints=["ما الفرق بين `blocked or default` و `if blocked is None`؟", "انسخ المجموعة بأحرف صغيرة: `{host.lower() for host in blocked}`.", "استدعِ `super().__init__()` لتحصل على القائمة الافتراضية والكائن الحقيقي، ثم استبدل `_blocked` إن لزم."],
        starter='''\
class StrictInternet(ProxyInternet):
    def __init__(self, blocked: set[str] | None = None) -> None:
        super().__init__(blocked)
''',
        solution='''\
class StrictInternet(ProxyInternet):
    def __init__(self, blocked: set[str] | None = None) -> None:
        super().__init__()
        if blocked is not None:
            self._blocked = {host.lower() for host in blocked}

    def connect(self, host: str) -> str:
        if host.lower() in self._blocked:
            return f"access denied: {host}"
        return self._real.connect(host)
''',
        explain=["`or` تختبر «هل القيمة صحيحة منطقياً؟»، والمجموعة الفارغة ليست كذلك. `is None` تختبر «هل مُرِّرت قيمة؟».", "بناء مجموعة جديدة يحل مشكلتين معاً: النسخ وتوحيد حالة الأحرف."],
        rubric=["`is None` بدل `or`", "نسخ المجموعة", "توحيد الأحرف في الطرفين", "إبقاء النص الأصلي في الرسالة"],
        tests=[
            t("فارغة أم غير ممررة", 'equal(StrictInternet(set()).connect("ads.example.com"), "connected to ads.example.com", "مجموعة فارغة")\nequal(StrictInternet().connect("ads.example.com"), "access denied: ads.example.com", "القائمة الافتراضية")'),
            t("استقلال المجموعة", 's = {"x.com"}; p = StrictInternet(s); s.add("y.com"); s.discard("x.com")\nequal((p.connect("y.com"), p.connect("x.com")), ("connected to y.com", "access denied: x.com"), "بعد التعديل")'),
            t("حالة الأحرف", 'p = StrictInternet({"X.com"})\nequal((p.connect("x.COM"), p.connect("Uni.edu")), ("access denied: x.COM", "connected to Uni.edu"), "الأحرف")'),
        ],
    ),
    dict(
        id="l5-wr-04", title="عدّ الملفات", kind="إضافة دالة", level=1, topics=["composite"], prelude="",
        prompt=["من «نقطة تحقق 2»: أضف `count_files()` إلى الشجرة. الإجابة عن سؤال «أين أكتبها؟» جزء من التمرين."],
        requirements=["الملف يُحسب واحداً، والمجلد مجموع أبنائه، والمجلد الفارغ صفر.", "لا تستخدم `isinstance` ولا `type`.", "أي نوع جديد من `Node` ينسى تنفيذها يُرفض عند إنشائه."],
        hints=["ثلاثة أماكن: العقد، والورقة، والمركّب.", "الشرط الأخير يعني أن الدالة مجردة في `Node`.", "انسخ شكل `size`، وغيّر ما تعيده الورقة."],
        starter=TREE,
        solution=tree(
            node='''
    @abstractmethod
    def count_files(self) -> int: ...
''', file='''
    def count_files(self) -> int:
        return 1
''', folder='''
    def count_files(self) -> int:
        return sum(child.count_files() for child in self._children)
'''),
        explain=["`sum` على قائمة فارغة تعيد صفراً، فلا حاجة لحالة خاصة.", "العميل يستدعي `node.count_files()` على أي عقدة. هذا جواب سؤال النقطة: لا يحتاج إلى معرفة النوع."],
        rubric=["دالة مجردة في العقد", "الورقة تعيد 1", "المركّب يجمع بالتكرار", "لا فحص للأنواع"],
        tests=[
            t("العد", 'root = Folder("r", File("a", 1), Folder("s", File("b", 2), Folder("e")), File("c", 3))\nequal((root.count_files(), File("x", 0).count_files(), Folder("e").count_files()), (3, 1, 0), "count_files")\nequal(root.size(), 6, "size ما زالت تعمل")'),
            t("العقد يلزم الجميع", 'class Odd(Node):\n    def size(self): return 0\nraises(TypeError, Odd, "x")'),
            t("نوع جديد يشارك", 'class Bundle(Node):\n    def size(self): return 0\n    def count_files(self): return 10\nequal(Folder("r", Bundle("z"), File("a", 1)).count_files(), 11, "نوع ثالث")'),
        ],
    ),
    dict(
        id="l5-wr-05", title="البحث في الشجرة", kind="إضافة دالة", level=2, topics=["composite"], prelude="",
        prompt=["من «مهمة 3»: أضف `find(name)` تعيد أول عقدة بهذا الاسم، سواء كانت ملفاً أو مجلداً."],
        requirements=["البحث يبدأ بالعقدة نفسها، ثم أبنائها بالترتيب، بعمق كامل لكل ابن قبل الانتقال إلى التالي.", "تعيد `None` إذا لم توجد.", "الجزء المشترك يُكتب مرة واحدة في `Node`."],
        hints=["في `Node`: `return self if self.name == name else None`.", "في `Folder`: ابدأ بـ `super().find(name)`، ثم مرّ على الأبناء.", "لا تكتب `return child.find(name)` مباشرة داخل الحلقة، فقد تعيد `None` من الابن الأول."],
        starter=TREE,
        solution=tree(
            node='''
    def find(self, name: str) -> "Node | None":
        return self if self.name == name else None
''', folder='''
    def find(self, name: str) -> "Node | None":
        found = super().find(name)
        for child in self._children:
            if found is not None:
                break
            found = child.find(name)
        return found
'''),
        alternatives=[tree(
            node='''
    def find(self, name):
        if self.name == name:
            return self
        for child in getattr(self, "_children", ()):
            match = child.find(name)
            if match:
                return match
        return None
''')],
        explain=["جواب المهمة: نعم، جزء منها مشترك (مقارنة الاسم)، والمركّب يحتاج إضافة هي المرور على الأبناء.", "الفخ الشهير: `return` داخل الحلقة دون فحص. عندها يُبحث في الابن الأول فقط."],
        rubric=["فحص العقدة نفسها", "المرور على كل الأبناء", "التوقف عند أول نتيجة", "إعادة `None`"],
        tests=[
            t("ملف ومجلد وعمق", 'c = File("c", 1); s = Folder("s", File("b", 1), c); root = Folder("r", File("a", 1), s)\nassert root.find("c") is c and root.find("s") is s and root.find("r") is root, "find يجب أن تعيد العقدة نفسها"'),
            t("غير موجود", 'equal((Folder("r", Folder("s")).find("x"), File("a", 1).find("x"), Folder("e").find("x")), (None, None, None), "find")'),
            t("أول تطابق بالعمق", 'deep = File("same", 1); late = File("same", 2)\nroot = Folder("r", Folder("s", Folder("t", deep)), late)\nassert root.find("same") is deep, "الابن الأول يُستكمل بعمق قبل الانتقال إلى التالي"'),
        ],
    ),
    dict(
        id="l5-wr-06", title="صلاحية لكل عملية", kind="إضافة تحقق", level=2, topics=["protection-proxy"], prelude="",
        prompt=["من «مهمة 2»: لكل صورة عمليات مختلفة وأدوار مختلفة. ضع منطق الصلاحية في وكيل، لا داخل `Picture`."],
        requirements=["`SecurePicture(picture, permissions, role)`: ‏`permissions` قاموس من اسم العملية إلى مجموعة أدوار.", "`display()` و `rename(new_name)` بالواجهة نفسها، ويُرفع `PermissionError` إن لم يُسمح للدور.", "العملية غير المذكورة في القاموس ممنوعة على الجميع.", "عند الرفض لا يتغير شيء في الصورة."],
        hints=["اكتب دالة مساعدة `_check(operation)` ترفع الاستثناء.", "`permissions.get(operation, set())` تعطي مجموعة فارغة للعملية غير المذكورة.", "افحص قبل التمرير، لا بعده."],
        starter='''\
class Picture:
    def __init__(self, name: str) -> None:
        self.name = name

    def display(self) -> str:
        return f"displaying {self.name}"

    def rename(self, new_name: str) -> None:
        self.name = new_name


class SecurePicture:
    def __init__(self, picture: Picture, permissions: dict[str, set[str]], role: str) -> None:
        self._picture = picture
        # أكمل
''',
        solution='''\
class Picture:
    def __init__(self, name: str) -> None:
        self.name = name

    def display(self) -> str:
        return f"displaying {self.name}"

    def rename(self, new_name: str) -> None:
        self.name = new_name


class SecurePicture:
    def __init__(self, picture: Picture, permissions: dict[str, set[str]], role: str) -> None:
        self._picture = picture
        self._permissions = permissions
        self._role = role

    def _check(self, operation: str) -> None:
        if self._role not in self._permissions.get(operation, set()):
            raise PermissionError(f"{self._role} cannot {operation}")

    def display(self) -> str:
        self._check("display")
        return self._picture.display()

    def rename(self, new_name: str) -> None:
        self._check("rename")
        self._picture.rename(new_name)
''',
        explain=["الدور يُحفظ عند إنشاء الوكيل، فتبقى واجهة `display()` مطابقة للأصل. وكيل المحاضرة يضيف معامل `role` إلى `display`، وهذا تغيير طفيف في الواجهة.", "المنع هو القيمة الافتراضية: عملية نسي أحدهم ذكرها تكون ممنوعة لا مفتوحة.", "لماذا لا نضعها داخل `Picture`؟ لأن الصورة نفسها قد تُستخدم في مكان لا صلاحيات فيه."],
        rubric=["فحص قبل التمرير", "المنع افتراضياً", "الواجهة نفسها", "`Picture` لا تعرف الأدوار"],
        tests=[
            t("المسموح والممنوع", 'pic = Picture("a"); rules = {"display": {"guest", "admin"}, "rename": {"admin"}}\nguest, admin = SecurePicture(pic, rules, "guest"), SecurePicture(pic, rules, "admin")\nequal(guest.display(), "displaying a", "guest")\nraises(PermissionError, guest.rename, "b")\nequal(pic.name, "a", "الاسم بعد الرفض")\nadmin.rename("b")\nequal(guest.display(), "displaying b", "بعد admin")'),
            t("عملية غير مذكورة", 'p = SecurePicture(Picture("a"), {"display": {"admin"}}, "admin")\nraises(PermissionError, p.rename, "x")\nequal(p.display(), "displaying a", "display")'),
            t("Picture نفسها بلا قيود", 'p = Picture("a"); p.rename("z")\nequal(p.display(), "displaying z", "Picture")'),
        ],
    ),
    dict(
        id="l5-wr-07", title="شجرة بلا دورات", kind="معالجة حالات حدية", level=3, topics=["tree-safety"], prelude="composite",
        prompt=["`Folder.add` ترفض الإضافة الذاتية المباشرة فقط. اكتب `SafeFolder` ترفض كل دورة، مهما كانت بعيدة."],
        requirements=["إضافة مجلد يحتوي المجلد الحالي، مباشرة أو عبر أحفاده، ترفع `ValueError`.", "عند الرفض لا يتغير أي مجلد.", "إضافة الملف نفسه أو المجلد نفسه في مكانين مسموحة ما لم تتكوّن دورة."],
        hints=["الدورة تتكوّن إذا كان `self` موجوداً **داخل** العقدة المضافة.", "اكتب دالة مساعدة متكررة: `_contains(node, target)`.", "الملف لا يملك `children`. استخدم `getattr(node, \"children\", ())`."],
        starter='''\
class SafeFolder(Folder):
    def add(self, node: Node) -> None:
        super().add(node)
''',
        solution='''\
class SafeFolder(Folder):
    def add(self, node: Node) -> None:
        if self._contains(node, self):
            raise ValueError("this would create a cycle")
        super().add(node)

    @staticmethod
    def _contains(node: Node, target: Node) -> bool:
        if node is target:
            return True
        return any(SafeFolder._contains(child, target) for child in getattr(node, "children", ()))
''',
        alternatives=['''\
class SafeFolder(Folder):
    def add(self, node):
        waiting = [node]
        while waiting:
            current = waiting.pop()
            if current is self:
                raise ValueError("cycle")
            if isinstance(current, Folder):
                waiting.extend(current.children)
        super().add(node)
'''],
        explain=["نفحص الاتجاه الصحيح: هل أنا داخل من أريد إضافته؟ فحص العكس (هل هو داخلي؟) يمنع التكرار ولا يمنع الدورة.", "`any` تتوقف عند أول نتيجة صحيحة، والشجرة خالية من الدورات قبل الإضافة، فالتكرار ينتهي دائماً."],
        rubric=["الفحص قبل الإضافة", "الاتجاه الصحيح", "الوصول إلى كل الأحفاد", "عدم منع المشاركة المشروعة"],
        tests=[
            t("دورات مباشرة وبعيدة", 'a, b, c = SafeFolder("a"), SafeFolder("b"), SafeFolder("c")\nraises(ValueError, a.add, a)\na.add(b); b.add(c)\nraises(ValueError, b.add, a)\nraises(ValueError, c.add, a)\nequal((len(b.children), len(c.children), a.size()), (1, 0, 0), "بعد الرفض")'),
            t("المشاركة مسموحة", 'f = File("f", 5); s, a, b, root = SafeFolder("s"), SafeFolder("a"), SafeFolder("b"), SafeFolder("r")\ns.add(f); a.add(s); b.add(s); root.add(a); root.add(b); root.add(f)\nequal(root.size(), 15, "size")'),
        ],
    ),
    dict(
        id="l5-wr-08", title="المسار الكامل لكل ملف", kind="إضافة دالة", level=2, topics=["composite"], prelude="",
        prompt=["اطلب من الشجرة قائمة مسارات الملفات. فكّر في المعامل `depth` في `render`: ما الذي يجب تمريره هنا بدلاً منه؟"],
        requirements=["`paths()` على الجذر تعيد مثل `[\"lab/run.py\", \"lab/docs/plan.md\"]`.", "المجلدات الفارغة لا تظهر.", "الترتيب ترتيب الأبناء، ولا تستخدم `isinstance`."],
        hints=["مرّر النص المتراكم إلى الأبناء: `paths(prefix)`.", "الورقة تعيد `[prefix + self.name]`.", "المركّب يجمع قوائم الأبناء بـ `extend`، ويمرر `prefix + self.name + \"/\"`."],
        starter=TREE,
        solution=tree(
            node='''
    @abstractmethod
    def paths(self, prefix: str = "") -> list[str]: ...
''', file='''
    def paths(self, prefix: str = "") -> list[str]:
        return [prefix + self.name]
''', folder='''
    def paths(self, prefix: str = "") -> list[str]:
        result: list[str] = []
        for child in self._children:
            result.extend(child.paths(f"{prefix}{self.name}/"))
        return result
'''),
        alternatives=[tree(file='''
    def paths(self):
        return [self.name]
''', folder='''
    def paths(self):
        return [self.name + "/" + path for child in self._children for path in child.paths()]
''')],
        explain=["طريقتان: تمرير السياق إلى الأسفل (المسار حتى الآن)، أو بناؤه في طريق العودة كما في البديل. كلاهما صحيح.", "`append` بدل `extend` تعطي قوائم متداخلة. هذا أول ما يجب فحصه إن بدا الناتج غريباً."],
        rubric=["تنفيذ لكل نوع", "تمرير المسار أو تركيبه", "قائمة مسطحة", "المجلد الفارغ يعطي قائمة فارغة"],
        tests=[
            t("المسارات", 'root = Folder("lab", File("run.py", 1), Folder("docs", File("plan.md", 1), Folder("old")), File("z", 1))\nequal(root.paths(), ["lab/run.py", "lab/docs/plan.md", "lab/z"], "paths")'),
            t("حالات حدية", 'equal(Folder("e").paths(), [], "مجلد فارغ")\nequal(File("a", 1).paths(), ["a"], "ملف وحده")\nequal(Folder("a", Folder("b", Folder("c", File("d", 1)))).paths(), ["a/b/c/d"], "عمق")'),
        ],
    ),
    dict(
        id="l5-wr-09", title="حصة استخدام", kind="تطبيق نمط", level=2, topics=["protection-proxy"], prelude="proxy",
        prompt=["المحاضرة تذكر أن فكرة وكيل الحماية تصلح لحصص الاستخدام. اكتب `QuotaProxy` يسمح بعدد محدد من الاتصالات الناجحة."],
        requirements=["`QuotaProxy(real, limit)` بالواجهة `connect(host)`.", "عند انتهاء الحصة يعيد `quota exceeded` ولا يستدعي الحقيقي.", "الاتصال الذي فشل باستثناء لا يُخصم.", "الخاصية `remaining` تعيد المتبقي."],
        hints=["افحص المتبقي قبل النداء.", "متى تخصم؟ بعد عودة النداء بنجاح.", "احفظ النتيجة في متغير، ثم اخصم، ثم أعدها."],
        starter='''\
class QuotaProxy:
    def __init__(self, real, limit: int) -> None:
        self._real = real
        self._left = limit

    def connect(self, host: str) -> str:
        self._left -= 1
        return self._real.connect(host)
''',
        solution='''\
class QuotaProxy:
    def __init__(self, real, limit: int) -> None:
        self._real = real
        self._left = limit

    @property
    def remaining(self) -> int:
        return self._left

    def connect(self, host: str) -> str:
        if self._left <= 0:
            return "quota exceeded"
        result = self._real.connect(host)
        self._left -= 1
        return result
''',
        explain=["الترتيب هو جوهر التمرين: فحص، ثم نداء، ثم خصم. الخصم قبل النداء يعاقب المستخدم على فشل الشبكة.", "يمكن تركيبه فوق `ProxyInternet`، وعندها تُخصم الرسائل المرفوضة لأنها نتيجة عادية. إن لم ترد ذلك فاعكس الترتيب."],
        rubric=["الفحص أولاً", "الخصم بعد النجاح", "عدم الوصول إلى الحقيقي عند النفاد", "`remaining` للقراءة"],
        tests=[
            t("الحصة", 'p = QuotaProxy(RealInternet(), 2)\nequal([p.connect("a"), p.connect("b"), p.connect("c"), p.connect("d")], ["connected to a", "connected to b", "quota exceeded", "quota exceeded"], "النتائج")\nequal(p.remaining, 0, "remaining")'),
            t("لا نداء بعد النفاد", 'class Net:\n    n = 0\n    def connect(self, host): self.n += 1; return "ok"\nnet = Net(); p = QuotaProxy(net, 1); p.connect("a"); p.connect("b")\nequal(net.n, 1, "نداءات الشبكة")\nequal(QuotaProxy(net, 0).connect("a"), "quota exceeded", "حصة صفر")'),
            t("الفشل لا يُخصم", 'class Down:\n    def connect(self, host): raise OSError("down")\np = QuotaProxy(Down(), 3)\nraises(OSError, p.connect, "a")\nequal(p.remaining, 3, "remaining بعد الفشل")'),
        ],
    ),
    dict(
        id="l5-wr-10", title="سلة هدايا متداخلة", kind="تحسين تصميم", level=3, topics=["composite", "tree-safety"], prelude="",
        prompt=["الدالة `total` تسأل عن نوع كل عنصر، وتتعطل عند صندوق داخل صندوق. أعد التصميم بنمط Composite."],
        requirements=["`Product(name, price)` و `Box(discount, *items)` لهما `price()` بالعقد نفسه.", "سعر الصندوق مجموع محتواه بعد خصم نسبته `discount` بين 0 و 1، والصناديق تتداخل بأي عمق.", "خصم خارج المجال أو سعر سالب يرفع `ValueError`.", "الصندوق الفارغ سعره صفر."],
        hints=["كل عنصر يعرف سعره. الصندوق لا يسأل عن الأنواع.", "سعر المنتج محفوظ في حقل، و `price()` دالة تعيده. لا تعطهما الاسم نفسه.", "`sum(item.price() for item in self._items) * (1 - self._discount)`."],
        starter='''\
def total(items) -> float:
    result = 0
    for item in items:
        if isinstance(item, tuple):          # منتج
            result += item[1]
        elif isinstance(item, list):         # صندوق بخصم عشرة بالمئة
            result += sum(product[1] for product in item) * 0.9
    return result
''',
        solution='''\
from abc import ABC, abstractmethod


class Item(ABC):
    @abstractmethod
    def price(self) -> float: ...


class Product(Item):
    def __init__(self, name: str, price: float) -> None:
        if price < 0:
            raise ValueError("price cannot be negative")
        self.name = name
        self._price = price

    def price(self) -> float:
        return self._price


class Box(Item):
    def __init__(self, discount: float, *items: Item) -> None:
        if not 0 <= discount <= 1:
            raise ValueError("discount must be between 0 and 1")
        self._discount = discount
        self._items = list(items)

    def price(self) -> float:
        return sum(item.price() for item in self._items) * (1 - self._discount)
''',
        explain=["الشرطان على الأنواع اختفيا، والتداخل صار مجانياً لأن الصندوق نفسه `Item`.", "الخصم الداخلي يُطبق أولاً ثم الخارجي، نتيجة طبيعية للتكرار.", "خطأ شائع: `self.price = price` مع دالة اسمها `price`. الحقل يحجب الدالة، فيفشل `item.price()` لأن العدد لا يُستدعى."],
        rubric=["عقد مشترك", "تكرار دون فحص أنواع", "تحقق في المُنشئ", "عدم تعارض اسم الحقل والدالة"],
        tests=[
            t("تداخل وخصومات", 'inner = Box(0.5, Product("a", 10), Product("b", 30)); outer = Box(0.1, inner, Product("c", 80))\napprox(inner.price(), 20)\napprox(outer.price(), 90)\napprox(Box(0, outer, outer).price(), 180)'),
            t("حالات حدية", 'approx(Box(0.3).price(), 0)\napprox(Box(1, Product("a", 5)).price(), 0)\napprox(Product("x", 0).price(), 0)'),
            t("قيم مرفوضة", 'raises(ValueError, Box, 1.5)\nraises(ValueError, Box, -0.1)\nraises(ValueError, Product, "a", -1)'),
            t("نوع ثالث", 'class Gift:\n    def price(self): return 7\napprox(Box(0, Gift(), Product("a", 3)).price(), 10)'),
        ],
    ),
]
