from .bugs import BUGS
from .common import SNIPPETS
from .mcq import MCQ
from .outputs import OUTPUTS
from .study import STUDY
from .writing import WRITING

LECTURE = dict(
    number=3,
    title="أنماط الإنشاء (1): Singleton و Factory Method",
    summary="كم نسخة ننشئ؟ وأي صنف ننشئ؟ نسخة واحدة موثوقة من الإعدادات، وتأجيل اختيار النوع إلى الأصناف الفرعية أو إلى جدول بحث.",
    topics={
        "singleton": dict(name="Singleton وإعادة التهيئة", section="singleton"),
        "locking": dict(name="القفل والتحقق المزدوج", section="locking"),
        "global-state": dict(name="الحالة العامة وبديل الحقن", section="global-state"),
        "factory-method": dict(name="Factory Method", section="factory-method"),
        "simple-factory": dict(name="Simple Factory والسجل", section="simple-factory"),
    },
    snippets=SNIPPETS, study=STUDY, outputs=OUTPUTS, writing=WRITING, bugs=BUGS, mcq=MCQ,
)
