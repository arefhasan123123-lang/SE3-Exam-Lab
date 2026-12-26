"""شيفرات المحاضرة الأولى المشتركة بين الشرح والأسئلة.

المصدر: session01.pdf (الصفحات 5-11) وملفات الكود المرافقة للجلسة (session01.zip).
الملف المطبوع يُسقط بعض الأسطر الموجودة في الكود المرافق، وهي مشروحة للطالب في
كتلة erratum داخل study.py: ‏@dataclass فوق Book، وأسطر import، وتعريف MemberType.
"""

SHAPE_BASE = '''\
from abc import ABC, abstractmethod


class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        """Return the area of the shape."""

    @abstractmethod
    def perimeter(self) -> float:
        """Return the perimeter of the shape."""

    def describe(self) -> str:
        return (
            f"{type(self).__name__}: "
            f"area={self.area():.2f}, perimeter={self.perimeter():.2f}"
        )
'''

DRAWING = '''\
class Drawing:
    def __init__(self, name: str) -> None:
        self.name = name
        self._shapes: list[Shape] = []

    def add(self, shape: Shape) -> None:
        self._shapes.append(shape)

    @property
    def shapes(self) -> tuple[Shape, ...]:
        return tuple(self._shapes)

    def total_area(self) -> float:
        return sum(shape.area() for shape in self._shapes)

    def describe_all(self) -> list[str]:
        return [shape.describe() for shape in self._shapes]
'''

CONCRETE_SHAPES = '''\
@dataclass(frozen=True)
class Square(Shape):
    side: float

    def __post_init__(self) -> None:
        if self.side <= 0:
            raise ValueError("side must be positive")

    def area(self) -> float:
        return self.side**2

    def perimeter(self) -> float:
        return 4 * self.side


@dataclass(frozen=True)
class Rectangle(Shape):
    width: float
    height: float

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)


@dataclass(frozen=True)
class Circle(Shape):
    radius: float

    def __post_init__(self) -> None:
        if self.radius <= 0:
            raise ValueError("radius must be positive")

    def area(self) -> float:
        return math.pi * self.radius**2

    def perimeter(self) -> float:
        return 2 * math.pi * self.radius
'''

TRIANGLE = '''\
@dataclass(frozen=True)
class Triangle(Shape):
    a: float
    b: float
    c: float

    def __post_init__(self) -> None:
        sides = (self.a, self.b, self.c)
        if any(s <= 0 for s in sides):
            raise ValueError("all sides must be positive")
        if self.a + self.b <= self.c or self.a + self.c <= self.b or self.b + self.c <= self.a:
            raise ValueError("the three sides cannot form a triangle")

    def area(self) -> float:
        s = self.perimeter() / 2
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))

    def perimeter(self) -> float:
        return self.a + self.b + self.c
'''

SHAPES = (
    "import math\n"
    + SHAPE_BASE.replace("abstractmethod\n\n\nclass Shape", "abstractmethod\nfrom dataclasses import dataclass\n\n\nclass Shape", 1)
    + "\n\n" + CONCRETE_SHAPES + "\n\n" + TRIANGLE + "\n\n" + DRAWING
)

LOAN_CLASS = '''\
@dataclass
class Loan:
    book_isbn: str
    member_id: str
    borrowed_on: date
    due_on: date
    returned_on: date | None = None

    @property
    def is_active(self) -> bool:
        return self.returned_on is None

    def is_overdue(self, today: date | None = None) -> bool:
        today = today or date.today()
        return self.is_active and today > self.due_on

    def days_overdue(self, today: date | None = None) -> int:
        today = today or date.today()
        if not self.is_overdue(today):
            return 0
        return (today - self.due_on).days

    def fine(self, daily_rate: float = 0.5, today: date | None = None) -> float:
        return round(self.days_overdue(today) * daily_rate, 2)
'''

LOAN = "from dataclasses import dataclass\nfrom datetime import date\n\n\n" + LOAN_CLASS

ERRORS = '''\
class LibraryError(Exception):
    """Base class for library domain errors."""


class BookUnavailable(LibraryError):
    def __init__(self, isbn: str) -> None:
        super().__init__(f"no available copy for ISBN {isbn}")


class AlreadyBorrowed(LibraryError):
    def __init__(self, member_id: str, isbn: str) -> None:
        super().__init__(f"member {member_id} already has an active loan for {isbn}")


class LoanNotFound(LibraryError):
    def __init__(self, member_id: str, isbn: str) -> None:
        super().__init__(f"no active loan for member {member_id} and ISBN {isbn}")
'''

