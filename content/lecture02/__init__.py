from .bugs import BUGS
from .common import SNIPPETS
from .mcq import MCQ
from .outputs import OUTPUTS
from .study import STUDY
from .writing import WRITING

LECTURE = dict(
    number=2,
    title="المعمارية الطبقية ونمط العميل/الخادم",
    summary="نظام تسجيل مقررات مقسّم إلى طبقات: من يستقبل الطلب، ومن يطبّق القواعد، ومن يخزّن، وكيف يتبدل كل منها دون أن يشعر الباقون.",
    topics={
        "layers": dict(name="الطبقات وقاعدة الاعتماد", section="layers"),
        "domain": dict(name="كائنات المجال الثابتة وأخطاء الأعمال", section="domain"),
        "contracts": dict(name="عقود المستودعات", section="contracts"),
        "rules": dict(name="ترتيب التحققات في الخدمة", section="register"),
        "http": dict(name="ترجمة الأخطاء إلى HTTP", section="http"),
        "composition": dict(name="نقطة التركيب والاختبار على مستويين", section="composition"),
    },
    snippets=SNIPPETS, study=STUDY, outputs=OUTPUTS, writing=WRITING, bugs=BUGS, mcq=MCQ,
)
