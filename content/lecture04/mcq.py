"""أسئلة الأتمتة 37-52 — منقولة حرفياً من بنك الدكتور (الصفحات 8-10، والمفتاح صفحة 22)."""

MCQ = [
    dict(
        id="mcq-37", number=37, page=8, topics=["abstract-factory"],
        text="ما الفرق الجوهري في السؤال الذي يجيب عنه Factory Method و Abstract Factory؟",
        options=["كيف ننسخ؟ / كم نسخة؟", "أي عائلة؟ / أي منتج؟", "كم نسخة؟ / كيف ننسخ؟", "أي منتج؟ / أي عائلة منتجات؟"],
        answer=3,
        key_reason="Factory Method يجيب «أي منتج واحد؟»، وAbstract Factory يجيب «أي عائلة منتجات؟» ويضمن توافقها.",
        explain="الترتيب مهم: السؤال ذكر Factory Method أولاً. «كم نسخة؟» سؤال Singleton، و «كيف ننسخ؟» سؤال Prototype.",
        why_not=["السؤالان يخصان Prototype و Singleton.", "الإجابتان صحيحتان لكن بترتيب معكوس.", "السؤالان يخصان نمطين آخرين.", None],
    ),
    dict(
        id="mcq-38", number=38, page=8, topics=["producer"],
        text="ما ناتج السطر التالي؟",
        code='''\
f = FactoryProducer.get_factory(True)
# return RoundedShapeFactory() if rounded else ShapeFactory()''',
        options=["`AbstractFactory`", "`None` لأنه مجرد", "`ShapeFactory()`", "`RoundedShapeFactory`"],
        answer=3,
        key_reason="التعبير الشرطي يعيد `RoundedShapeFactory()` عندما تكون `rounded` صحيحة.",
        explain="الترتيب في التعبير الشرطي: القيمة إذا صح الشرط، ثم `if`، ثم `else`. و `get_factory` دالة ساكنة، فلا حاجة لإنشاء `FactoryProducer`.",
        why_not=["نوع الإرجاع المكتوب مجرد، لكن الكائن المعاد ملموس دائماً.", "التلميح `-> AbstractFactory` لا يغيّر القيمة المعادة.", "هذه قيمة الفرع `else`.", None],
        verify=dict(prelude="families", code="print(type(FactoryProducer.get_factory(True)).__name__)"),
    ),
    dict(
        id="mcq-39", number=39, page=8, topics=["abstract-factory", "producer"],
        text="الدالة العميلة `render_shapes(factory)` تطلب كل الأشكال من مصنع مجرد يُمرَّر لها. أضفنا عائلة HighContrast. ما الذي يتغير فيها؟",
        options=["يُضاف شرط if لكل عائلة", "لا شيء، تستقبل مصنعاً مجرداً", "تتغير أنواع الإرجاع إلى ملموسة", "تتوقف عن إنشاء المربعات"],
        answer=1,
        key_reason="`render_shapes` تستقبل مصنعاً مجرداً وتطلب منه المنتجات، فإضافة عائلة تضيف مصنعاً وأصناف منتجات فقط دون لمس العميل.",
        explain="العميل يعرف عقدين فقط: `AbstractFactory` و `Shape`. أي عائلة تلتزم بهما تعمل معه دون أن يعلم بوجودها.",
        why_not=["الشرط ينتقل إلى `FactoryProducer` عند حدود التطبيق، لا إلى العميل.", None, "العميل يبقى معتمداً على المجرد.", "العقد ما زال يحوي `create_square`."],
    ),
    dict(
        id="mcq-40", number=40, page=8, topics=["producer"],
        text="المصنع المجرد يعرّف `create_rectangle` و `create_square`، ولدينا عائلتان. نريد إضافة منتج `Triangle`. ما الثمن؟",
        options=["إضافة مصنع ملموس واحد جديد فقط", "تعديل الواجهة المجردة وكل المصانع", "لا يوجد أي تعديل إطلاقاً", "تعديل العميل فقط"],
        answer=1,
        key_reason="إضافة منتج جديد تفرض تعديل الواجهة المجردة وكل المصانع الملموسة؛ النمط يسهّل إضافة عائلة لكنه يكلّف عند إضافة منتج.",
        explain="تخيّل جدولاً: الصفوف عائلات والأعمدة منتجات. إضافة صف تعني صنفاً جديداً كاملاً. إضافة عمود تعني فتح كل صف موجود. هنا: واجهة ومصنعان = ثلاثة أصناف تُعدَّل، وصنفا منتج جديدان.",
        why_not=["هذا ثمن إضافة **عائلة**.", None, "المصانع القديمة تصبح مجردة ولا يمكن إنشاؤها حتى تُعدَّل.", "العميل يتغير فقط إذا أراد رسم المثلث."],
    ),
    dict(
        id="mcq-41", number=41, page=8, topics=["copying"],
        text="النموذج يحمل قاموساً متداخلاً `style`، و `clone` يستخدم `copy.deepcopy`. استبدلناه بـ `copy.copy` ثم عدّلنا `style['fill']` في نسخة. ماذا يحدث للنسخة الأخرى؟",
        options=["يُرفع TypeError عند التعديل", "تصبح style فارغة في النسختين", "لا تتغير لأنها نسخة عميقة", "تتغير معها لأن style مشترك"],
        answer=3,
        key_reason="`copy.copy` ينسخ السطح فقط، فتبقى القواميس المتداخلة مشتركة؛ لذلك استُخدم النسخ العميق.",
        explain="النسخة السطحية كائن جديد بحقول تشير إلى القيم نفسها. تعديل `size` آمن لأنه إسناد، وتعديل `style['fill']` يغيّر القاموس الذي يشير إليه الجميع، ومنهم النموذج داخل السجل.",
        why_not=["القاموس قابل للتعديل، ولا خطأ.", "القيم تبقى وتتغير قيمة واحدة.", "لم تعد عميقة بعد الاستبدال.", None],
        verify=dict(prelude="prototype", prints="gold gold", code='''\
a = Shape("Circle", 10, {"fill": "red"})
b, c = copy.copy(a), copy.copy(a)
b.style["fill"] = "gold"
print(c.style["fill"], a.style["fill"])'''),
    ),
    dict(
        id="mcq-42", number=42, page=9, topics=["registry", "copying"],
        text="سجل النماذج يحمل `circle` بالقيم size=10 و fill=red، و `get` يعيد نسخة عميقة منه. ما ناتج الأسطر التالية؟",
        code='''\
first = cache.get('circle')
first.size = 99; first.style['fill'] = 'gold'
second = cache.get('circle')
print(second.describe())''',
        options=["`Circle(size=99) style={'fill': 'gold'}`", "`Circle(size=10) style={'fill': 'red'}`", "`Circle(size=99) style={'fill': 'red'}`", "`KeyError: 'circle'`"],
        answer=1,
        key_reason="`get` يعيد نسخة مستقلة من النموذج المسجل، فتعديل `first` لا يؤثر في النموذج ولا في النسخ الأخرى، وتبقى `second` بالقيم الأصلية.",
        explain="لاحظ ترتيب الأسطر: `second` طُلبت **بعد** تعديل `first`، ومع ذلك جاءت نظيفة لأن النموذج داخل السجل لم يُلمس.",
        why_not=["هذا الناتج لو أعاد `get` النموذج نفسه.", None, "هذا لو كان القاموس وحده منسوخاً، وهو عكس ما يفعله النسخ السطحي.", "المفتاح موجود."],
        verify=dict(prelude="prototype", code='''\
cache = ShapeCache(); cache.load()
first = cache.get('circle')
first.size = 99; first.style['fill'] = 'gold'
second = cache.get('circle')
print(second.describe())'''),
    ),
    dict(
        id="mcq-43", number=43, page=9, topics=["registry"],
        text="لماذا يعيد `ShapeCache.get` القيمة `prototype.clone()` بدل `prototype` نفسه؟",
        options=["لمنع العميل من إفساد النموذج", "لأن clone يرتب الأسماء", "لتحويل النموذج إلى نص", "لتقليل عدد النماذج في السجل"],
        answer=0,
        key_reason="إعادة نسخة تمنع العميل من إفساد النموذج المركزي عن غير قصد.",
        explain="لو أُعيد النموذج نفسه، فأول عميل يلوّن دائرته يغيّر لون كل دائرة تُطلب بعده.",
        why_not=[None, "الترتيب تفعله `names` بواسطة `sorted`.", "هذا عمل `describe`.", "عدد النماذج لا يتغير."],
    ),
    dict(
        id="mcq-44", number=44, page=9, topics=["registry"],
        text="يبحث `ShapeCache.get` عن النموذج كما يلي. ما ناتج `get(\"triangle\")` إذا لم يكن مسجلاً؟",
        code='''\
try: prototype = self._prototypes[name]
except KeyError as exc:
    raise KeyError(f"unknown prototype: {name}") from exc''',
        options=["`ValueError`", "`None` دون خطأ", "نموذج افتراضي", "`KeyError`"],
        answer=3,
        key_reason="الوصول إلى القاموس يرفع `KeyError`، ويُعاد رفعه برسالة `unknown prototype`.",
        explain="قارن مع مصنع الأشكال في المحاضرة 3: هناك تُرجم الخطأ إلى `ValueError`، وهنا بقي النوع نفسه وتحسّنت الرسالة فقط. اقرأ سطر `raise` ولا تعتمد على الذاكرة.",
        why_not=["هذا سلوك `ShapeFactory.create` في الجلسة 3.", "لا يوجد مسار يعيد `None`.", "لا يوجد نموذج افتراضي في الكود.", None],
        verify=dict(prelude="prototype", code='''\
cache = ShapeCache(); cache.load()
try:
    cache.get("triangle")
except Exception as error:
    print(type(error).__name__)'''),
    ),
    dict(
        id="mcq-45", number=45, page=9, topics=["resources"],
        text="أي حالة تجعل Prototype غير مناسب؟",
        options=["كائن له قاموس style متداخل", "أنواع تأتي من إعدادات التشغيل", "كائن يحمل اتصال شبكة أو قفلاً", "كائن كلفة إنشائه أعلى من نسخه"],
        answer=2,
        key_reason="Prototype غير مناسب عندما تكون الكائنات بسيطة أو تحتوي موارد غير قابلة للنسخ مثل اتصال شبكة أو قفل.",
        explain="القفل مرتبط بخيوط تعمل الآن، والاتصال مرتبط بجهاز آخر. نسختهما لا معنى لها، و `copy.deepcopy` على قفل ترفع `TypeError`.",
        why_not=["النسخ العميق يعالج التداخل.", "هذه حالة **مناسبة** للنمط.", None, "هذه حالة **مناسبة** للنمط."],
        verify=dict(prints="TypeError", code='''\
import copy, threading
try:
    copy.deepcopy(threading.Lock())
except TypeError as error:
    print(type(error).__name__)'''),
    ),
    dict(
        id="mcq-46", number=46, page=9, topics=["producer"],
        text="ما وظيفة `FactoryProducer` (مصنع المصانع)؟",
        options=["جمع اختيار العائلة في مكان واحد", "ضمان النسخ العميق للنماذج", "تسجيل النماذج بأسماء نصية", "إنشاء نسخة وحيدة من كل مصنع"],
        answer=0,
        key_reason="يغلف قرار اختيار العائلة وقت التشغيل في مكان واحد، فلا يتكرر شرط `if rounded` في كل مكان.",
        explain="العائلة تُختار مرة عند بداية البرنامج، من ملف إعدادات مثلاً، ثم يُمرَّر المصنع إلى كل من يحتاجه.",
        why_not=[None, "هذا دور `clone`.", "هذا دور `ShapeCache`.", "كل نداء ينشئ مصنعاً جديداً."],
    ),
    dict(
        id="mcq-47", number=47, page=9, topics=["abstract-factory"],
        text="أي اختبار يوثق العقد الحقيقي لـ Abstract Factory، لا مجرد أن المنتج يعمل؟",
        options=["كل منتج من عائلة مصنعه", "رفض المفتاح المجهول", "استقلال النسخة عن الأصل", "المصنع نسخة وحيدة"],
        answer=0,
        key_reason="العقد الحقيقي لـ Abstract Factory ليس فقط أن المنتج يعمل، بل أنه ينتمي إلى عائلة المصنع الذي أنشأه.",
        explain="مصنع مستدير يعيد مربعاً حاداً سيجتاز كل اختبار يفحص أن `draw()` تعيد نصاً. الخطأ يُكشف فقط بفحص الانتماء إلى العائلة.",
        why_not=[None, "يخص سجل النماذج.", "يخص Prototype.", "يخص Singleton."],
    ),
    dict(
        id="mcq-48", number=48, page=10, topics=["abstract-factory", "resources"],
        text="متى يُفضَّل Abstract Factory؟",
        options=["عندما يكون توافق المنتجات شرطاً", "عندما نحتاج نسخة واحدة عالمية", "عندما يكون هناك منتج واحد فقط", "عندما تكون الكائنات غير قابلة للنسخ"],
        answer=0,
        key_reason="القاعدة: لا تستخدمه لمجرد وجود منتجين، بل عندما يكون التوافق شرطاً وتتغير العائلة كوحدة واحدة.",
        explain="علامتان معاً: خلط المنتجات خطأ، والعائلة تُستبدل كلها دفعة واحدة. إذا غابت إحداهما فالمصنع البسيط يكفي.",
        why_not=[None, "هذا Singleton.", "منتج واحد يناسبه Factory Method.", "هذا سبب لترك Prototype، وليس لاختيار هذا النمط."],
    ),
    dict(
        id="mcq-49", number=49, page=10, topics=["producer", "abstract-factory"],
        text="`render_shapes` تطلب المستطيل والمربع من المصنع الممرر لها. ماذا يُرسم عند تنفيذ ما يلي؟",
        code='''\
# get_factory(rounded): RoundedShapeFactory() if rounded else ShapeFactory()
render_shapes(FactoryProducer.get_factory(False))''',
        options=["مستطيل ومربع مستديران", "مستطيل حاد ومربع مستدير", "مستطيل ومربع حادّان", "`TypeError`"],
        answer=2,
        key_reason="`get_factory(False)` يعيد `ShapeFactory` (العائلة الحادة)، و `render_shapes` تطلب كل المنتجات من المصنع نفسه فتأتي متوافقة.",
        explain="النتيجة قائمة من نصين: `draw rectangle` و `draw square`. الخلط في الخيار «ب» مستحيل ما دام المصنع واحداً.",
        why_not=["هذا مع `True`.", "كلا المنتجين من المصنع نفسه.", None, "النداء صحيح."],
        verify=dict(prelude="families", prints="['draw rectangle', 'draw square']", code="print(render_shapes(FactoryProducer.get_factory(False)))"),
    ),
    dict(
        id="mcq-50", number=50, page=10, topics=["abstract-factory"],
        text="داخل `render_shapes` استُبدل `factory.create_rectangle()` بـ `Rectangle()`. ما الخلل عند تمرير `RoundedShapeFactory`؟",
        options=["`KeyError: unknown prototype`", "خلط عائلتين غير متوافقتين", "يُرسم مستطيل مستدير", "لا خلل، فالعقد هو Shape"],
        answer=1,
        key_reason="العميل أنشأ منتجاً ملموساً من العائلة الحادة بينما يأتي المربع من المستديرة، فتنكسر ضمانة التوافق التي يحميها Abstract Factory.",
        explain="البرنامج لا يتوقف ولا تظهر رسالة، وهذا سبب صعوبة اكتشافه: `['draw rectangle', 'draw rounded square']`. الالتزام بعقد `Shape` شرط ضروري لكنه لا يكفي.",
        why_not=["لا يوجد سجل نماذج هنا.", None, "`Rectangle()` حاد دائماً.", "العقد محترم، والتوافق مكسور."],
        verify=dict(prelude="families", prints="['draw rectangle', 'draw rounded square']", code='''\
def render_shapes(factory):
    return [Rectangle().draw(), factory.create_square().draw()]
print(render_shapes(RoundedShapeFactory()))'''),
    ),
    dict(
        id="mcq-51", number=51, page=10, topics=["registry", "copying"],
        text="في سجل النماذج، `register` يحفظ الكائن الممرر كما هو، و `get` يعيد `clone()` منه. ما ناتج الأسطر التالية؟",
        code='''\
proto = Shape("Star", 5, {"fill": "black"})
cache.register("star", proto); proto.style["fill"] = "white"
print(cache.get("star").style["fill"])''',
        options=["`black`", "`KeyError`", "`None`", "`white`"],
        answer=3,
        key_reason="`register` يخزن مرجع الكائن نفسه دون نسخ، فتعديل `proto` يغيّر النموذج المسجل، و `get` ينسخ النموذج المعدَّل؛ النسخ العميق يحمي النموذج من العميل بعد `get` فقط.",
        explain="السجل يحمي باب الخروج ويترك باب الدخول مفتوحاً. لإغلاقه: `self._prototypes[name] = shape.clone()`.",
        why_not=["هذا لو نسخ `register` الكائن عند التسجيل.", "الاسم مسجل.", "المفتاح `fill` موجود.", None],
        verify=dict(prelude="prototype", code='''\
cache = ShapeCache()
proto = Shape("Star", 5, {"fill": "black"})
cache.register("star", proto); proto.style["fill"] = "white"
print(cache.get("star").style["fill"])'''),
    ),
    dict(
        id="mcq-52", number=52, page=10, topics=["resources", "registry"],
        text="في محرر رسم، تأتي أنواع الأشكال من ملف إعدادات وقت التشغيل، وإعداد كل شكل مكلف. أي نمط أنسب؟",
        options=["`Abstract Factory`", "Prototype مع سجل نماذج", "`Singleton`", "Factory Method لكل نوع"],
        answer=1,
        key_reason="Prototype مناسب عندما تكون كلفة الإنشاء أعلى من كلفة النسخ، أو تأتي الأنواع من إعدادات وقت التشغيل ولا نريد شجرة أصناف ضخمة.",
        explain="كلمتان في السؤال تحسمان الجواب: «وقت التشغيل» تستبعد كتابة صنف لكل نوع، و «مكلف» تجعل النسخ أرخص من البناء.",
        why_not=["لا يوجد حديث عن عائلات متوافقة.", None, "نحتاج نسخاً كثيرة لا واحدة.", "يحتاج صنفاً لكل نوع، والأنواع غير معروفة قبل التشغيل."],
    ),
]
