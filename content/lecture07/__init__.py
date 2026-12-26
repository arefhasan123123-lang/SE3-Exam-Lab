from .bugs import BUGS
from .common import SNIPPETS
from .mcq import MCQ
from .outputs import OUTPUTS
from .study import STUDY
from .writing import WRITING

LECTURE = dict(
    number=7,
    title="نمط State: عندما يغيّر الكائن سلوكه",
    summary="صنف لكل حالة بدل شروط متكررة: سياق يفوّض، وحالة تقرر الانتقال. مستند ومشغّل صوت، ومتى نتجاهل ومتى نرفض.",
    topics={
        "conditions": dict(name="من الشروط إلى الحالات", section="conditions"),
        "contract": dict(name="السياق والحالة والانتقال", section="contract"),
        "document": dict(name="دورة حياة المستند", section="document"),
        "player": dict(name="مشغّل الصوت", section="player"),
        "refusal": dict(name="التجاهل والرفض", section="refusal"),
    },
    snippets=SNIPPETS, study=STUDY, outputs=OUTPUTS, writing=WRITING, bugs=BUGS, mcq=MCQ,
)
