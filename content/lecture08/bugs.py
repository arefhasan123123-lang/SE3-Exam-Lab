"""تصحيح الأخطاء — المحاضرة 8."""

from ..helpers import t

BUGS = [
    dict(
        id="l8-bug-01", title="فاصلة مفقودة في القالب", category="أخطاء الصياغة", level=1, topics=["domain"], prelude="templates",
        goal="يُحمَّل الملف ويُسجَّل قالب الوجبة الخفيفة.",
        code='''\
def add_snack(registry: TemplateRegistry) -> None:
    items = (
        OrderItem("Tea", 1.0, 1),
        OrderItem("Cookie" 0.5, 4),  #!
    )
    registry.register(OrderTemplate("snack", items))
''',
        fix=[('"Cookie" 0.5', '"Cookie", 0.5')],
        demo='registry = default_templates()\nadd_snack(registry)\nprint(registry.names)', shows="SyntaxError",
        explain=["بين نص ورقم يجب أن توجد فاصلة أو عملية. الرسالة تقترح السبب: `Perhaps you forgot a comma?`.", "انتبه: لو كان الاثنان نصين متجاورين مثل `\"a\" \"b\"` لجمعهما Python بصمت دون خطأ."],
        rubric=["تحديد السطر", "إضافة الفاصلة"],
        tests=[t("القالب", 'r = default_templates(); add_snack(r); s = r.get("snack")\nequal([i.describe() for i in s.items], ["Tea x1", "Cookie x4"], "العناصر"); equal(sum(i.subtotal() for i in s.items), 3.0, "المجموع")')],
    ),
    dict(
        id="l8-bug-02", title="وجبة بعنصر واحد", category="أخطاء وقت التنفيذ", level=1, topics=["domain"], prelude="items",
        goal="وجبة فيها طبق واحد تعطي سعره بعد الخصم.",
        code='''\
def solo_meal(name: str, price: float) -> Combo:
    dish = OrderItem(name, price, 1)
    return Combo(f"Solo {name}", (dish), discount_rate=0.5)  #!
''',
        fix=[("(dish), discount_rate", "(dish,), discount_rate")],
        demo='meal = solo_meal("Soup", 4.0)\nprint(meal.name)\nprint(meal.subtotal())', shows="Solo Soup\nTypeError: 'OrderItem' object is not iterable",
        explain=["القوسان لا يصنعان `tuple`. الفاصلة هي التي تصنعها: `(dish,)`.", "الإنشاء نجح لأن `if not self.items` لا تفحص النوع، وتأخر الخطأ حتى `subtotal`."],
        rubric=["فاصلة `tuple`", "تفسير تأخر الخطأ"],
        tests=[t("السعر", 'm = solo_meal("Soup", 4.0); equal((m.subtotal(), m.describe()), (2.0, "Solo Soup (1 items, -50%)"), "الوجبة")')],
    ),
    dict(
        id="l8-bug-03", title="تعديل عنصر مجمّد", category="أخطاء وقت التنفيذ", level=2, topics=["domain"], prelude="items",
        goal="تعيد الدالة عنصراً بكمية مضاعفة، والأصل لا يتغير.",
        code='''\
def doubled(item: OrderItem) -> OrderItem:
    item.quantity *= 2  #!
    return item  #~
''',
        fix=[("    item.quantity *= 2\n    return item\n", "    return OrderItem(item.name, item.unit_price, item.quantity * 2)\n")],
        alternatives=['''\
from dataclasses import replace


def doubled(item):
    return replace(item, quantity=item.quantity * 2)
'''],
        demo='tea = OrderItem("Tea", 1.0, 2)\nprint(doubled(tea).quantity, tea.quantity)', shows="FrozenInstanceError: cannot assign to field 'quantity'",
        explain=["`frozen=True` تمنع الإسناد إلى الحقول بعد الإنشاء. للتغيير ننشئ كائناً جديداً، يدوياً أو بـ `dataclasses.replace`.", "`replace` تعيد تشغيل `__post_init__`، فيبقى التحقق فعالاً."],
        rubric=["معنى `frozen`", "كائن جديد بدل التعديل", "عدم حذف `frozen` لحل المشكلة"],
        tests=[t("نسخة جديدة", 'tea = OrderItem("Tea", 1.0, 2); d = doubled(tea)\nequal((d.quantity, d.name, d.unit_price, tea.quantity), (4, "Tea", 1.0, 2), "العنصران")'), t("ما زال مجمّداً", 'from dataclasses import FrozenInstanceError\ndef change(): doubled(OrderItem("Tea", 1.0, 1)).quantity = 5\nraises(FrozenInstanceError, change)')],
    ),
    dict(
        id="l8-bug-04", title="ضريبة تنسى التوصيل", category="أخطاء منطقية", level=2, topics=["pricing"], prelude="pricing",
        goal="تُحسب الضريبة على ناتج الأغلفة الداخلية كاملاً.",
        code='''\
class CityTax(PricingDecorator):
    def __init__(self, wrapped: Pricing, rate: float) -> None:
        super().__init__(wrapped)
        self.rate = rate

    def total(self, subtotal: float) -> float:
        return money(super().total(subtotal) + subtotal * self.rate)  #!
''',
        fix=[("super().total(subtotal) + subtotal * self.rate", "super().total(subtotal) * (1 + self.rate)")],
        demo='price = CityTax(DeliveryFee(BasePrice(), 10), 0.1)\nprint(price.total(100), CityTax(BasePrice(), 0.1).total(100))', shows="120.0 110.0",
        explain=["مع الأساس وحده الناتج صحيح (110). الخطأ يظهر عندما يوجد غلاف آخر في الداخل: الصحيح 110 × 1.1 = 121.", "المعامل `subtotal` هو المبلغ الأصلي، لا ناتج الداخل. اختبر كل غلاف وهو يلفّ غلافاً آخر."],
        rubric=["التمييز بين `subtotal` وناتج الداخل", "اختبار التكديس"],
        tests=[t("مع أغلفة", 'equal(CityTax(DeliveryFee(BasePrice(), 10), 0.1).total(100), 121.0, "مع التوصيل"); equal(CityTax(Discount(BasePrice(), 0.5), 0.1).total(100), 55.0, "مع الخصم")'), t("وحده", 'equal(CityTax(BasePrice(), 0.1).total(100), 110.0, "الأساس")')],
    ),
    dict(
        id="l8-bug-05", title="مصنع يخفي سبب الفشل", category="الاستثناءات", level=3, topics=["payments"], prelude="payments",
        goal="الاسم المجهول وحده يعطي `unknown payment method`. أي خطأ داخل البناء يصل كما هو.",
        code='''\
class ClearFactory(PaymentFactory):
    def create(self, name: str) -> PaymentMethod:
        try:
            return self._builders[name]()  #!
        except KeyError as exc:  #~
            raise ValueError(f"unknown payment method: {name}") from exc
''',
        fix=[('''\
        try:
            return self._builders[name]()
        except KeyError as exc:
            raise ValueError(f"unknown payment method: {name}") from exc
''', '''\
        try:
            builder = self._builders[name]
        except KeyError as exc:
            raise ValueError(f"unknown payment method: {name}") from exc
        return builder()
''')],
        alternatives=['''\
class ClearFactory(PaymentFactory):
    def create(self, name):
        if name not in self._builders:
            raise ValueError(f"unknown payment method: {name}")
        return self._builders[name]()
'''],
        demo='''\
settings = {}
factory = ClearFactory()
factory.register("wallet", lambda: CardPayment(settings["last4"]))
try:
    factory.create("wallet")
except (ValueError, KeyError) as error:
    print(type(error).__name__, error)''', shows="ValueError unknown payment method: wallet",
        explain=["الوسيلة مسجلة، والمشكلة الحقيقية إعداد ناقص اسمه `last4`. الرسالة ترسل المبرمج إلى المكان الخطأ.", "ضع داخل `try` السطر الذي تتوقع منه الاستثناء وحده. هذا الخلل موجود في كود المحاضرة نفسه."],
        rubric=["فصل البحث عن الاستدعاء", "تضييق `try`", "بقاء رسالة الاسم المجهول"],
        tests=[
            t("الخطأ الداخلي يصل", 'f = ClearFactory(); f.register("w", lambda: {}["last4"])\ntry:\n    f.create("w"); raise AssertionError("كان يجب أن يصل خطأ")\nexcept KeyError as error:\n    equal(error.args[0], "last4", "المفتاح الناقص")'),
            t("المجهول والمعروف", 'raises(ValueError, ClearFactory().create, "visa"); assert "card" in ClearFactory().create("card").pay(1)'),
        ],
    ),
    dict(
        id="l8-bug-06", title="سجل واحد لكل الوكلاء", category="المراجع والنسخ", level=2, topics=["payments"], prelude="payments",
        goal="لكل وكيل سجل خاص به ما لم نمرر سجلاً مشتركاً.",
        code='''\
class LoggedProxy(PaymentProxy):
    def __init__(self, method: PaymentMethod, limit: float, log: list[str] = []) -> None:  #!
        super().__init__(method, limit, log)
''',
        fix=[("log: list[str] = []) -> None:", "log: list[str] | None = None) -> None:")],
        demo='a, b = LoggedProxy(CashPayment(), 50), LoggedProxy(CashPayment(), 50)\na.pay(10)\nprint(b.log)', shows="['authorized 10.00']",
        explain=["القيمة الافتراضية تُنشأ مرة واحدة عند تعريف الدالة، فكل وكيل بلا سجل يشارك القائمة نفسها.", "كود المحاضرة تجنب ذلك: `log if log is not None else []`. ولم يكتب `log or []`، لأن قائمة فارغة ممررة عمداً ستُستبدل."],
        rubric=["القيمة الافتراضية القابلة للتعديل", "`None` ثم إنشاء قائمة", "دعم السجل المشترك"],
        tests=[t("الاستقلال", 'a, b = LoggedProxy(CashPayment(), 50), LoggedProxy(CashPayment(), 50); a.pay(10); equal((len(a.log), len(b.log)), (1, 0), "السجلان")'), t("سجل مشترك", 'log = []; a, b = LoggedProxy(CashPayment(), 50, log), LoggedProxy(CashPayment(), 50, log); a.pay(1); b.pay(2); equal(len(log), 2, "المشترك")')],
    ),
    dict(
        id="l8-bug-07", title="حد صفر يعني بلا حد!", category="الشروط والقيم", level=2, topics=["payments"], prelude="payments",
        goal="الحد صفر يمنع كل دفع، و `None` تعني عدم وجود حد.",
        code='''\
class OptionalLimit:
    def __init__(self, method: PaymentMethod, limit: float | None) -> None:
        self.method = method
        self.limit = limit

    def pay(self, amount: float) -> str:
        if self.limit and amount > self.limit:  #!
            raise PermissionError("above the limit")
        return self.method.pay(amount)
''',
        fix=[("if self.limit and amount", "if self.limit is not None and amount")],
        demo='''\
frozen_account = OptionalLimit(CashPayment(), 0)
try:
    print(frozen_account.pay(900))
except PermissionError as error:
    print("refused:", error)''', shows="cash on delivery: $900.00",
        explain=["الصفر قيمة خاطئة منطقياً، فاختفى الشرط مع حساب مجمّد حده صفر.", "`if x` تسأل «هل القيمة غير فارغة وغير صفر؟». إذا كان سؤالك «هل حُددت؟» فاكتب `is not None`."],
        rubric=["كشف قيمة الصفر", "`is not None`", "اختبار الحد صفر"],
        tests=[t("الحد صفر", 'raises(PermissionError, OptionalLimit(CashPayment(), 0).pay, 1)'), t("بلا حد وحد عادي", 'assert "900" in OptionalLimit(CashPayment(), None).pay(900); assert "50" in OptionalLimit(CashPayment(), 50).pay(50); raises(PermissionError, OptionalLimit(CashPayment(), 50).pay, 51)')],
    ),
    dict(
        id="l8-bug-08", title="حالة بلا اسم", category="الوراثة والتجريد", level=2, topics=["lifecycle"], prelude="order",
        goal="يمكن تعليق الطلب المؤكد ثم إلغاؤه.",
        code='''\
class OnHoldState(OrderState):
    status: OrderStatus.CONFIRMED  #!

    def cancel(self) -> None:
        self.order.change_state(CancelledState(self.order))
''',
        fix=[("status: OrderStatus.CONFIRMED", "status = OrderStatus.CONFIRMED")],
        demo='order = Order("O-1", "C", "R", (OrderItem("Tea", 1.0, 1),))\norder.change_state(OnHoldState(order))\nprint(order.status.value)', shows="AttributeError: 'OnHoldState' object has no attribute 'status'",
        explain=["النقطتان تكتبان **تلميح نوع** ولا تنشئان خاصية. `=` هي التي تنشئها.", "الصنف الأب فيه `status: OrderStatus` بلا قيمة أيضاً: وعد لا تنفيذ. وليس `@abstractmethod`، فلا يمنع Python إنشاء حالة ناقصة، ويظهر الخطأ عند أول `change_state`."],
        rubric=["التمييز بين `:` و `=`", "دور `status` في `change_state`"],
        tests=[t("التعليق ثم الإلغاء", 'o = Order("O-1", "C", "R", (OrderItem("Tea", 1.0, 1),)); o.confirm(); o.change_state(OnHoldState(o)); equal(o.status.value, "confirmed", "الحالة")\nraises(InvalidTransition, o.deliver); o.cancel(); equal(o.status.value, "cancelled", "بعد الإلغاء")')],
    ),
    dict(
        id="l8-bug-09", title="مدفوع قبل الدفع", category="ترتيب التعليمات", level=2, topics=["service"], prelude="app",
        goal="الطلب يصبح مدفوعاً فقط إذا نجح الدفع.",
        code='''\
class HastyService(OrderService):
    def pay(self, order_id: str, method: str) -> str:
        order = self.repository.get(order_id)
        if order.paid:
            raise ValueError("order is already paid")
        order.paid = True  #!
        self.repository.save(order)
        proxy = PaymentProxy(self.payments.create(method), self.config.payment_limit)
        return proxy.pay(order.total)  #~
''',
        fix=[('''\
        order.paid = True
        self.repository.save(order)
        proxy = PaymentProxy(self.payments.create(method), self.config.payment_limit)
        return proxy.pay(order.total)
''', '''\
        proxy = PaymentProxy(self.payments.create(method), self.config.payment_limit)
        receipt = proxy.pay(order.total)
        order.paid = True
        self.repository.save(order)
        return receipt
''')],
        demo='''\
service, audit = build_service()
service.__class__ = HastyService
service.place_from_template("vegan", "O-1", "C", "R")
try:
    service.pay("O-1", "visa")
except ValueError as error:
    print(error)
print(service.repository.get("O-1").paid)''', shows="unknown payment method: visa\nTrue",
        explain=["فشل الدفع بعد أن سجلنا نجاحه. العميل لن يستطيع المحاولة ثانية: `order is already paid`.", "الترتيب الآمن: العملية التي قد تفشل أولاً، ثم تسجيل نتيجتها."],
        rubric=["الترتيب: دفع ثم تسجيل", "حفظ الإيصال وإعادته", "اختبار الفشل بأنواعه"],
        tests=[
            t("الفشل لا يغيّر", 'AppConfig.reset(); s, a = build_service(); s.__class__ = HastyService; s.place_from_template("vegan", "O", "C", "R")\nraises(ValueError, s.pay, "O", "visa"); equal(s.repository.get("O").paid, False, "وسيلة مجهولة")\ns.config.payment_limit = 1.0; raises(PermissionError, s.pay, "O", "card"); equal(s.repository.get("O").paid, False, "فوق الحد"); AppConfig.reset()'),
            t("النجاح", 'AppConfig.reset(); s, a = build_service(); s.__class__ = HastyService; s.place_from_template("vegan", "O", "C", "R")\nequal(s.pay("O", "cash"), "cash on delivery: $12.60", "الإيصال"); equal(s.repository.get("O").paid, True, "paid"); raises(ValueError, s.pay, "O", "cash")'),
        ],
    ),
    dict(
        id="l8-bug-10", title="حذف أثناء المرور", category="أخطاء وقت التنفيذ", level=2, topics=["service"], prelude="app",
        goal="تحذف الدالة الطلبات الملغاة وتعيد عددها.",
        code='''\
class CleanRepository(InMemoryOrderRepository):
    def purge_cancelled(self) -> int:
        removed = 0
        for order_id, order in self._orders.items():  #!
            if order.status is OrderStatus.CANCELLED:
                del self._orders[order_id]  #~
                removed += 1
        return removed
''',
        fix=[("in self._orders.items():", "in list(self._orders.items()):")],
        alternatives=['''\
class CleanRepository(InMemoryOrderRepository):
    def purge_cancelled(self):
        kept = {key: order for key, order in self._orders.items() if order.status is not OrderStatus.CANCELLED}
        removed = len(self._orders) - len(kept)
        self._orders = kept
        return removed
'''],
        demo='''\
repo = CleanRepository()
for key in "abc":
    order = Order(key, "C", "R", (OrderItem("Tea", 1.0, 1),))
    order.cancel()
    repo.save(order)
print(repo.purge_cancelled(), repo.list())''', shows="RuntimeError: dictionary changed size during iteration",
        explain=["لا يمكن تغيير حجم القاموس أثناء المرور عليه. `list(...)` تأخذ لقطة نمر عليها ونحذف من الأصل.", "إذا كان الملغى هو العنصر الأخير وحده فقد لا يظهر الخطأ. لذلك اختبر أكثر من موضع."],
        rubric=["تفسير الرسالة", "المرور على نسخة", "اختبار عدة مواضع"],
        tests=[
            t("الحذف", 'r = CleanRepository()\nfor key in "abcd":\n    o = Order(key, "C", "R", (OrderItem("Tea", 1.0, 1),)); r.save(o)\n    if key in "acd": o.cancel()\nequal((r.purge_cancelled(), [o.order_id for o in r.list()]), (3, ["b"]), "بعد الحذف")\nequal(r.purge_cancelled(), 0, "مرة ثانية")'),
        ],
    ),
    dict(
        id="l8-bug-11", title="خدمة تسأل عن النوع", category="تطبيق نمط", level=1, topics=["domain", "service"], prelude="items",
        goal="المجموع يشمل كل العناصر، ومنها أي نوع جديد يطبق `LineItem`.",
        code='''\
def subtotal_of(items) -> float:
    total = 0.0
    for item in items:
        if isinstance(item, OrderItem):  #!
            total += item.unit_price * item.quantity  #~
    return round(total, 2)
''',
        fix=[('''\
        if isinstance(item, OrderItem):
            total += item.unit_price * item.quantity
''', '''\
        total += item.subtotal()
''')],
        demo='tea = OrderItem("Tea", 2.0, 1)\nprint(subtotal_of([tea, Combo("Two teas", (tea, tea))]))', shows="2.0",
        explain=["الوجبة تُتجاهل بصمت لأنها ليست `OrderItem`. فائدة Composite أن السؤال عن النوع غير ضروري.", "إضافة `elif isinstance(item, Combo)` تصلح هذا المثال فقط، وتعود المشكلة مع أول نوع جديد."],
        rubric=["استخدام العقد المشترك", "عدم إضافة فرع نوع جديد"],
        tests=[
            t("وجبات وعناصر", 'tea = OrderItem("Tea", 2.0, 1); equal(subtotal_of([tea, Combo("Two", (tea, tea), 0.5)]), 4.0, "المجموع"); equal(subtotal_of([]), 0, "فارغ")'),
            t("نوع جديد", 'class Gift:\n    def subtotal(self): return 1.5\n    def describe(self): return "gift"\nequal(subtotal_of([Gift(), OrderItem("Tea", 2.0, 2)]), 5.5, "نوع يطبق العقد")'),
        ],
    ),
    dict(
        id="l8-bug-12", title="إعدادات التُقطت مبكراً", category="تصميم وطبقات", level=3, topics=["map", "service"], prelude="app",
        goal="الملخص يعكس الإعدادات الحالية دائماً، حتى بعد `reset` في الاختبارات.",
        code='''\
class PriceSummary:
    config = AppConfig()  #!

    def line(self) -> str:
        return f"tax {self.config.tax_rate:.0%}, fee {self.config.delivery_fee}"  #~
''',
        fix=[('''\
    config = AppConfig()

    def line(self) -> str:
        return''', '''\
    def __init__(self, config: AppConfig | None = None) -> None:
        self.config = config or AppConfig()

    def line(self) -> str:
        return''')],
        alternatives=['''\
class PriceSummary:
    def line(self):
        config = AppConfig()
        return f"tax {config.tax_rate:.0%}, fee {config.delivery_fee}"
'''],
        demo='''\
AppConfig.reset()
AppConfig().tax_rate = 0.2
print(PriceSummary().line())
AppConfig.reset()''', shows="tax 5%, fee 2.5",
        explain=["جسم الصنف يُنفَّذ مرة واحدة عند تعريفه، فحفظ الكائن القديم إلى الأبد. بعد `reset` صار في البرنامج كائنا إعدادات.", "اطلب الإعدادات عند الحاجة، أو مررها إلى المُنشئ كما تقترح المحاضرة (Dependency Injection)."],
        rubric=["زمن تنفيذ جسم الصنف", "تأجيل الطلب أو حقن التبعية", "اختبار بعد `reset`"],
        tests=[t("بعد reset", 'AppConfig.reset(); AppConfig().tax_rate = 0.2; AppConfig().delivery_fee = 1.0; equal(PriceSummary().line(), "tax 20%, fee 1.0", "الملخص")\nAppConfig.reset(); equal(PriceSummary().line(), "tax 5%, fee 2.5", "بعد reset ثانية")')],
    ),
]
