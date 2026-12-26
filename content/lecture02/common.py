"""كود الجلسة 2 كما في ملفات الدكتور المرافقة (session02.zip)، دون نسخة SQLite."""

from pathlib import Path

from ..helpers import merge_modules

HERE = Path(__file__).parent / "source"
LOCAL = ("domain", "repositories", "service", "bootstrap")

DOMAIN = merge_modules(HERE, ["domain.py"], LOCAL)
SERVICE = merge_modules(HERE, ["domain.py", "repositories.py", "service.py"], LOCAL) + '''

def sample_service() -> RegistrationService:
    """The same data used by the lecture's unit tests."""
    return RegistrationService(
        courses=InMemoryCourseRepository([
            Course("CS101", "Programming", 2),
            Course("CS102", "Data Structures", 1, frozenset({"CS101"})),
            Course("CS103", "Software Engineering", 1, frozenset({"CS102"})),
        ]),
        students=InMemoryStudentRepository([
            Student("S1", "Lina", frozenset({"CS101"})),
            Student("S2", "Omar", frozenset()),
            Student("S3", "Rana", frozenset({"CS101", "CS102"})),
        ]),
        registrations=InMemoryRegistrationRepository(),
    )
'''

SNIPPETS = {
    "domain": {"title": "domain.py — النموذج وأخطاء الأعمال", "code": DOMAIN},
    "service": {"title": "domain + repositories + service، مع بيانات الاختبار", "code": SERVICE},
}
