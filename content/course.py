"""بيانات المقرر وقائمة المحاضرات الثماني.

عناوين المحاضرات 2-7 منقولة من عناوين الجلسات في بنك الأتمتة الرسمي.
عنوان المحاضرة 8 من غلاف ملفها. لا توجد أسئلة لها في البنك الرسمي، وأسئلتها هنا موسومة «تدريبي».

لإتاحة محاضرة جديدة: أنشئ المجلد content/lectureNN بالملفات نفسها ثم اجعل available=True.
"""

COURSE = dict(
    title="هندسة البرمجيات 3",
    audience="السنة الخامسة، كلية الهندسة المعلوماتية",
    # سؤال الصفحة الرئيسية: يتحقق البناء من إجابته بتنفيذ الكود
    teaser=dict(
        question="ماذا يطبع هذا السطر؟",
        code="late_days = 0\nprint(round(late_days * 0.5, 2))",
        options=["0", "0.0", "0.00"], answer=1,
        feedback=["الضرب بعدد عشري ينتج `float`، فتظهر الفاصلة.", "صحيح. `0 * 0.5` ناتجها `float`، و `round` لا تغيّر النوع.", "`round` لا تضيف أصفاراً. هذا عمل التنسيق `:.2f`."],
    ),
    lectures=[
        dict(number=1, title="البرمجة الكائنية ونمذجة UML", available=True),
        dict(number=2, title="المعمارية الطبقية ونمط العميل/الخادم", available=True),
        dict(number=3, title="أنماط الإنشاء (1): Singleton و Factory Method", available=True),
        dict(number=4, title="أنماط الإنشاء (2): Abstract Factory و Prototype", available=True),
        dict(number=5, title="الأنماط البنيوية (1): Proxy و Composite", available=True),
        dict(number=6, title="النمط البنيوي Decorator: أغلفة تضيف سلوكاً", available=True),
        dict(number=7, title="نمط State: عندما يغيّر الكائن سلوكه", available=True),
        dict(number=8, title="المشروع الختامي: FoodExpress", available=True),
    ],
)
