"""الشرح التفاعلي للمحاضرة 8."""

from ..helpers import analogy, bullets, callout, check, code, erratum, h, p, practice, section, table, trace, whatif

STUDY = [
    section(
        "map", "خريطة المشروع: أين يعيش كل نمط؟", 8, ["map"],
        "أن تسمّي النمط والملف لكل متطلب، وتقول أي ملف يتغير عند كل تعديل.",
        analogy("مطبخ مطعم", "النادل يأخذ الطلب ويمرره ولا يطبخ. المحاسب يحسب، والصندوق يقبض، والطباخ يعرف متى ينتهي الطبق. إن بدّلت الصندوق لا يتغير الطباخ.",
                ["النادل", "`OrderService`: تنسيق فقط"], ["المحاسب", "`pricing.py`"], ["الصندوق", "`payments.py`"], ["مراحل الطبق", "`states.py`"]),
        p("لا يوجد نمط جديد هنا. التحدي هو وضع كل نمط في مكانه حتى لا تتحول الخدمة إلى كتلة شروط."),
        table(["المتطلب", "النمط", "الملف"],
              ["إعدادات واحدة للعملية", "Singleton", "`config.py`"],
              ["قوالب طلبات جاهزة", "Prototype مع سجل", "`templates.py`"],
              ["وجبة من عناصر", "Composite", "`domain.py`"],
              ["تسعير مرن", "Decorator", "`pricing.py`"],
              ["إشعارات بقنوات", "Decorator", "`notifications.py`"],
              ["وسائل دفع", "Factory Method", "`payments.py`"],
              ["حد أمان للدفع", "Proxy", "`payments.py`"],
              ["دورة حياة الطلب", "State", "`states.py`"],
              ["عزل التخزين", "Repository", "`repository.py`"]),
        code("الإعدادات نسخة واحدة", '''\
a, b = AppConfig(), AppConfig()
b.tax_rate = 0.2
print(a is b, a.tax_rate)
AppConfig.reset()
print(AppConfig() is a, AppConfig().tax_rate)
''', prelude="app", note="`reset` للاختبارات فقط. من احتفظ بالكائن القديم `a` لن يرى الجديد."),
        callout("why", "الخدمة تعرف **الواجهات** لا الأصناف الملموسة. لذلك استبدال التخزين أو الدفع لا يغيّر قواعد الأعمال."),
        h("كم ملفاً يتغير؟"),
        table(["التعديل", "ما يتغير", "`OrderService`"],
              ["قناة Push", "`notifications.py` و `config.py`", "لا"],
              ["وسيلة محفظة", "`payments.py`", "لا"],
              ["قالب فطور", "`templates.py`", "لا"],
              ["تخزين JSON", "ملف مستودع جديد، ومكان البناء", "لا"]),
        check("أين تضع قاعدة «التوصيل مجاني فوق 30»؟", ["`service.py`", "`pricing.py`", "`states.py`"], 1,
              ["الخدمة تنسق ولا تحسب.", "صحيح: `DeliveryFee(..., free_over=30)`.", "لا علاقة بدورة الحياة."]),
        practice("l8-wr-03", "l8-bug-12", "l8-q-01", "l8-q-02"),
    ),
    section(
        "domain", "العناصر والوجبات والقوالب", 8, ["domain"],
        "أن تحسب مجموع وجبات متداخلة، وتعرف ما الذي تنسخه `clone`.",
        analogy("صندوق هدايا", "الصندوق قد يحوي هدايا أو صناديق أصغر، وكلها لها سعر. والقالب ورقة مواصفات تصوّرها لكل زبون، فيكتب الزبون على نسخته.",
                ["الصندوق", "`Combo`"], ["الهدية", "`OrderItem`"], ["التصوير", "`clone()`"]),
        bullets("`OrderItem` ورقة، و `Combo` مركّب، وكلاهما يطبق `subtotal` و `describe`.", "الخصم على **مجموع** الوجبة، لا على كل عنصر.", "كلاهما `frozen`: لا تعديل بعد الإنشاء.", "`registry.get` تعيد نسخة عميقة دائماً."),
        trace("مجموع بلا أي فحص نوع", '''\
class Item:
    def __init__(self, price):
        self.price = price

    def subtotal(self):
        return self.price  #@leaf

class Combo:
    def __init__(self, items, rate):
        self.items, self.rate = items, rate

    def subtotal(self):
        base = 0
        for item in self.items:
            base += item.subtotal()  #@call
        return base * (1 - self.rate)  #@ret

inner = Combo([Item(8), Item(2)], 0.5)
outer = Combo([inner, Item(5)], 0)
print(outer.subtotal())  #@p
''',
              ("call", 1, ["type(item).__name__", "base"], "الوجبة الخارجية تنادي أول عنصر، وهو وجبة. لا تعرف ذلك ولا يهمها."),
              ("leaf", 1, ["self.price"], "نزلنا مستوى آخر حتى الورقة."),
              ("ret", 1, ["base", "self.rate"], "الوجبة الداخلية تطبق خصمها على مجموعها."),
              ("leaf", 3, ["self.price"], "عدنا إلى الخارج، والعنصر الثاني مفرد."),
              ("ret", 2, ["base", "self.rate"], "الخصم الخارجي صفر، فالمجموع كما هو.")),
        erratum("`Combo` و `OrderTemplate` مطبوعان بلا `@dataclass`", "5 و 6",
                "الشرح يعرض الصنفين دون السطر `@dataclass` فوقهما. كما هو مطبوع لا يوجد مُنشئ يستقبل القيم. الملف المرافق صحيح.",
                '''\
class Combo:
    name: str
    items: tuple
    discount_rate: float = 0.0

print(Combo("Lunch", ()).name)''',
                '''\
from dataclasses import dataclass

@dataclass(frozen=True)
class Combo:
    name: str
    items: tuple
    discount_rate: float = 0.0

print(Combo("Lunch", ()).name)''',
                "تلميحات الأنواع وحدها لا تنشئ مُنشئاً. إذا طُلب منك كتابة الصنف في الورقة فلا تنسَ `@dataclass(frozen=True)` للوجبة و `@dataclass` للقالب."),
        whatif("ماذا لو؟",
               ("نسينا فاصلة العنصر الوحيد", '''\
meal = Combo("Solo", (OrderItem("Tea", 2.0, 1)))
try:
    meal.subtotal()
except TypeError as error:
    print(error)''', "`(x)` ليست `tuple`. الفاصلة تصنعها: `(x,)`.", "items"),
               ("عدّلنا عنصراً مجمّداً", '''\
item = OrderItem("Tea", 2.0, 1)
try:
    item.quantity = 5
except Exception as error:
    print(type(error).__name__)''', "أنشئ عنصراً جديداً بدل التعديل.", "items"),
               ("سجّلنا قالباً بالاسم نفسه", '''\
registry = default_templates()
registry.register(OrderTemplate("family", (OrderItem("Tea", 1.0, 1),)))
print(registry.names, len(registry.get("family").items))''', "الاستبدال يتم بصمت.", "templates")),
        check("وجبة بخصم 50% تحوي وجبة بخصم 50% سعر عناصرها 40. ما المجموع؟", ["10", "20", "0"], 0,
              ["صحيح: 40 ثم 20 ثم 10.", "طبقت خصماً واحداً.", "الخصمان لا يُجمعان."]),
        practice("l8-out-01", "l8-out-09", "l8-wr-01", "l8-wr-06", "l8-bug-01", "l8-bug-02", "l8-bug-03", "l8-bug-11", "l8-q-03", "l8-q-04"),
    ),
    section(
        "pricing", "التسعير طبقة فوق طبقة", 9, ["pricing"],
        "أن تكتب المبلغ بعد كل غلاف، وتفسر فرق السنتات.",
        analogy("ختم على فاتورة", "تمر الفاتورة على موظفين: واحد يخصم، وواحد يضيف التوصيل، وواحد يضع الضريبة. تبديل الترتيب يغيّر الرقم الأخير، مع أن الأختام نفسها.",
                ["الموظف الأول", "الغلاف الأقرب إلى `BasePrice`"], ["الأخير", "الغلاف الخارجي: `Tax`"]),
        table(["الخطوة", "Discount ثم Fee ثم Tax", "Fee ثم Discount ثم Tax"],
              ["البداية", "20.00", "20.00"], ["الأولى", "18.00", "22.50"], ["الثانية", "20.50", "20.25"], ["الضريبة 5%", "21.525 ← **21.53**", "21.2625 ← **21.26**"]),
        p("هذا جواب «نقطة تحقق 1». الترتيب الثاني أرخص لأن الخصم شمل رسوم التوصيل. أيهما صحيح؟ قرار محاسبي، لا برمجي."),
        code("الحسابان بالكود", '''\
first = Tax(DeliveryFee(Discount(BasePrice(), 0.10), 2.5), 0.05)
second = Tax(Discount(DeliveryFee(BasePrice(), 2.5), 0.10), 0.05)
print(first.total(20.0), second.total(20.0))
''', prelude="pricing", note="اقرأ من الداخل إلى الخارج: `BasePrice` أول من يعمل."),
        erratum("تقريبان في مشروع واحد", "6",
                "تقول المحاضرة إن المشروع يستخدم `Decimal` مع `ROUND_HALF_UP` لتجنب أخطاء التقريب. هذا صحيح في `pricing.py` فقط. أما `OrderItem` و `Combo` فيستخدمان `round`.",
                '''\
print(OrderItem("Tea", 2.675, 1).subtotal(), money(2.675))
print(OrderItem("Tea", 1.005, 1).subtotal(), money(1.005))''',
                '''\
class SafeItem(OrderItem):
    def subtotal(self) -> float:
        return money(self.unit_price * self.quantity)

print(SafeItem("Tea", 2.675, 1).subtotal(), money(2.675))
print(SafeItem("Tea", 1.005, 1).subtotal(), money(1.005))''',
                "سنت واحد لكل عنصر يتراكم في نظام حقيقي. استخدم دالة تقريب واحدة في كل المشروع. في الامتحان اكتب ناتج الدالة المستخدمة فعلاً.", prelude="app"),
        whatif("تفاصيل يسأل عنها الامتحان",
               ("الحد المجاني يقارن بالمبلغ الأصلي", '''\
price = DeliveryFee(Discount(BasePrice(), 0.5), fee=4, free_over=30)
print(price.total(30), price.total(29))''', "بعد الخصم صار 15، لكن الشرط يستخدم `subtotal` الذي وصل إلى الغلاف.", "pricing"),
               ("نسبة غير صالحة", '''\
try:
    Tax(BasePrice(), 1.0)
except ValueError as error:
    print(error)''', "المجال `[0, 1)`: الصفر مسموح والواحد لا.", "pricing"),
               ("`round` عند النصف", '''\
print(round(0.5), round(1.5), round(2.5))''', "`round` تختار الزوجي. لذلك لا تصلح وحدها للمال.")),
        callout("exam", "اكتب الناتج المقرّب بعد **كل** غلاف. كل واحد يستدعي `money`، والتقريب في النهاية فقط قد يعطي سنتاً مختلفاً."),
        check("`Discount(Discount(BasePrice(), 0.5), 0.5).total(100)`؟", ["0.0", "25.0", "50.0"], 1,
              ["الخصم الثاني على ناتج الأول.", "صحيح.", "طُبّق مرتين."]),
        practice("l8-out-02", "l8-out-03", "l8-out-04", "l8-wr-02", "l8-wr-05", "l8-bug-04", "l8-q-05", "l8-q-06"),
    ),
    section(
        "payments", "المصنع يختار والوكيل يحرس", 7, ["payments"],
        "أن تفرّق بين خطأ في الاسم ومبلغ مرفوض، وتعرف ما يُسجَّل.",
        analogy("بوابة الجسر", "موظف يحدد أي حافلة تركب حسب وجهتك. وحارس يمنع الحافلة إن زاد وزنها، ويكتب كل محاولة في دفتره.",
                ["اختيار الحافلة", "`PaymentFactory.create`"], ["الحارس ودفتره", "`PaymentProxy` و `log`"]),
        table(["المبلغ", "النتيجة", "السجل"],
              ["صفر أو سالب", "`ValueError`", "لا شيء"], ["ضمن الحد", "إيصال الوسيلة", "`authorized ...`"], ["يساوي الحد", "مسموح", "`authorized ...`"], ["فوق الحد", "`PermissionError`", "`blocked ...`"]),
        code("الخرج الرسمي من المحاضرة", '''\
proxy = PaymentProxy(PaymentFactory().create("card"), limit=50.0)
print(proxy.pay(25.0))
try:
    proxy.pay(75.0)
except PermissionError as error:
    print("blocked:", error)
print("proxy log:", proxy.log)
''', prelude="payments", source="demo.py، صفحة 10"),
        erratum("المصنع يخلط بين اسم مجهول وخطأ داخلي", "8",
                "`create` تضع البحث في القاموس واستدعاء دالة البناء داخل `try` واحدة. إذا رفعت الدالة `KeyError` لسبب آخر، تظهر الرسالة `unknown payment method` لوسيلة مسجلة فعلاً.",
                '''\
settings = {}
factory = PaymentFactory()
factory.register("wallet", lambda: CardPayment(settings["last4"]))
factory.create("wallet")''',
                '''\
class ClearFactory(PaymentFactory):
    def create(self, name):
        if name not in self._builders:
            raise ValueError(f"unknown payment method: {name}")
        return self._builders[name]()

settings = {}
factory = ClearFactory()
factory.register("wallet", lambda: CardPayment(settings["last4"]))
try:
    factory.create("wallet")
except KeyError as error:
    print("missing setting:", error)''',
                "ضع داخل `try` أقل قدر ممكن من الأسطر. ولاحظ أيضاً أن `callable` المستخدمة كتلميح نوع هي دالة لا نوع. الاسم الصحيح للتلميح `Callable` من `collections.abc`.", prelude="payments"),
        whatif("سجل من هذا؟",
               ("وكيلان دون سجل ممرر", '''\
a, b = PaymentProxy(CashPayment(), 50), PaymentProxy(CashPayment(), 50)
a.pay(10)
print(len(a.log), len(b.log))''', "لكل وكيل قائمته، لأن الافتراضي `None`.", "payments"),
               ("سجل داخل الخدمة", '''\
service, audit = build_service()
service.config.payment_limit = 5
service.place_from_template("vegan", "O-1", "C", "R")
try:
    service.pay("O-1", "card")
except PermissionError as error:
    print(error)
print(audit.log)
AppConfig.reset()''', "الخدمة تنشئ وكيلاً جديداً لكل دفع ولا تحتفظ بسجله، فتضيع محاولة المنع. مرّر سجلاً مشتركاً إن أردت أثراً.", "app")),
        callout("trap", "الوكيل ينظم التدفق ولا يضمن الأمان وحده. من يملك الوسيلة مباشرة يستطيع تجاوز الحد."),
        check("الحد 50 والمبلغ 50. ماذا يحدث؟", ["يُدفع ويُسجَّل", "`PermissionError`"], 0, ["صحيح. الشرط `>` لا `>=`.", "المساواة مسموحة."]),
        practice("l8-out-07", "l8-out-08", "l8-wr-04", "l8-bug-05", "l8-bug-06", "l8-bug-07", "l8-q-07", "l8-q-08"),
    ),
    section(
        "lifecycle", "دورة حياة الطلب", 8, ["lifecycle"],
        "أن تعرف الإجراء المسموح في كل حالة، والفرق بين `status` و `_state`.",
        analogy("تتبع طرد", "الشاشة تعرض كلمة «في الطريق». أما ما يمكن فعله بالطرد الآن فيحدده المركز الذي يحمله. الكلمة للعرض، والمركز للسلوك.",
                ["الكلمة", "`status`: قيمة `Enum`"], ["المركز", "`_state`: كائن السلوك"]),
        table(["الحالة", "المسموح", "التالية"],
              ["created", "`confirm`، `cancel`", "confirmed، cancelled"], ["confirmed", "`start_preparing`، `cancel`", "preparing، cancelled"], ["preparing", "`mark_ready`", "ready"], ["ready", "`pick_up`", "picked_up"], ["picked_up", "`deliver`", "delivered"], ["delivered، cancelled", "لا شيء", "نهاية"]),
        p("الأصل `OrderState` يرفض **كل** الإجراءات، وكل حالة تعرّف المسموح فقط. هذا عكس `PlayerState` في المحاضرة السابقة، حيث الأصل يتجاهل."),
        trace("الرفض الموروث", '''\
class State:
    name = "?"

    def __init__(self, order):
        self.order = order

    def cancel(self):
        raise RuntimeError(f"cannot cancel in {self.order.state.name}")  #@no

class Created(State):
    name = "created"

    def confirm(self):
        self.order.state = Preparing(self.order)  #@go

    def cancel(self):
        self.order.state = None

class Preparing(State):
    name = "preparing"

class Order:
    def __init__(self):
        self.state = Created(self)

order = Order()
order.state.confirm()
try:
    order.state.cancel()  #@try
except RuntimeError as error:
    print(error)  #@p
''',
              ("go", 1, ["self.name"], "نسخة مختصرة: من created إلى preparing مباشرة."),
              ("try", 1, ["order.state.name", "'cancel' in vars(type(order.state))"], "الحالة الجديدة لم تعرّف `cancel` بنفسها."),
              ("no", 1, ["type(self).__name__"], "فوصلنا إلى نسخة الأصل، وهي ترفض."),
              ("p", 1, ["order.state.name"], "الحالة لم تتغير بعد الرفض.")),
        whatif("أين الخطر؟",
               ("أسندنا إلى `status` مباشرة", '''\
order = Order("O-1", "C", "R", (OrderItem("Tea", 1.0, 1),))
order.status = OrderStatus.DELIVERED
order.confirm()
print(order.status.value)''', "العرض تغيّر والسلوك بقي created، فقبل التأكيد.", "order"),
               ("سلّمنا طلباً غير مدفوع", '''\
order = Order("O-1", "C", "R", (OrderItem("Tea", 1.0, 1),))
for action in ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver"):
    getattr(order, action)()
print(order.status.value, order.paid)''', "لا توجد قاعدة تربط الدفع بالتسليم. قد يكون مقصوداً للدفع عند الاستلام، لكنه غير مذكور.", "order"),
               ("طلبان ببيانات متطابقة", '''\
def new():
    return Order("O-1", "C", "R", (OrderItem("Tea", 1.0, 1),))

print(new() == new())''', "المقارنة تشمل `_state`، وهما كائنان مختلفان.", "order")),
        check("طلب confirmed. أي نداء يُرفض؟", ["`cancel`", "`start_preparing`", "`mark_ready`"], 2,
              ["مسموح قبل التحضير.", "الخطوة التالية.", "صحيح. يلزم التحضير أولاً."]),
        practice("l8-out-05", "l8-out-06", "l8-wr-07", "l8-wr-08", "l8-wr-09", "l8-bug-08", "l8-q-09", "l8-q-10"),
    ),
    section(
        "service", "الخدمة تجمع القطع", 9, ["service"],
        "أن تتابع طلباً من القالب حتى التسليم، وتكتشف أين يبقى أثر بعد الفشل.",
        analogy("قائد أوركسترا", "لا يعزف أي آلة. يعرف من يبدأ ومتى، وإذا تعثر عازف لا يعلن انتهاء المقطوعة.",
                ["القائد", "`OrderService`"], ["العازفون", "التسعير والدفع والحالة والإشعار والتخزين"]),
        table(["الدالة", "الترتيب"],
              ["`place_order`", "مجموع ← تسعير ← طلب ← حفظ ← إشعار"], ["`pay`", "قراءة ← تحقق ← مصنع ← وكيل ← `paid` ← حفظ ← إشعار"], ["`transition`", "قراءة ← إجراء ← حفظ ← إشعار"]),
        code("العرض الكامل كما في المحاضرة", '''\
service, audit = build_service()
order = service.place_from_template("family", "O-1001", "C-7", "R-1")
print(f"order total: {order.total:.2f}")
print(service.pay("O-1001", "card"))
for action in ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver"):
    service.transition("O-1001", action)
try:
    service.transition("O-1001", "cancel")
except InvalidTransition as error:
    print("expected rejection:", error)
print("status:", order.status.value)
print("notifications:", len(audit.log))
print(audit.log[2])
''', prelude="app", source="demo.py، صفحة 10", note="7 إشعارات: إنشاء، ودفع، وخمسة انتقالات. المحاولة المرفوضة لا ترسل شيئاً."),
        p("حساب 28.56: البرغر 17 والبطاطا 6 = 23، وبعد خصم 10% يبقى 20.7. مع المشروب 4 يصبح 24.7. ثم + 2.5 = 27.2، ثم × 1.05 = 28.56."),
        erratum("`transition` تقبل أي اسم", "9",
                "الخدمة تستدعي `getattr(order, action)` دون قائمة مسموحة. اسم خاصية مثل `subtotal` يعطي `TypeError` غامضاً، واسم مثل `__repr__` يمر ويرسل إشعاراً كاذباً.",
                '''\
service, audit = build_service()
service.place_from_template("vegan", "O-1", "C", "R")
service.transition("O-1", "__repr__")
print(audit.log[-1])''',
                '''\
ACTIONS = {"confirm", "start_preparing", "mark_ready", "pick_up", "deliver", "cancel"}

class SafeService(OrderService):
    def transition(self, order_id, action):
        if action not in ACTIONS:
            raise ValueError(f"unknown action: {action}")
        return super().transition(order_id, action)

service, audit = build_service()
service.__class__ = SafeService
service.place_from_template("vegan", "O-1", "C", "R")
try:
    service.transition("O-1", "__repr__")
except ValueError as error:
    print(error)''',
                "القائمة البيضاء قبل `getattr` قاعدة عامة عندما يأتي الاسم من الخارج.", prelude="app"),
        whatif("إعدادات تصل وإعدادات لا تصل",
               ("غيّرنا الضريبة بعد البناء", '''\
service, audit = build_service()
AppConfig().tax_rate = 0.5
order = service.place_order("O-1", "C", "R", [OrderItem("Tea", 10.0, 1)])
print(order.total)
AppConfig.reset()''', "سلسلة التسعير أخذت الرقم 0.05 عند البناء. لم ترَ التغيير.", "app"),
               ("غيّرنا الحد بعد البناء", '''\
service, audit = build_service()
AppConfig().payment_limit = 5
service.place_order("O-1", "C", "R", [OrderItem("Tea", 10.0, 1)])
try:
    service.pay("O-1", "cash")
except PermissionError as error:
    print(error)
AppConfig.reset()''', "الخدمة تقرأ الحد من `self.config` عند كل دفع، فوصلها التغيير.", "app"),
               ("ألغينا طلباً مدفوعاً", '''\
service, audit = build_service()
order = service.place_from_template("vegan", "O-1", "C", "R")
service.pay("O-1", "cash")
service.transition("O-1", "cancel")
print(order.status.value, order.paid)''', "لا يوجد رد للمبلغ في المشروع. ميزة ناقصة يمكن أن تُسأل عنها.", "app")),
        callout("why", "اختبار الشريحة العمودية يمر بالطبقات كلها، فيكشف أخطاء التوصيل بين قطع سليمة. لا يغني عن اختبارات الوحدات، ولا تغني عنه."),
        check("فشل الدفع بسبب الحد. ماذا يجب أن يبقى؟", ["`paid=False` ودون إشعار دفع", "`paid=True` كي لا يعيد المحاولة"], 0,
              ["صحيح. الكود يغيّر `paid` بعد نجاح `proxy.pay` فقط.", "العميل لم يدفع."]),
        practice("l8-out-10", "l8-out-11", "l8-wr-10", "l8-wr-11", "l8-bug-09", "l8-bug-10", "l8-q-11", "l8-q-12"),
    ),
    section(
        "review", "ورقة المراجعة: المشروع كاملاً", 7, ["map", "domain", "pricing", "payments", "lifecycle", "service"],
        "أن تراجع الأنماط السبعة في صفحة واحدة.",
        table(["النمط", "علامته في الكود", "السؤال المتوقع"],
              ["Singleton", "`__new__` و `_instance`", "هل الكائنان واحد؟ وماذا بعد `reset`؟"],
              ["Factory", "قاموس دوال و `create(name)`", "ماذا يحدث لاسم مجهول؟"],
              ["Proxy", "واجهة الأصل نفسها مع فحص", "هل وصل النداء؟ وماذا في السجل؟"],
              ["Prototype", "`clone` و `deepcopy`", "هل تغيّر القالب؟"],
              ["Composite", "`sum(item.subtotal() ...)`", "المجموع مع خصومات متداخلة"],
              ["Decorator", "`super().total(...)` ثم تعديل", "أثر الترتيب"],
              ["State", "`change_state(X(self.order))`", "ما المسموح الآن؟"]),
        table(["إذا رأيت", "تذكّر"],
              ["`round` و `money`", "تقريبان مختلفان عند النصف"], ["`len(audit.log)`", "عدد النداءات لا الأسطر"], ["`subtotal >= free_over`", "المبلغ الأصلي"], ["`(x)`", "ليست `tuple`"], ["`status: X` في صنف", "تلميح لا قيمة"]),
        h("هل كل هذه الأنماط ضرورية؟"),
        p("هذه إجابة مقترحة منا لـ «مهمة 5»، وليست من نص المحاضرة. في هذا الحجم، Singleton هو الأسهل حذفاً: الخدمة تستقبل الإعدادات في مُنشئها أصلاً، فيكفي إنشاء كائن عادي في `build_service` وتمريره. ونتخلص من `reset` في الاختبارات. يعود ضرورياً إذا احتاجت أجزاء كثيرة لا يربطها مكان بناء واحد إلى الإعدادات نفسها، مع مراعاة أن حقن التبعية يبقى أوضح غالباً."),
        h("قبل أن تسلّم الورقة"),
        bullets("في أسئلة المشروع: حدد أولاً أي ملف يخص السؤال، وتجاهل الباقي.", "اكتب المبلغ بعد كل غلاف، والحالة بعد كل نداء.", "في أسئلة التصميم: اذكر ما **لا** يتغير، فهو فائدة النمط."),
        check("ما الجملة الصحيحة؟", ["الخدمة تحسب الضريبة بنفسها", "كل نمط يحل نوعاً واحداً من التغيّر", "المستودع يرسل الإشعارات"], 1,
              ["تفوّضها إلى التسعير.", "صحيح، وهي أول جملة في خلاصة المحاضرة.", "الخدمة تنسق ذلك."]),
    ),
]
