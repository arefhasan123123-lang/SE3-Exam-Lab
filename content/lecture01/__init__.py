"""المحاضرة الأولى: يجمع أجزاء المحتوى في كائن واحد يقرؤه tools/build.py."""

from .bugs import BUGS
from .common import SNIPPETS
from .mcq import MCQ
from .outputs import OUTPUTS
from .study import STUDY, TIMELINE_CHECK
from .writing import WRITING

LECTURE = dict(
    number=1,
    title="البرمجة الكائنية ونمذجة UML",
    summary="من صنف يحمي بياناته إلى مكتبة كاملة: التغليف، التجريد، تعدد الأشكال، الاستثناءات، والاختبارات.",
    source="session01.pdf",
    # الموضوع -> اسمه وقسم الدراسة الذي نرشّحه عند ضعف الطالب فيه
    topics={
        "encapsulation": dict(name="التغليف وحماية الحالة", section="encapsulation"),
        "dataclass": dict(name="dataclass والتحقق عند الإنشاء", section="dataclass"),
        "abstraction": dict(name="التجريد والعقود", section="abstraction"),
        "polymorphism": dict(name="الوراثة وتعدد الأشكال", section="polymorphism"),
        "relations": dict(name="العلاقات بين الأصناف في الكود", section="relations"),
        "dates": dict(name="تواريخ الإعارة والغرامة", section="loan"),
        "exceptions": dict(name="الاستثناءات وترتيب الفحوص", section="borrow"),
        "testing": dict(name="الاختبارات الحتمية", section="testing"),
    },
    snippets=SNIPPETS,
    study=STUDY,
    outputs=OUTPUTS,
    writing=WRITING,
    bugs=BUGS,
    mcq=MCQ,
    table_checks=[TIMELINE_CHECK],
)
