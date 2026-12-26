"""كتابة وتعديل الأكواد — المحاضرة 8."""

from ..helpers import t

WRITING = [
    dict(
        id="l8-wr-01", title="قالب الفطور", kind="إضافة دالة", level=1, topics=["domain"], prelude="templates",
        prompt=["من «مهمة 3»: أضف قالباً باسم `breakfast` يحتوي مشروباً وطبقاً، وتأكد أن تعديل نسخة لا يغيّر القالب."],
        requirements=["`add_breakfast(registry)` تسجل القالب ولا تعيد شيئاً.", "المحتوى: وجبة `Combo` باسم `Breakfast` بخصم 20%، فيها `Eggs` بسعر 4.0 وكمية 1، و `Tea` بسعر 1.0 وكمية 1.", "الملاحظة `note` هي `morning`."],
        hints=["انظر كيف يُسجَّل قالب `vegan`: وجبة واحدة داخل `tuple`.", "`tuple` بعنصر واحد يحتاج فاصلة: `(combo,)`."],
        starter='''\
def add_breakfast(registry: TemplateRegistry) -> None:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
def add_breakfast(registry: TemplateRegistry) -> None:
    meal = Combo("Breakfast", (OrderItem("Eggs", 4.0, 1), OrderItem("Tea", 1.0, 1)), discount_rate=0.20)
    registry.register(OrderTemplate("breakfast", (meal,), note="morning"))
''',
        explain=["المجموع 5.0، وبعد الخصم 4.0.", "لم نكتب أي كود للنسخ: `registry.get` تستدعي `clone` العميقة. هذا هو تعاون Prototype مع Composite المذكور في المحاضرة."],
        rubric=["`Combo` داخل القالب", "فاصلة `tuple`", "الخصم على الوجبة", "التسجيل في السجل"],
        tests=[
            t("المحتوى", 'r = default_templates(); add_breakfast(r); b = r.get("breakfast")\nequal((len(b.items), b.note, b.items[0].name), (1, "morning", "Breakfast"), "القالب")\nequal(b.items[0].subtotal(), 4.0, "السعر بعد الخصم")\nequal([i.describe() for i in b.items[0].items], ["Eggs x1", "Tea x1"], "العناصر")'),
            t("النسخة مستقلة والقوالب القديمة باقية", 'r = default_templates(); add_breakfast(r); b = r.get("breakfast"); b.items = (); b.note = "x"\nequal((len(r.get("breakfast").items), r.get("breakfast").note), (1, "morning"), "القالب بعد تعديل النسخة")\nequal(r.names, ["breakfast", "family", "office", "vegan"], "names")'),
        ],
    ),
    dict(
        id="l8-wr-02", title="قسيمة بمبلغ ثابت", kind="تطبيق نمط", level=1, topics=["pricing"], prelude="pricing",
        prompt=["أضف غلاف تسعير يخصم مبلغاً ثابتاً بدل نسبة."],
        requirements=["`Coupon(wrapped, amount)` تطرح المبلغ من ناتج الداخل.", "الناتج لا يقل عن صفر، ومقرّب بـ `money`.", "مبلغ سالب يرفع `ValueError` عند الإنشاء.", "تعمل في أي موضع من السلسلة."],
        hints=["انسخ شكل `Tax`: مُنشئ يتحقق، ودالة `total` تستدعي `super().total`.", "`max(0, ...)` تمنع السالب."],
        starter='''\
class Coupon(PricingDecorator):
    # أكمل الصنف
    pass
''',
        solution='''\
class Coupon(PricingDecorator):
    def __init__(self, wrapped: Pricing, amount: float) -> None:
        super().__init__(wrapped)
        if amount < 0:
            raise ValueError("amount cannot be negative")
        self.amount = amount

    def total(self, subtotal: float) -> float:
        return money(max(0.0, super().total(subtotal) - self.amount))
''',
        explain=["نفوّض أولاً ثم نعدّل الناتج، كبقية أغلفة الملف.", "موضع القسيمة قرار محاسبي: قبل التوصيل قد تصبح الوجبة مجانية ويبقى التوصيل، وبعده تغطي الاثنين."],
        rubric=["التفويض", "منع السالب", "`money`", "التحقق في المُنشئ"],
        tests=[
            t("الطرح والحد الأدنى", 'equal(Coupon(BasePrice(), 5).total(20), 15.0, "طرح")\nequal(Coupon(BasePrice(), 50).total(20), 0.0, "لا سالب")\nequal(Coupon(BasePrice(), 0.005).total(1), 1.0, "التقريب")'),
            t("الموضع", 'equal(DeliveryFee(Coupon(BasePrice(), 30), 2.5).total(20), 2.5, "قبل التوصيل")\nequal(Coupon(DeliveryFee(BasePrice(), 2.5), 30).total(20), 0.0, "بعد التوصيل")'),
            t("التحقق", 'raises(ValueError, Coupon, BasePrice(), -1); raises(ValueError, Coupon(BasePrice(), 1).total, -5)'),
        ],
    ),
    dict(
        id="l8-wr-03", title="قناة Push من الإعدادات", kind="تغيير سلوك", level=2, topics=["service", "map"], prelude="notifications",
        prompt=["من «مهمة 1»: أضف قناة Push تُفعَّل من قائمة القنوات. كم ملفاً تعدّل؟"],
        requirements=["`PushDecorator` تضيف `[push] <subject>: <message>` بعد نتيجة الداخل.", "`build_pipeline(channels)` تضيف القنوات **بترتيب القائمة**، وتغلّف الناتج بـ `AuditDecorator`.", "تدعم `email` و `sms` و `push`. الاسم المجهول يرفع `ValueError`."],
        hints=["قاموس من الاسم إلى الغلاف بدل سلسلة `if`.", "ابدأ من `ConsoleNotifier()` وأعد إسناد المتغير داخل الحلقة.", "تحقق من الاسم قبل استخدامه: `if name not in CHANNELS`."],
        starter='''\
# أضف الغلاف الجديد هنا


def build_pipeline(channels: tuple[str, ...]) -> AuditDecorator:
    return build_notifier(channels)
''',
        solution='''\
class PushDecorator(NotifierDecorator):
    def send(self, subject: str, message: str) -> list[str]:
        return super().send(subject, message) + [f"[push] {subject}: {message}"]


CHANNELS = {"email": EmailDecorator, "sms": SMSDecorator, "push": PushDecorator}


def build_pipeline(channels: tuple[str, ...]) -> AuditDecorator:
    notifier: Notifier = ConsoleNotifier()
    for name in channels:
        if name not in CHANNELS:
            raise ValueError(f"unknown channel: {name}")
        notifier = CHANNELS[name](notifier)
    return AuditDecorator(notifier)
''',
        explain=["جواب المهمة: ملفان، `notifications.py` للصنف والبناء و `config.py` للقائمة. ولا نعدّل `OrderService`.", "`build_notifier` الأصلية تتجاهل الأسماء المجهولة وتثبّت الترتيب: البريد قبل SMS مهما كان ترتيب القائمة. لذلك خطأ إملائي في الإعدادات يمر بصمت."],
        rubric=["غلاف بالعقد نفسه", "قاموس بدل الشروط", "احترام الترتيب", "رفض المجهول"],
        tests=[
            t("كل القنوات بالترتيب", 'lines = build_pipeline(("push", "email", "sms")).send("O", "m")\nequal(lines, ["[console] O: m", "[push] O: m", "[email] O: m", "[sms] O: m"], "send")'),
            t("التدقيق وقائمة فارغة", 'n = build_pipeline(()); equal(n.send("O", "m"), ["[console] O: m"], "بلا قنوات"); equal(n.log, ["O: m"], "log")'),
            t("اسم مجهول", 'raises(ValueError, build_pipeline, ("email", "fax"))'),
        ],
    ),
    dict(
        id="l8-wr-04", title="محفظة لها رصيد", kind="تطبيق نمط", level=2, topics=["payments"], prelude="payments",
        prompt=["من «مهمة 2»: أضف وسيلة دفع بالمحفظة وسجّلها في المصنع، مع بقاء حد الوكيل فعالاً."],
        requirements=["`WalletPayment(balance)`: الدفع ينقص `balance` ويعيد `wallet: paid $X.XX, left $Y.YY`.", "رصيد غير كافٍ أو مبلغ غير موجب: `ValueError`، والرصيد لا يتغير.", "`with_wallet(wallet)` تعيد `PaymentFactory` فيها الوسيلة `wallet`، وكل `create(\"wallet\")` تعيد **المحفظة نفسها**."],
        hints=["افحص كل الشروط قبل إنقاص الرصيد.", "التسجيل يحتاج دالة لا كائناً: `lambda: wallet`.", "لو كتبت `lambda: WalletPayment(...)` لبدأ كل دفع برصيد جديد."],
        starter='''\
class WalletPayment:
    def __init__(self, balance: float) -> None:
        self.balance = balance

    # أكمل


def with_wallet(wallet: WalletPayment) -> PaymentFactory:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
class WalletPayment:
    def __init__(self, balance: float) -> None:
        self.balance = balance

    def pay(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            raise ValueError("insufficient balance")
        self.balance = round(self.balance - amount, 2)
        return f"wallet: paid ${amount:.2f}, left ${self.balance:.2f}"


def with_wallet(wallet: WalletPayment) -> PaymentFactory:
    factory = PaymentFactory()
    factory.register("wallet", lambda: wallet)
    return factory
''',
        explain=["البطاقة والنقد بلا حالة، فإنشاؤهما في كل مرة لا يضر. المحفظة لها رصيد، فيجب أن يعيد المصنع الكائن نفسه.", "الوكيل لا يعرف أن الوسيلة تغيّرت. فوق الحد لا يصل النداء إلى المحفظة ولا ينقص رصيدها."],
        rubric=["تطبيق `pay`", "الفحص قبل التعديل", "تسجيل دالة", "مشاركة المحفظة"],
        tests=[
            t("الدفع والرصيد", 'w = WalletPayment(30); equal(w.pay(12.5), "wallet: paid $12.50, left $17.50", "الإيصال")\nraises(ValueError, w.pay, 20); raises(ValueError, w.pay, 0); equal(w.balance, 17.5, "الرصيد بعد الرفض")\nequal(w.pay(17.5), "wallet: paid $17.50, left $0.00", "كل الرصيد")'),
            t("المصنع يشارك المحفظة", 'w = WalletPayment(30); f = with_wallet(w); f.create("wallet").pay(10); f.create("wallet").pay(10)\nequal(w.balance, 10, "الرصيد")\nassert "card" in f.create("card").pay(1), "الوسائل القديمة باقية"'),
            t("الوكيل يمنع قبل المحفظة", 'w = WalletPayment(100); p = PaymentProxy(with_wallet(w).create("wallet"), limit=20)\nraises(PermissionError, p.pay, 50); equal((w.balance, len(p.log)), (100, 1), "بعد المنع")'),
        ],
    ),
    dict(
        id="l8-wr-05", title="سلسلة تسعير من وصف", kind="إكمال دالة", level=3, topics=["pricing", "map"], prelude="pricing",
        prompt=["نريد تغيير ترتيب الخصم والرسوم والضريبة من الإعدادات دون لمس الكود."],
        requirements=["`build_pricing(steps)`: `steps` قائمة أزواج مثل `[(\"discount\", 0.1), (\"fee\", 2.5), (\"tax\", 0.05)]`، وأول زوج يُطبَّق أولاً على المبلغ.", "الأنواع: `discount` و `fee` و `tax`. غير ذلك `ValueError`.", "`explain_total(steps, subtotal)` تعيد قائمة المبالغ بعد كل خطوة، وتبدأ بالمبلغ الأساسي."],
        hints=["أول من يُطبَّق هو الأقرب إلى الأساس، فابنِ من الداخل إلى الخارج في حلقة عادية.", "`explain_total` يمكن أن تستخدم `build_pricing(steps[:n])` لكل `n`.", "القيم غير الصالحة ترفضها المُنشئات نفسها."],
        starter='''\
def build_pricing(steps: list[tuple[str, float]]) -> Pricing:
    # اكتب جسم الدالة
    pass


def explain_total(steps: list[tuple[str, float]], subtotal: float) -> list[float]:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
WRAPPERS = {"discount": Discount, "fee": DeliveryFee, "tax": Tax}


def build_pricing(steps: list[tuple[str, float]]) -> Pricing:
    pricing: Pricing = BasePrice()
    for kind, value in steps:
        if kind not in WRAPPERS:
            raise ValueError(f"unknown pricing step: {kind}")
        pricing = WRAPPERS[kind](pricing, value)
    return pricing


def explain_total(steps: list[tuple[str, float]], subtotal: float) -> list[float]:
    return [build_pricing(steps[:count]).total(subtotal) for count in range(len(steps) + 1)]
''',
        alternatives=['''\
def build_pricing(steps):
    pricing = BasePrice()
    for kind, value in steps:
        if kind == "discount":
            pricing = Discount(pricing, value)
        elif kind == "fee":
            pricing = DeliveryFee(pricing, value)
        elif kind == "tax":
            pricing = Tax(pricing, value)
        else:
            raise ValueError(kind)
    return pricing

def explain_total(steps, subtotal):
    build_pricing(steps)
    layer, amounts = build_pricing(steps), []
    while True:
        amounts.append(layer.total(subtotal))
        if not hasattr(layer, "wrapped"):
            return amounts[::-1]
        layer = layer.wrapped
'''],
        explain=["ترتيب القائمة هو ترتيب **التطبيق**، بينما الكتابة المتداخلة `Tax(Fee(Discount(...)))` تعرضه معكوساً. القائمة أوضح لمن يكتب الإعدادات.", "`explain_total` هي طريقة حل أسئلة الخرج نفسها: ناتج مقرّب بعد كل غلاف."],
        rubric=["البناء من الداخل", "رفض النوع المجهول", "المبلغ الأساسي أول عنصر", "عدم تكرار الحسابات يدوياً"],
        tests=[
            t("نقطة التحقق 1", 'a = [("discount", 0.1), ("fee", 2.5), ("tax", 0.05)]; b = [("fee", 2.5), ("discount", 0.1), ("tax", 0.05)]\nequal((build_pricing(a).total(20.0), build_pricing(b).total(20.0)), (21.53, 21.26), "الترتيبان")'),
            t("الشرح خطوة خطوة", 'equal(explain_total([("discount", 0.1), ("fee", 2.5), ("tax", 0.05)], 20.0), [20.0, 18.0, 20.5, 21.53], "المبالغ")\nequal(explain_total([], 7), [7.0], "بلا خطوات")'),
            t("المدخلات الخاطئة", 'raises(ValueError, build_pricing, [("gift", 1)]); raises(ValueError, build_pricing, [("tax", 1.5)]); raises(ValueError, build_pricing([]).total, -1)'),
        ],
    ),
    dict(
        id="l8-wr-06", title="فاتورة المطبخ", kind="إكمال دوال", level=2, topics=["domain"], prelude="items",
        prompt=["المطبخ لا يهتم بالوجبات ولا بالخصومات. يريد الكميات النهائية لكل طبق."],
        requirements=["`kitchen_list(items)` تعيد قاموساً من اسم الطبق إلى مجموع كمياته، مع فتح الوجبات المتداخلة مهما كان عمقها.", "الطبق المكرر في أماكن مختلفة تُجمع كمياته.", "العناصر الأصلية لا تتغير."],
        hints=["الدالة تستدعي نفسها عندما تجد وجبة: `kitchen_list(item.items)`.", "كيف تميّز الوجبة؟ لها خاصية `items`.", "`totals[name] = totals.get(name, 0) + quantity`."],
        starter='''\
def kitchen_list(items) -> dict[str, int]:
    totals: dict[str, int] = {}
    for item in items:
        totals[item.name] = item.quantity
    return totals
''',
        solution='''\
def kitchen_list(items) -> dict[str, int]:
    totals: dict[str, int] = {}
    for item in items:
        parts = kitchen_list(item.items) if isinstance(item, Combo) else {item.name: item.quantity}
        for name, quantity in parts.items():
            totals[name] = totals.get(name, 0) + quantity
    return totals
''',
        alternatives=['''\
def kitchen_list(items):
    totals = {}
    todo = list(items)
    while todo:
        item = todo.pop(0)
        if hasattr(item, "items"):
            todo = list(item.items) + todo
        else:
            totals[item.name] = totals.get(item.name, 0) + item.quantity
    return totals
'''],
        explain=["في `subtotal` لا نحتاج أي فحص نوع لأن العقد يغطيها. هنا العقد `LineItem` لا يحوي دالة للكميات، فاحتجنا التمييز.", "إذا تكررت هذه الحاجة فالأفضل إضافة `quantities()` إلى العقد، ليعود التعامل موحداً."],
        rubric=["التكرار على العمق", "جمع المكرر", "عدم تعديل الأصل"],
        tests=[
            t("تداخل وتكرار", 'tea = OrderItem("Tea", 1, 2); inner = Combo("In", (tea, OrderItem("Cake", 3, 1)), 0.5); outer = Combo("Out", (inner, inner, tea))\nequal(kitchen_list([outer, OrderItem("Tea", 1, 1)]), {"Tea": 7, "Cake": 2}, "الكميات")'),
            t("عناصر مفردة وفارغ", 'equal(kitchen_list([OrderItem("A", 1, 1), OrderItem("A", 9, 2)]), {"A": 3}, "المكرر")\nequal(kitchen_list([]), {}, "فارغ")'),
        ],
    ),
    dict(
        id="l8-wr-07", title="لا استلام قبل الدفع", kind="تغيير سلوك", level=2, topics=["lifecycle"], prelude="order",
        prompt=["في الكود الحالي يمكن تسليم طلب غير مدفوع. أضف القاعدة في الحالة المناسبة، لا في الخدمة."],
        requirements=["`PaidReadyState(ReadyState)`: `pick_up` لطلب غير مدفوع ترفع `InvalidTransition` برسالة فيها `unpaid`، والحالة تبقى `ready`.", "للطلب المدفوع تعمل كالأصل.", "`StrictPreparingState(PreparingState)`: `mark_ready` تنقل إلى `PaidReadyState`."],
        hints=["الحالة تعرف الطلب عبر `self.order`، ومنه `self.order.paid`.", "بعد الفحص استدعِ `super().pick_up()` بدل تكرار الانتقال.", "`status` موروثة، فلا داعي لتعريفها."],
        starter='''\
class PaidReadyState(ReadyState):
    # أكمل
    pass


class StrictPreparingState(PreparingState):
    # أكمل
    pass
''',
        solution='''\
class PaidReadyState(ReadyState):
    def pick_up(self) -> None:
        if not self.order.paid:
            raise InvalidTransition("cannot pick up an unpaid order")
        super().pick_up()


class StrictPreparingState(PreparingState):
    def mark_ready(self) -> None:
        self.order.change_state(PaidReadyState(self.order))
''',
        explain=["القاعدة تخص الانتقال من `ready`، فمكانها هذه الحالة. لو وُضعت في الخدمة لتجاوزها من ينادي `order.pick_up()` مباشرة.", "هل الدفع عند الاستلام مسموح؟ `CashPayment` تكتب `cash on delivery`، وعندها قد تكون القاعدة خاطئة. هذا قرار عمل يجب توضيحه، لا افتراضه."],
        rubric=["القاعدة في الحالة", "الفحص قبل الانتقال", "إعادة استخدام الأب", "الحفاظ على `status`"],
        tests=[
            t("غير مدفوع", 'o = Order("1", "c", "r", (OrderItem("Tea", 1, 1),)); o.change_state(StrictPreparingState(o)); o.mark_ready(); equal(o.status.value, "ready", "ready")\ntry:\n    o.pick_up(); raise AssertionError("كان يجب رفض الاستلام")\nexcept InvalidTransition as error:\n    assert "unpaid" in str(error), str(error)\nequal(o.status.value, "ready", "بعد الرفض")'),
            t("مدفوع", 'o = Order("1", "c", "r", (OrderItem("Tea", 1, 1),)); o.change_state(StrictPreparingState(o)); o.mark_ready(); o.paid = True; o.pick_up(); o.deliver()\nequal(o.status.value, "delivered", "النهاية")'),
        ],
    ),
    dict(
        id="l8-wr-08", title="انتقال آمن", kind="إضافة تحقق", level=2, topics=["lifecycle", "service"], prelude="order",
        prompt=["`OrderService.transition` تستخدم `getattr` مع أي نص يصلها، فيمكن لاسم مثل `__repr__` أن يمر كأنه إجراء. اكتب بديلاً آمناً."],
        requirements=["`apply(order, action)` تنفذ الإجراء وتعيد النص `old -> new`.", "الإجراءات المسموحة ستة: `confirm` و `start_preparing` و `mark_ready` و `pick_up` و `deliver` و `cancel`.", "أي اسم آخر يرفع `ValueError`، ومنه `subtotal` و `change_state`.", "`InvalidTransition` تصل كما هي."],
        hints=["قائمة بيضاء ثابتة: `ACTIONS = (...)`.", "افحص الاسم قبل `getattr`.", "احفظ الحالة القديمة قبل التنفيذ."],
        starter='''\
def apply(order: Order, action: str) -> str:
    old = order.status.value
    getattr(order, action)()
    return f"{old} -> {order.status.value}"
''',
        solution='''\
ACTIONS = ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver", "cancel")


def apply(order: Order, action: str) -> str:
    if action not in ACTIONS:
        raise ValueError(f"unknown action: {action}")
    old = order.status.value
    getattr(order, action)()
    return f"{old} -> {order.status.value}"
''',
        explain=["في الكود الأصلي `transition(id, \"subtotal\")` تعطي `TypeError` غامضاً، و `transition(id, \"__repr__\")` ترسل إشعاراً كاذباً `created -> created`.", "إذا جاء الاسم من مستخدم أو طلب شبكة، فالقائمة البيضاء ضرورة لا ترف."],
        rubric=["قائمة بيضاء", "الفحص قبل `getattr`", "عدم إخفاء `InvalidTransition`"],
        tests=[
            t("المسار كاملاً", 'o = Order("1", "c", "r", (OrderItem("Tea", 1, 1),))\nequal([apply(o, a) for a in ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver")][::4], ["created -> confirmed", "picked_up -> delivered"], "أول وآخر انتقال")'),
            t("أسماء ممنوعة", 'o = Order("1", "c", "r", (OrderItem("Tea", 1, 1),))\nfor bad in ("subtotal", "change_state", "__repr__", "", "pay", "_state"): raises(ValueError, apply, o, bad)\nequal(o.status.value, "created", "الحالة")'),
            t("الرفض يصل", 'o = Order("1", "c", "r", (OrderItem("Tea", 1, 1),)); raises(InvalidTransition, apply, o, "deliver"); equal(apply(o, "cancel"), "created -> cancelled", "cancel")'),
        ],
    ),
    dict(
        id="l8-wr-09", title="ما الأزرار المتاحة؟", kind="إضافة دالة", level=3, topics=["lifecycle"], prelude="order",
        prompt=["واجهة المطعم تريد إظهار الأزرار الصالحة فقط لكل طلب. اكتب دالة تعرف ذلك دون جدول مكرر للقواعد."],
        requirements=["`available(order)` تعيد قائمة الإجراءات المسموحة الآن بترتيب `ACTIONS`.", "الطلب الأصلي لا يتغير إطلاقاً.", "حالة جديدة تُضاف لاحقاً يجب أن تعمل دون تعديل الدالة."],
        hints=["جرّب كل إجراء على **نسخة** من الطلب وراقب هل يُرفع `InvalidTransition`.", "`copy.deepcopy(order)` تنسخ `_state` أيضاً، والحالة المنسوخة تشير إلى الطلب المنسوخ.", "`copy.copy` لا تكفي. لماذا؟"],
        starter='''\
import copy

ACTIONS = ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver", "cancel")


def available(order: Order) -> list[str]:
    # اكتب جسم الدالة
    pass
''',
        solution='''\
import copy

ACTIONS = ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver", "cancel")


def available(order: Order) -> list[str]:
    allowed = []
    for action in ACTIONS:
        trial = copy.deepcopy(order)
        try:
            getattr(trial, action)()
        except InvalidTransition:
            continue
        allowed.append(action)
    return allowed
''',
        alternatives=['''\
ACTIONS = ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver", "cancel")


def available(order):
    kind = type(order._state)
    return [action for action in ACTIONS if getattr(kind, action) is not getattr(OrderState, action)]
'''],
        explain=["مع `copy.copy` تبقى `_state` مشتركة، و `_state.order` يشير إلى الطلب **الأصلي**، فتغيّره التجربة. `deepcopy` تحافظ على العلاقة الدائرية بين النسختين.", "البديل يسأل: هل أعادت الحالة تعريف الدالة؟ أسرع، لكنه يخطئ مع حالة تعيد التعريف لتضيف شرطاً مثل `PaidReadyState`."],
        rubric=["عدم تعديل الأصل", "نسخة عميقة لكل تجربة", "التقاط `InvalidTransition` فقط", "عدم تكرار القواعد"],
        tests=[
            t("كل الحالات", 'o = Order("1", "c", "r", (OrderItem("Tea", 1, 1),)); seen = [available(o)]\nfor a in ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver"): getattr(o, a)(); seen.append(available(o))\nequal(seen, [["confirm", "cancel"], ["start_preparing", "cancel"], ["mark_ready"], ["pick_up"], ["deliver"], []], "الأزرار")'),
            t("الأصل لا يتغير", 'o = Order("1", "c", "r", (OrderItem("Tea", 1, 1),)); state = o._state; available(o)\nassert o._state is state and o.status.value == "created" and state.order is o, "تغيّر الطلب الأصلي"'),
            t("حالة جديدة", 'class OnHold(OrderState):\n    status = OrderStatus.CONFIRMED\n    def deliver(self): self.order.change_state(DeliveredState(self.order))\no = Order("1", "c", "r", (OrderItem("Tea", 1, 1),)); o.change_state(OnHold(o)); equal(available(o), ["deliver"], "حالة مضافة")'),
        ],
    ),
    dict(
        id="l8-wr-10", title="مستودع JSON", kind="تطبيق عقد", level=3, topics=["service", "lifecycle"], prelude="app",
        prompt=["من «مهمة 4» و «ما بعد المقرر»: خزّن الطلبات نصاً بصيغة JSON بدل الكائنات، دون تغيير الخدمة. للتبسيط: عناصر الطلب كلها `OrderItem`."],
        requirements=["`JsonOrderRepository` لها `save` و `get` و `list` كما في `OrderRepository`، وتحفظ في `self.rows` قاموساً من المعرف إلى **نص** JSON.", "`get` تبني طلباً جديداً بكل بياناته: العناصر، و `total`، و `paid`، والحالة.", "الطلب المقروء يتابع دورة حياته من حيث توقف.", "المعرف الغائب يرفع `OrderNotFound`."],
        hints=["احفظ `order.status.value` نصاً، وليس كائن الحالة.", "عند القراءة تحتاج الصنف المناسب للحالة: قاموس من `status` إلى الصنف.", "`{cls.status.value: cls for cls in OrderState.__subclasses__()}` يبني القاموس دون تكرار."],
        starter='''\
import json


class JsonOrderRepository:
    def __init__(self) -> None:
        self.rows: dict[str, str] = {}

    # أكمل الدوال الثلاث
''',
        solution='''\
import json

STATES = {cls.status.value: cls for cls in OrderState.__subclasses__()}


class JsonOrderRepository:
    def __init__(self) -> None:
        self.rows: dict[str, str] = {}

    def save(self, order: Order) -> None:
        self.rows[order.order_id] = json.dumps({
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "restaurant_id": order.restaurant_id,
            "items": [[item.name, item.unit_price, item.quantity] for item in order.items],
            "total": order.total,
            "paid": order.paid,
            "status": order.status.value,
        })

    def get(self, order_id: str) -> Order:
        if order_id not in self.rows:
            raise OrderNotFound(order_id)
        row = json.loads(self.rows[order_id])
        status = row.pop("status")
        row["items"] = tuple(OrderItem(*item) for item in row["items"])
        order = Order(**row)
        order.change_state(STATES[status](order))
        return order

    def list(self) -> list[Order]:
        return [self.get(order_id) for order_id in self.rows]
''',
        explain=["`Order` المقروء يبدأ `created` دائماً، فيجب أن نضع الحالة الصحيحة عبر `change_state`. إسناد `status` وحده يترك السلوك القديم.", "مع `InMemoryOrderRepository` يعمل الكود ولو نسيت الخدمة `save`، لأن الكائن مشترك. مع هذا المستودع يظهر النسيان فوراً. لهذا تهم الاختبارات بمستودع يعيد نسخاً."],
        rubric=["تخزين قيم بسيطة", "استعادة الحالة والسلوك", "`OrderNotFound`", "عدم لمس الخدمة"],
        tests=[
            t("ذهاب وعودة", 'r = JsonOrderRepository(); o = Order("O-1", "C", "R", (OrderItem("Tea", 2.0, 3),), total=8.93, paid=True); r.save(o); g = r.get("O-1")\nequal((g.order_id, g.customer_id, g.restaurant_id, g.items, g.total, g.paid, g.status.value), ("O-1", "C", "R", (OrderItem("Tea", 2.0, 3),), 8.93, True, "created"), "الطلب")\nassert g is not o and isinstance(r.rows["O-1"], str), "يجب تخزين نص وإعادة كائن جديد"'),
            t("السلوك يعود مع الحالة", 'r = JsonOrderRepository(); o = Order("O-1", "C", "R", (OrderItem("Tea", 2.0, 1),)); o.confirm(); o.start_preparing(); r.save(o); g = r.get("O-1")\nraises(InvalidTransition, g.cancel); g.mark_ready(); equal(g.status.value, "ready", "المتابعة"); equal(r.get("O-1").status.value, "preparing", "المخزن قبل الحفظ")'),
            t("مع الخدمة دون تعديلها", 'AppConfig.reset(); service, audit = build_service(); service.repository = JsonOrderRepository()\nservice.place_order("O-1", "C", "R", [OrderItem("Tea", 10.0, 1)]); service.pay("O-1", "cash")\nfor a in ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver"): service.transition("O-1", a)\ng = service.repository.get("O-1"); equal((g.status.value, g.paid, g.total, len(audit.log)), ("delivered", True, 13.13, 7), "النهاية")\nraises(ValueError, service.pay, "O-1", "cash")'),
            t("الغائب والقائمة", 'r = JsonOrderRepository(); raises(OrderNotFound, r.get, "x"); equal(r.list(), [], "فارغ")\nfor i in "ab": r.save(Order(i, "C", "R", (OrderItem("Tea", 1.0, 1),)))\nequal([o.order_id for o in r.list()], ["a", "b"], "list")'),
        ],
    ),
    dict(
        id="l8-wr-11", title="اختبار شريحة عمودية", kind="كتابة اختبار", level=2, topics=["service"], prelude="app",
        prompt=["اكتب فحصاً يمر عبر الطبقات كلها ويكشف خدمة مكسورة. يستقبل دالة تبني الخدمة مثل `build_service`."],
        requirements=["`check_slice(build)` ترفع `AssertionError` عند أي مخالفة، ولا ترفع شيئاً للخدمة السليمة.", "تتحقق من: الإجمالي 28.56 لقالب `family`، ومنع الدفع مرتين، والوصول إلى `delivered`، وسبعة إشعارات.", "تتحقق أن الدفع المرفوض بسبب الحد لا يجعل الطلب مدفوعاً."],
        hints=["ابدأ بـ `AppConfig.reset()` كي لا تتأثر باختبار سابق، ثم `service, audit = build()`.", "للتحقق من الرفض: `try` ثم `else: raise AssertionError(...)`.", "للحد: غيّر `service.config.payment_limit` ثم جرّب طلباً آخر."],
        starter='''\
def check_slice(build) -> None:
    AppConfig.reset()
    service, audit = build()
    order = service.place_from_template("family", "O-1", "C", "R")
    assert order.total == 28.56
''',
        solution='''\
def check_slice(build) -> None:
    AppConfig.reset()
    service, audit = build()
    order = service.place_from_template("family", "O-1", "C", "R")
    assert order.total == 28.56, order.total
    service.pay("O-1", "card")
    try:
        service.pay("O-1", "card")
    except ValueError:
        pass
    else:
        raise AssertionError("double payment was accepted")
    for action in ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver"):
        service.transition("O-1", action)
    assert service.repository.get("O-1").status.value == "delivered"
    assert len(audit.log) == 7, audit.log

    service.config.payment_limit = 1.0
    service.place_from_template("vegan", "O-2", "C", "R")
    try:
        service.pay("O-2", "card")
    except PermissionError:
        pass
    else:
        raise AssertionError("the payment limit was ignored")
    assert not service.repository.get("O-2").paid, "a rejected payment must stay unpaid"
    AppConfig.reset()
''',
        explain=["كل قطعة قد تنجح وحدها ويفشل التوصيل بينها. الفحص يمر بالقالب والتسعير والدفع والحالة والإشعار والتخزين.", "`AppConfig.reset()` في البداية والنهاية هو ثمن الحالة العالمية الذي تحذر منه المحاضرة في «حدود Singleton»."],
        rubric=["عزل Singleton", "فحص المسار الناجح", "فحص الرفض وأثره", "عدد الإشعارات"],
        tests=[
            t("الخدمة السليمة", 'check_slice(build_service)'),
            t("كشف الدفع المكرر", 'class Twice(OrderService):\n    def pay(self, order_id, method):\n        self.repository.get(order_id).paid = False\n        return super().pay(order_id, method)\ndef build():\n    s, a = build_service(); s.__class__ = Twice; return s, a\nraises(AssertionError, check_slice, build)'),
            t("كشف إشعار ناقص", 'class Silent(OrderService):\n    def transition(self, order_id, action):\n        order = self.repository.get(order_id); getattr(order, action)(); return order\ndef build():\n    s, a = build_service(); s.__class__ = Silent; return s, a\nraises(AssertionError, check_slice, build)'),
            t("كشف طلب صار مدفوعاً رغم الرفض", 'class Early(OrderService):\n    def pay(self, order_id, method):\n        try:\n            return super().pay(order_id, method)\n        except PermissionError:\n            self.repository.get(order_id).paid = True\n            raise\ndef build():\n    s, a = build_service(); s.__class__ = Early; return s, a\nraises(AssertionError, check_slice, build)'),
        ],
    ),
]
