"""Session 02 — Repository abstractions and two implementations.

The business layer depends only on the Protocols in this file.  Swapping
InMemoryRepository for SQLiteRepository must not require a single change in
service.py.  That is the Dependency Inversion Principle in practice.
"""

from __future__ import annotations

from datetime import date
from typing import Protocol

from domain import Course, Registration, Student


class CourseRepository(Protocol):
    def get(self, code: str) -> Course | None: ...
    def list(self) -> list[Course]: ...


class StudentRepository(Protocol):
    def get(self, student_id: str) -> Student | None: ...
    def list(self) -> list[Student]: ...


class RegistrationRepository(Protocol):
    def add(self, registration: Registration) -> Registration: ...
    def delete(self, student_id: str, course_code: str) -> None: ...
    def find(self, student_id: str, course_code: str) -> Registration | None: ...
    def list_for_student(self, student_id: str) -> list[Registration]: ...
    def list_for_course(self, course_code: str) -> list[Registration]: ...


# ---------------------------------------------------------------------------
# In-memory implementation: ideal for fast unit tests.
# ---------------------------------------------------------------------------


class InMemoryCourseRepository:
    def __init__(self, courses: list[Course] | None = None) -> None:
        self._courses = {course.code: course for course in (courses or [])}

    def get(self, code: str) -> Course | None:
        return self._courses.get(code)

    def list(self) -> list[Course]:
        return sorted(self._courses.values(), key=lambda course: course.code)


class InMemoryStudentRepository:
    def __init__(self, students: list[Student] | None = None) -> None:
        self._students = {student.student_id: student for student in (students or [])}

    def get(self, student_id: str) -> Student | None:
        return self._students.get(student_id)

    def list(self) -> list[Student]:
        return sorted(self._students.values(), key=lambda student: student.student_id)


class InMemoryRegistrationRepository:
    def __init__(self) -> None:
        self._rows: list[Registration] = []
        self._next_id = 1

    def add(self, registration: Registration) -> Registration:
        stored = Registration(
            student_id=registration.student_id,
            course_code=registration.course_code,
            registered_on=registration.registered_on,
            registration_id=self._next_id,
        )
        self._next_id += 1
        self._rows.append(stored)
        return stored

    def delete(self, student_id: str, course_code: str) -> None:
        self._rows = [
            row
            for row in self._rows
            if not (row.student_id == student_id and row.course_code == course_code)
        ]

    def find(self, student_id: str, course_code: str) -> Registration | None:
        for row in self._rows:
            if row.student_id == student_id and row.course_code == course_code:
                return row
        return None

    def list_for_student(self, student_id: str) -> list[Registration]:
        return [row for row in self._rows if row.student_id == student_id]

    def list_for_course(self, course_code: str) -> list[Registration]:
        return [row for row in self._rows if row.course_code == course_code]


