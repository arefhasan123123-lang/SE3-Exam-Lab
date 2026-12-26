from .bugs import BUGS
from .common import SNIPPETS
from .mcq import MCQ
from .outputs import OUTPUTS
from .study import STUDY
from .writing import WRITING

LECTURE = dict(
    number=8,
    title="المشروع الختامي: FoodExpress",
    summary="الأنماط السبعة في مشروع طلبات طعام واحد: أين يعيش كل نمط، وكيف تنسق الخدمة بينها دون أن تعرف تفاصيلها.",
    topics={
        "map": dict(name="خريطة الأنماط والإعدادات", section="map"),
        "domain": dict(name="العناصر والوجبات والقوالب", section="domain"),
        "pricing": dict(name="التسعير والتقريب", section="pricing"),
        "payments": dict(name="الدفع: المصنع والوكيل", section="payments"),
        "lifecycle": dict(name="دورة حياة الطلب", section="lifecycle"),
        "service": dict(name="خدمة الطلبات والتكامل", section="service"),
    },
    snippets=SNIPPETS, study=STUDY, outputs=OUTPUTS, writing=WRITING, bugs=BUGS, mcq=MCQ,
)