BOOK_CLASS = '''\
@dataclass
class Book:
    isbn: str
    title: str
    author: str
    total_copies: int
    available_copies: int | None = None

    def __post_init__(self) -> None:
        if not self.isbn.strip():
            raise ValueError("isbn is required")
        if self.total_copies < 1:
            raise ValueError("total_copies must be at least 1")
        if self.available_copies is None:
            self.available_copies = self.total_copies
        if not (0 <= self.available_copies <= self.total_copies):
            raise ValueError("available_copies is out of range")

    @property
    def is_available(self) -> bool:
        return self.available_copies > 0

    def borrow_copy(self) -> None:
        if not self.is_available:
            raise BookUnavailable(self.isbn)
        self.available_copies -= 1

    def return_copy(self) -> None:
        if self.available_copies >= self.total_copies:
            raise ValueError("all copies are already in the library")
        self.available_copies += 1
'''

MEMBER_CLASS = '''\
class MemberType(Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    PUBLIC = "public"


@dataclass(frozen=True)
class Member:
    member_id: str
    name: str
    member_type: MemberType
    email: str

    def __post_init__(self) -> None:
        if not self.member_id.strip() or not self.name.strip():
            raise ValueError("member_id and name are required")
        if "@" not in self.email:
            raise ValueError("invalid email")
'''

LIBRARY_IMPORTS = '''\
from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
'''

LIBRARY_CORE = "\n\n".join([LIBRARY_IMPORTS, ERRORS, BOOK_CLASS, MEMBER_CLASS, LOAN_CLASS])

LIBRARY_CLASS = '''\
class Library:
    LOAN_DAYS = 14

    def __init__(self) -> None:
        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}
        self._loans: list[Loan] = []

    def add_book(self, book: Book) -> None:
        if book.isbn in self._books:
            raise ValueError(f"duplicate ISBN: {book.isbn}")
        self._books[book.isbn] = book

    def book(self, isbn: str) -> Book | None:
        return self._books.get(isbn)

    def add_member(self, member: Member) -> None:
        if member.member_id in self._members:
            raise ValueError(f"duplicate member id: {member.member_id}")
        self._members[member.member_id] = member

    def borrow(self, member_id: str, isbn: str, today: date | None = None) -> Loan:
        today = today or date.today()
        member = self._members.get(member_id)
        book = self._books.get(isbn)
        if member is None:
            raise ValueError(f"unknown member: {member_id}")
        if book is None:
            raise ValueError(f"unknown book: {isbn}")
        if any(
            loan.is_active and loan.member_id == member_id and loan.book_isbn == isbn
            for loan in self._loans
        ):
            raise AlreadyBorrowed(member_id, isbn)
        book.borrow_copy()
        loan = Loan(
            book_isbn=isbn,
            member_id=member_id,
            borrowed_on=today,
            due_on=today + timedelta(days=self.LOAN_DAYS),
        )
        self._loans.append(loan)
        return loan

    def return_book(self, member_id: str, isbn: str, today: date | None = None) -> Loan:
        today = today or date.today()
        for loan in self._loans:
            if loan.is_active and loan.member_id == member_id and loan.book_isbn == isbn:
                loan.returned_on = today
                self._books[isbn].return_copy()
                return loan
        raise LoanNotFound(member_id, isbn)

    @property
    def active_loans(self) -> tuple[Loan, ...]:
        return tuple(loan for loan in self._loans if loan.is_active)

    def overdue_loans(self, today: date | None = None) -> tuple[Loan, ...]:
        return tuple(loan for loan in self._loans if loan.is_overdue(today))
'''

LIBRARY = LIBRARY_CORE + "\n\n" + LIBRARY_CLASS

# الأكواد المعطاة التي يمكن لأي سؤال الإشارة إليها عبر prelude="المفتاح"
SNIPPETS = {
    "shape_base": {"title": "الصنف المجرد Shape من المحاضرة", "code": SHAPE_BASE},
    "shapes": {"title": "shapes.py — الأشكال و Drawing كما في المحاضرة", "code": SHAPES},
    "loan": {"title": "الصنف Loan كما في المحاضرة", "code": LOAN},
    "library_core": {"title": "library.py — الاستثناءات و Book و Member و Loan", "code": LIBRARY_CORE},
    "library": {"title": "library.py — كامل نموذج المكتبة", "code": LIBRARY},
}
