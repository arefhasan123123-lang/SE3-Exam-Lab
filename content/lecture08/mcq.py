"""أسئلة تدريبية للمحاضرة 8.

لا يحوي بنك الدكتور أي سؤال عن الجلسة الثامنة. هذه الأسئلة من إعداد المنصة، وتظهر للطالب بوسم «تدريبي».
"""


def q(number, topics, text, options, answer, explain, why_not, **extra):
    return dict(id=f"l8-q-{number:02}", official=False, topics=topics, text=text, options=options, answer=answer,
                explain=explain, why_not=why_not, **extra)


MCQ = [
    q(1, ["map"], "أي نمط يناسب المتطلب: «إعدادات واحدة يراها كل المشروع»؟",
      ["Prototype", "Singleton", "Composite", "State"], 1,
      "`AppConfig` نسخة واحدة للعملية كلها. جدول الجلسة يربط كل متطلب بنمط وبملف.",
      ["للنسخ من قالب.", None, "للعناصر المركبة.", "لدورة حياة الطلب."]),
    q(2, ["map"], "ما الذي يجب أن يتغير في `OrderService` عند استبدال التخزين بقاعدة بيانات تطبق `OrderRepository`؟",
      ["دالة `place_order` فقط", "كل الدوال التي تحفظ", "لا شيء", "نوع `Order`"], 2,
      "الخدمة تعرف الواجهة `OrderRepository` فقط. هذا تلميح «مهمة 4» في المحاضرة نفسها.",
      ["تستدعي `save` من الواجهة.", "كلها تمر بالواجهة.", None, "النموذج لا يعرف التخزين."]),
    q(3, ["domain"], "ما ناتج الكود التالي؟",
      ["`20.7`", "`23.0`", "`20.70`", "`22.4`"], 0,
      "المجموع 17 + 6 = 23، ثم خصم 10% على **المجموع** يعطي 20.7. و `print` لا تضيف صفراً.",
      [None, "قبل الخصم.", "الصفر الأخير يحتاج `:.2f`.", "الخصم ليس على عنصر واحد."],
      code='''\
combo = Combo("Family", (OrderItem("Burger", 8.5, 2), OrderItem("Fries", 3.0, 2)), 0.10)
print(combo.subtotal())''',
      verify=dict(prelude="items", code='''\
combo = Combo("Family", (OrderItem("Burger", 8.5, 2), OrderItem("Fries", 3.0, 2)), 0.10)
print(combo.subtotal())''')),
    q(4, ["domain"], "لماذا يستخدم `OrderTemplate.clone` نسخاً عميقاً؟",
      ["لأنه أسرع", "كي لا تتشارك النسخة والقالب أي عنصر", "لأن `items` من نوع `tuple`", "كي يعيد القالب نفسه"], 1,
      "التعليق في الكود يقول: Deep copy keeps the template and every clone independent.",
      ["هو أبطأ.", None, "النوع لا يفرض النسخ العميق.", "يعيد نسخة لا الأصل."]),
    q(5, ["pricing"], "ما ناتج الكود التالي؟",
      ["`22.5`", "`23.62`", "`23.63`", "`23.5`"], 2,
      "20 + 2.5 = 22.5، ثم 22.5 × 1.05 = 23.625، و `money` تقرّب النصف إلى الأعلى.",
      ["قبل الضريبة.", "هذا ما قد تعطيه `round`.", None, "الضريبة على المجموع لا على الأصل وحده."],
      code="print(standard_pricing(fee=2.5, tax_rate=0.05).total(20.0))",
      verify=dict(prelude="pricing", code="print(standard_pricing(fee=2.5, tax_rate=0.05).total(20.0))")),
    q(6, ["pricing"], "في `Tax(DeliveryFee(Discount(BasePrice(), 0.1)))`، على ماذا يُطبَّق الخصم؟",
      ["على الأصل فقط", "على الأصل والتوصيل", "على المجموع بعد الضريبة", "على الضريبة فقط"], 0,
      "`Discount` هو الأقرب إلى الأساس، فلا يرى رسوم التوصيل ولا الضريبة التي تُضاف بعده.",
      [None, "التوصيل يُضاف خارجه.", "الضريبة آخر خطوة.", "لا يصل إليها."]),
    q(7, ["payments"], "ما الفرق بين دوري `PaymentFactory` و `PaymentProxy`؟",
      ["المصنع يحدد المبلغ والوكيل يحدد العملة", "المصنع يقرر أي وسيلة والوكيل يقرر هل تُنفَّذ", "كلاهما ينشئ وسيلة الدفع", "الوكيل يستدعي المصنع عند كل دفع"], 1,
      "عبارة المحاضرة: المصنع يقرر أي وسيلة، والغلاف يقرر هل تُنفّذ.",
      ["لا علاقة بالعملة.", None, "الوكيل يستقبل وسيلة جاهزة.", "الخدمة تصل بينهما."]),
    q(8, ["payments"], "ماذا يحدث عند `PaymentProxy(CardPayment(), limit=50).pay(75)`؟",
      ["يُدفع 50 فقط", "`ValueError`", "`PermissionError` ويُسجَّل المنع", "يعيد نصاً فارغاً"], 2,
      "الوكيل يكتب `blocked ...` في السجل ثم يرفع `PermissionError`، ولا يصل النداء إلى البطاقة.",
      ["لا يُجزَّأ المبلغ.", "هذا للمبلغ غير الموجب.", None, "الرفض باستثناء."],
      verify=dict(prelude="payments", prints="PermissionError ['blocked 75.00 above limit 50.00']", code='''\
proxy = PaymentProxy(CardPayment(), limit=50)
try:
    proxy.pay(75)
except PermissionError as error:
    print(type(error).__name__, proxy.log)''')),
    q(9, ["lifecycle"], "متى يُسمح بإلغاء الطلب؟",
      ["في أي وقت قبل التسليم", "قبل بدء التحضير فقط", "بعد الدفع فقط", "في حالة `ready` فقط"], 1,
      "`cancel` معرّفة في `CreatedState` و `ConfirmedState` فقط. الباقي يرث الرفض من `OrderState`.",
      ["`preparing` ترفض.", None, "لا علاقة بالدفع.", "`ready` ترفض."],
      verify=dict(prelude="order", prints="cancelled cancelled preparing", code='''\
def after(*actions):
    order = Order("1", "c", "r", (OrderItem("Tea", 1, 1),))
    for action in actions:
        try:
            getattr(order, action)()
        except InvalidTransition:
            pass
    return order.status.value
print(after("cancel"), after("confirm", "cancel"), after("confirm", "start_preparing", "cancel"))''')),
    q(10, ["lifecycle"], "ما الفرق بين `order.status` و `order._state`؟",
      ["لا فرق، اسمان لقيمة واحدة", "الأول `Enum` للعرض والتخزين والثاني كائن السلوك", "الأول كائن والثاني نص", "الأول للدفع والثاني للتوصيل"], 1,
      "المحاضرة تفصل بين «ما نعرضه» و «كيف نتصرف». و `change_state` تحدّثهما معاً، فلا تغيّر أحدهما وحده.",
      ["قيمتان مختلفتان.", None, "معكوس.", "كلاهما لدورة الحياة."]),
    q(11, ["service"], "لماذا يكشف اختبار الشريحة العمودية أخطاء لا تكشفها اختبارات الوحدات؟",
      ["لأنه أسرع", "لأنه يمر عبر كل الطبقات معاً", "لأنه لا يحتاج بيانات", "لأنه يختبر الواجهة الرسومية"], 1,
      "`test_full_lifecycle_and_notifications` يمر بالقالب ثم التسعير ثم الحالة ثم الإشعار. خطأ التوصيل بين قطعتين سليمتين لا يظهر إلا هنا.",
      ["هو أبطأ عادة.", None, "يحتاج طلباً كاملاً.", "لا توجد واجهة رسومية."]),
    q(12, ["service", "map"], "دفعنا طلباً ثم نقلناه من created حتى delivered بخمس خطوات. كم إشعاراً في سجل التدقيق؟",
      ["`5`", "`6`", "`7`", "`21`"], 2,
      "واحد للإنشاء، وواحد للدفع، وخمسة للانتقالات. السجل يعدّ النداءات، لا أسطر القنوات الثلاث.",
      ["نسيت الإنشاء والدفع.", "نسيت أحدهما.", None, "هذا عدد الأسطر على القنوات الثلاث."],
      verify=dict(prelude="app", code='''\
service, audit = build_service()
service.place_from_template("family", "O-1", "C", "R")
service.pay("O-1", "card")
for action in ("confirm", "start_preparing", "mark_ready", "pick_up", "deliver"):
    service.transition("O-1", action)
print(len(audit.log))''')),
]
