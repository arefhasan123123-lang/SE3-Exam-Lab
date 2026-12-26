from .bugs import BUGS
from .common import SNIPPETS
from .mcq import MCQ
from .outputs import OUTPUTS
from .study import STUDY
from .writing import WRITING

LECTURE = dict(
    number=6,
    title="النمط البنيوي Decorator: أغلفة تضيف سلوكاً",
    summary="طبقات صغيرة بالعقد نفسه تُكدَّس وقت التشغيل: قنوات إشعار، وتدقيق، وضغط، وتشفير. والترتيب جزء من النتيجة.",
    topics={
        "composition": dict(name="التركيب بدل الوراثة", section="composition"),
        "delegation": dict(name="التفويض والعقد المشترك", section="delegation"),
        "order": dict(name="ترتيب الأغلفة", section="order"),
        "behavior": dict(name="أغلفة التسجيل والإيقاف والمحاولة", section="behavior"),
        "data-source": dict(name="الضغط والتشفير و round-trip", section="data-source"),
    },
    snippets=SNIPPETS, study=STUDY, outputs=OUTPUTS, writing=WRITING, bugs=BUGS, mcq=MCQ,
)
