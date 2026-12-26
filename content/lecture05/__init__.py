from .bugs import BUGS
from .common import SNIPPETS
from .mcq import MCQ
from .outputs import OUTPUTS
from .study import STUDY
from .writing import WRITING

LECTURE = dict(
    number=5,
    title="الأنماط البنيوية (1): Proxy و Composite",
    summary="غلاف بالواجهة نفسها يقرر هل ومتى يصل النداء، وشجرة يعامل فيها العميل الملف والمجلد بالطريقة نفسها.",
    topics={
        "proxy-or-decorator": dict(name="دافع الغلاف: Proxy أم Decorator", section="wrappers"),
        "virtual-proxy": dict(name="Virtual Proxy والتخزين المؤقت", section="virtual-proxy"),
        "protection-proxy": dict(name="Protection Proxy والصلاحيات", section="protection-proxy"),
        "composite": dict(name="Composite والتكرار على الشجرة", section="composite"),
        "tree-safety": dict(name="الدورات والحالات الحدية", section="tree-safety"),
    },
    snippets=SNIPPETS, study=STUDY, outputs=OUTPUTS, writing=WRITING, bugs=BUGS, mcq=MCQ,
)
