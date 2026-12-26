from .bugs import BUGS
from .common import SNIPPETS
from .mcq import MCQ
from .outputs import OUTPUTS
from .study import STUDY
from .writing import WRITING

LECTURE = dict(
    number=4,
    title="أنماط الإنشاء (2): Abstract Factory و Prototype",
    summary="عائلة منتجات متوافقة تُبنى بمصنع واحد، وكائنات جاهزة تُنسخ بدل أن تُبنى من جديد، مع كل ما يخفيه النسخ السطحي.",
    topics={
        "abstract-factory": dict(name="Abstract Factory وتوافق العائلة", section="abstract-factory"),
        "producer": dict(name="مصنع المصانع واتجاه التغيير", section="producer"),
        "copying": dict(name="النسخ السطحي والعميق", section="copying"),
        "registry": dict(name="سجل النماذج", section="registry"),
        "resources": dict(name="موارد لا تُنسخ واختيار النمط", section="resources"),
    },
    snippets=SNIPPETS, study=STUDY, outputs=OUTPUTS, writing=WRITING, bugs=BUGS, mcq=MCQ,
)
