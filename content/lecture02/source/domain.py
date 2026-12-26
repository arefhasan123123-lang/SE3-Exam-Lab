"""Session 02 — Domain model for a course-registration system."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class Course:
    code: str
    title: str
    capacity: int
    prerequisites: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        if not self.code.strip() or not self.title.strip():
            raise ValueError("course code and title are required")
        if self.capacity < 1:
            raise ValueError("capacity must be at least 1")


@dataclass(frozen=True)
class Student:
    student_id: str
    name: str
    completed_courses: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        if not self.student_id.strip() or not self.name.strip():
            raise ValueError("student id and name are required")


@dataclass(frozen=True)
class Registration:
    student_id: str
    course_code: str
    registered_on: date
    registration_id: int | None = None


class DomainError(Exception):
    """Base class for expected business-rule violations."""


class StudentNotFound(DomainError):
    pass


class CourseNotFound(DomainError):
    pass


class AlreadyRegistered(DomainError):
    pass


class PrerequisiteNotMet(DomainError):
    def __init__(self, missing: set[str]) -> None:
        self.missing = missing
        super().__init__("missing prerequisites: " + ", ".join(sorted(missing)))


class CourseFull(DomainError):
    pass


class RegistrationNotFound(DomainError):
    pass
