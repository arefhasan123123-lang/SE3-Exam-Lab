"""استنتاج الخرج — المحاضرة 8."""

from decimal import ROUND_HALF_UP, Decimal

from ..helpers import step


def cents(value):
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def chain_numbers(v):
    base = v["base"]
    first = [cents(base * 0.9)]
    first += [cents(first[0] + 2.5)]
    first += [cents(first[1] * 1.05)]
    second = [cents(base + 2.5)]
    second += [cents(second[0] * 0.9)]
    second += [cents(second[1] * 1.05)]
    return dict(a1=first[0], a2=first[1], a3=first[2], b1=second[0], b2=second[1], b3=second[2])


OUTPUTS = [
    dict(
        id="l8-out-01", title="وجبة داخل وجبة", level=1, topics=["domain"], prelude="items",
        code='''\
lunch = Combo("Lunch", (OrderItem("Burger", 8.0, 1), OrderItem("Tea", 1.0, 2)), <<r>>)  #@lunch
party = Combo("Party", (lunch, lunch, OrderItem("Cake", 10.0, 1)))  #@party
print(lunch.subtotal(), party.subtotal())  #@p1
print(party.describe())  #@p2
print([item.describe() for item in party.items][1:])  #@p3
''',
        variants=[dict(r=0.1), dict(r=0.5)],
        derive=lambda v: dict(lunch=round(10 * (1 - v["r"]), 2), party=round(20 * (1 - v["r"]) + 10, 2), pct=f"{v['r']:.0%}"),
        steps=[
            step("lunch party p1", "الغداء 8 + 2 = 10، وبعد الخصم <<lunch>>. الحفلة: غداءان وكعكة = <<party>>، دون خصم إضافي.", [0]),
            step("p2", "`len(self.items)` تعدّ العناصر **المباشرة** فقط: ثلاثة. والخصم الافتراضي 0.0 يظهر `-0%`، لأن علامة الناقص مكتوبة في النص نفسه.", [1]),
            step("p3", "الوجبة الداخلية تصف نفسها بخصمها <<pct>>، والعنصر المفرد يصف كميته.", [2]),
        ],
        trap="`sum` لا تعرف هل العنصر مفرد أم وجبة. تنادي `subtotal` فقط، وهذا هو Composite.",
    ),
    dict(
        id="l8-out-02", title="نقطة التحقق: أي ترتيب أرخص؟", level=2, topics=["pricing"], prelude="pricing",
        code='''\
a = Tax(DeliveryFee(Discount(BasePrice(), 0.10), 2.5), 0.05)  #@a
b = Tax(Discount(DeliveryFee(BasePrice(), 2.5), 0.10), 0.05)  #@b
print(a.total(<<base>>), b.total(<<base>>))  #@p1
print(type(a.wrapped).__name__, type(b.wrapped).__name__)  #@p2
print(a.total(<<base>>) > b.total(<<base>>))  #@p3
''',
        variants=[dict(base=20.0), dict(base=40.0)],
        derive=chain_numbers,
        steps=[
            step("a b p1", "الأول: <<base>> ← <<a1>> ← <<a2>> ← <<a3>>. الثاني: <<base>> ← <<b1>> ← <<b2>> ← <<b3>>. الخصم الثاني شمل رسوم التوصيل.", [0]),
            step("p2", "الغلاف الخارجي في الحالتين هو `Tax`، وما بداخله مباشرة يختلف.", [1]),
            step("p3", "الخصم على مبلغ أكبر يعطي إجمالياً أقل.", [2]),
        ],
        trap="اقرأ السلسلة من الداخل إلى الخارج، واكتب الناتج المقرّب بعد كل غلاف، لأن كل واحد يستدعي `money`.",
    ),
    dict(
        id="l8-out-03", title="تقريبان مختلفان", level=2, topics=["pricing", "domain"], prelude="app",
        code='''\
print(round(2.5), round(3.5), money(2.5))  #@p1
print(OrderItem("Tea", 2.675, 1).subtotal(), money(2.675))  #@p2
print(OrderItem("Tea", 0.1, 3).subtotal(), 0.1 * 3)  #@p3
print(f"{money(7):.2f}", money(7))  #@p4
''',
        steps=[
            step("p1", "`round` عند النصف تذهب إلى العدد **الزوجي**: 2 و 4. أما `money` فلها منزلتان، فلا تغيّر 2.5.", [0]),
            step("p2", "2.675 مخزنة في الحاسوب أقل قليلاً من قيمتها، فتعطي `round` الناتج 2.67. و `money` تحوّلها نصاً ثم تقرّب النصف إلى الأعلى.", [1]),
            step("p3", "`subtotal` تقرّب فتخفي خطأ الجمع الثنائي الذي يظهر في العمود الثاني.", [2]),
            step("p4", "`money` تعيد `float`، والصفران يحتاجان تنسيقاً.", [3]),
        ],
        trap="المشروع يستخدم `round` في العناصر و `money` في التسعير. قد يختلف السنت الأخير بينهما.",
    ),
    dict(
        id="l8-out-04", title="توصيل مجاني لمن؟", level=2, topics=["pricing"], prelude="pricing",
        code='''\
price = DeliveryFee(Discount(BasePrice(), 0.10), fee=4, free_over=<<limit>>)  #@price
for subtotal in (<<limit>> - 1, <<limit>>):  #@loop
    print(subtotal, price.total(subtotal))  #@p1
wrapped = Discount(DeliveryFee(BasePrice(), fee=4, free_over=<<limit>>), 0.10)  #@wrapped
print(wrapped.total(<<limit>>) == price.total(<<limit>>))  #@p2
print(DeliveryFee(BasePrice(), fee=0).total(5))  #@p3
''',
        variants=[dict(limit=30), dict(limit=50)],
        derive=lambda v: dict(below=v["limit"] - 1, d1=round((v["limit"] - 1) * 0.9, 2), t1=round((v["limit"] - 1) * 0.9 + 4, 2), t2=float(v["limit"] * 0.9)),
        steps=[
            step("price loop p1", "<<below>> أقل من الحد: <<d1>> بعد الخصم، ثم + 4 = <<t1>>.", [0]),
            step("p1", "عند الحد تماماً `>=` صحيحة، فلا رسوم: <<t2>>. المقارنة بالمبلغ **الأصلي** لا بالمبلغ بعد الخصم.", [1]),
            step("wrapped p2", "دون رسوم لا يبقى فرق بين الترتيبين.", [2]),
            step("p3", "رسوم صفر مسموحة، والناتج `float` لأن `money` تعيده.", [3]),
        ],
        trap="`DeliveryFee.total` تحتفظ بالمعامل `subtotal` كما وصل إليها، ولو عدّل الغلاف الداخلي القيمة.",
    ),
    dict(
        id="l8-out-05", title="رحلة الطلب", level=1, topics=["lifecycle"], prelude="order",
        code='''\
order = Order("O-1", "C", "R", (OrderItem("Tea", 2.0, 2),))
for action in ("confirm", "<<x>>", "start_preparing", "cancel", "mark_ready"):  #@loop
    try:
        getattr(order, action)()  #@call
        print(action, "->", order.status.value)  #@ok
    except InvalidTransition as error:
        print("no:", error)  #@no
print(order.subtotal, order.total, order.paid)  #@p
''',
        variants=[dict(x="deliver"), dict(x="confirm")],
        prints_rules=lambda v: {"c": [0], "x": [1], "s": [2], "n": [3], "r": [4], "end": [5]},
        derive=lambda v: dict(what={"deliver": "deliver", "confirm": "confirm"}[v["x"]]),
        steps=[
            step("loop call ok", "انتقال مسموح من created.", "c"),
            step("no", "الحالة confirmed لا تعرّف `<<what>>`، فترث الرفض من `OrderState`.", "x"),
            step("ok", "الرفض لم يغيّر الحالة، فيكمل المسار.", "s"),
            step("no", "الإلغاء بعد بدء التحضير مرفوض.", "n"),
            step("ok", "المسار مستمر.", "r"),
            step("p", "`subtotal` محسوبة من العناصر. أما `total` فبقيت 0.0 لأن الخدمة هي من يملؤها، ولم نستخدم الخدمة.", "end"),
        ],
        trap="رسالة الرفض تذكر قيمة الحالة بين علامتي اقتباس مفردتين. انقلها كما هي.",
    ),
    dict(
        id="l8-out-06", title="الاسم تغيّر والسلوك لم يتغير", level=3, topics=["lifecycle"], prelude="order",
        code='''\
def new():
    return Order("O-1", "C", "R", (OrderItem("Tea", 2.0, 1),))

order = new()
order.status = OrderStatus.DELIVERED  #@set
try:
    order.deliver()  #@deliver
except InvalidTransition as error:
    print(error)  #@p1
order.confirm()  #@confirm
print(order.status.value, type(order._state).__name__)  #@p2
print(new() == new(), new().items == new().items)  #@p3
print("_state" in repr(new()))  #@p4
''',
        steps=[
            step("set deliver p1", "غيّرنا `status` فقط. السلوك ما زال `CreatedState` فرفض التسليم، لكن الرسالة تقرأ `status` فتقول شيئاً مضللاً.", [0]),
            step("confirm p2", "`CreatedState.confirm` مسموحة، و `change_state` أعادت التوافق بين القيمتين.", [1]),
            step("p3", "`dataclass` تقارن كل الحقول، ومنها `_state`. كائنا حالة مختلفان لا يتساويان، فالطلبان غير متساويين رغم تطابق البيانات.", [2]),
            step("p4", "الحقل معرّف بـ `repr=False`.", [3]),
        ],
        trap="لا تُسند إلى `status` مباشرة. الانتقال يمر بـ `change_state` التي تحدّث الاثنين.",
    ),
    dict(
        id="l8-out-07", title="سجل الوكيل", level=1, topics=["payments"], prelude="payments",
        code='''\
log = ["start"]
factory = PaymentFactory()
card = PaymentProxy(factory.create("card"), 50, log)  #@card
cash = PaymentProxy(factory.create("cash"), <<limit>>, log)  #@cash
print(card.pay(50))  #@p1
for amount in (60, 0):  #@loop
    try:
        print(cash.pay(amount))  #@pay
    except (PermissionError, ValueError) as error:
        print(type(error).__name__)  #@err
print(len(log), log[-1])  #@p2
print(PaymentProxy(CardPayment(), 5).log)  #@p3
''',
        variants=[dict(limit=40), dict(limit=100)],
        derive=lambda v: dict(second="60 فوق الحد 40، فيُسجَّل المنع ويُرفع `PermissionError`" if v["limit"] == 40 else "60 ضمن الحد 100، فيصل النداء إلى الدفع النقدي"),
        steps=[
            step("card p1", "`amount > limit` غير صحيحة عند المساواة، فيُسمح بـ 50.", [0]),
            step("cash loop pay", "<<second>>.", [1]),
            step("err", "الصفر يُرفض **قبل** التسجيل، فلا يظهر في السجل.", [2]),
            step("p2", "الوكيلان يكتبان في القائمة نفسها: البداية وسطران.", [3]),
            step("p3", "دون تمرير سجل ينشئ الوكيل قائمة خاصة به.", [4]),
        ],
        trap="ترتيب الشروط داخل `pay` يحدد ما يُسجَّل: المبلغ غير الموجب لا يترك أثراً.",
    ),
    dict(
        id="l8-out-08", title="خطأ يتنكر", level=3, topics=["payments"], prelude="payments",
        code='''\
balances = {"ali": 40}

def wallet(owner):
    return lambda: CashPayment() if balances[owner] else CardPayment("0000")  #@wallet

factory = PaymentFactory()
factory.register("ali", wallet("ali"))  #@reg
factory.register("sara", wallet("sara"))
print(factory.create("ali").pay(<<n>>))  #@p1
for name in ("sara", "visa"):  #@loop
    try:
        factory.create(name)  #@create
    except ValueError as error:
        print(error, "| cause:", repr(error.__cause__))  #@p2
''',
        variants=[dict(n=5), dict(n=12.5)],
        steps=[
            step("reg wallet p1", "المصنع يستدعي الدالة المسجلة فتعيد دفعاً نقدياً.", [0]),
            step("loop create p2", "`sara` وسيلة **معروفة**، لكن الدالة نفسها رفعت `KeyError` عند قراءة الرصيد، فالتقطه المصنع وظنه اسماً مجهولاً.", [1]),
            step("p2", "`visa` مجهولة فعلاً. الرسالة من الشكل نفسه، و `__cause__` هنا هو المفتاح الناقص الحقيقي.", [2]),
        ],
        trap="`try` تحيط بالبحث **وبالإنشاء** معاً. هذا موجود في كود الدكتور. افصل البحث عن الاستدعاء.",
    ),
    dict(
        id="l8-out-09", title="قالب ونسختان", level=2, topics=["domain"], prelude="templates",
        code='''\
registry = default_templates()
first = registry.get("<<name>>")  #@first
second = registry.get("<<name>>")  #@second
first.items += (OrderItem("Cake", 4.0, 1),)  #@add
first.note = "party"
print(len(first.items), len(second.items), registry.get("<<name>>").note)  #@p1
print(first.items[0] is second.items[0], first.items[0] == second.items[0])  #@p2
registry.register(first)  #@reg
print(registry.names, len(registry.get("<<name>>").items))  #@p3
try:
    second.items[1].quantity = 9  #@frozen
except Exception as error:
    print(type(error).__name__)  #@p4
''',
        variants=[dict(name="family"), dict(name="office")],
        steps=[
            step("first second add p1", "كل `get` تعيد نسخة عميقة. التعديل بقي في `first` وحدها.", [0]),
            step("p2", "كائنان منفصلان، لكن `dataclass` تقارن القيم فيتساويان.", [1]),
            step("reg p3", "التسجيل بالاسم نفسه **يستبدل** القالب ولا يضيف اسماً جديداً.", [2]),
            step("frozen p4", "`OrderItem` مجمّد، فلا يمكن تعديل حقوله.", [3]),
        ],
        trap="`register` تستبدل دون تحذير، والسجل يحفظ الكائن `first` نفسه. تعديله لاحقاً يغيّر القالب.",
    ),
    dict(
        id="l8-out-10", title="من القالب إلى الدفع", level=2, topics=["service"], prelude="app",
        code='''\
service, audit = build_service()
order = service.place_from_template("vegan", "O-1", "C", "R")  #@place
print(order.subtotal, order.total)  #@p1
print(service.pay("O-1", "<<how>>"))  #@pay
try:
    service.pay("O-1", "card")  #@again
except ValueError as error:
    print(error)  #@p2
service.transition("O-1", "cancel")  #@cancel
print(order.status.value, order.paid)  #@p3
print(len(audit.log), audit.log[-1])  #@p4
''',
        variants=[dict(how="cash"), dict(how="card")],
        steps=[
            step("place p1", "6 + 4 = 10، وبعد خصم 5% يبقى 9.5. ثم + 2.5 = 12.0، ثم × 1.05 = 12.6.", [0]),
            step("pay", "الإيصال يستخدم `:.2f` فيظهر الصفر.", [1]),
            step("again p2", "الدفع مرتين مرفوض قبل إنشاء وسيلة الدفع.", [2]),
            step("cancel p3", "طلب مدفوع أُلغي، و `paid` بقيت `True`. لا يوجد في المشروع أي رد للمبلغ.", [3]),
            step("p4", "إنشاء، ودفع، وانتقال. المحاولة المرفوضة لم تُرسل إشعاراً.", [4]),
        ],
        trap="`order` في الخارج والكائن في المستودع كائن واحد، لذلك رأينا التغيير دون `get`.",
    ),
    dict(
        id="l8-out-11", title="إعداد يصل وإعداد لا يصل", level=3, topics=["service", "map"], prelude="app",
        code='''\
service, audit = build_service()  #@build
config = AppConfig()
print(config is service.config)  #@p1
config.tax_rate = 0.5  #@tax
config.payment_limit = <<limit>>  #@limit
order = service.place_order("O-1", "C", "R", [OrderItem("Tea", 10.0, 1)])  #@place
print(order.total)  #@p2
try:
    print(service.pay("O-1", "cash"))  #@pay
except PermissionError as error:
    print(error)  #@p3
print(order.paid, len(audit.log))  #@p4
AppConfig.reset()  #@reset
print(AppConfig().tax_rate, service.config.tax_rate)  #@p5
''',
        variants=[dict(limit=13), dict(limit=20)],
        prints_rules=lambda v: {"all": [2]},
        derive=lambda v: dict(result="13.13 أكبر من 13 فيُرفض الدفع" if v["limit"] == 13 else "13.13 ضمن الحد 20 فينجح الدفع", after="بقي الطلب غير مدفوع، وفي السجل إشعار الإنشاء وحده" if v["limit"] == 13 else "صار الطلب مدفوعاً، وفي السجل إشعاران"),
        steps=[
            step("build p1", "Singleton: الاسمان يشيران إلى الكائن نفسه.", [0]),
            step("tax place p2", "الضريبة الجديدة لم تؤثر! سلسلة التسعير بُنيت بنسخة من **الرقم** عند `build_service`. المجموع 12.5 × 1.05 = 13.125 ويُقرَّب إلى 13.13.", [1]),
            step("limit pay p3", "أما الحد فتقرؤه الخدمة من `self.config` عند كل دفع: <<result>>.", "all"),
            step("p4", "<<after>>.", [3]),
            step("reset p5", "`reset` تنشئ إعدادات جديدة لمن يطلبها لاحقاً. الخدمة القديمة ما زالت تحمل الكائن القديم.", [4]),
        ],
        trap="Singleton يضمن كائناً واحداً، ولا يضمن أن كل من **نسخ قيمة** منه سيرى تغييرها.",
    ),
]
