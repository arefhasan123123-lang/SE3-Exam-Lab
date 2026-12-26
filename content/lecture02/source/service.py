"""Session 02 — Business layer: rules live here, not in the CLI or HTTP layer."""

from __future__ import annotations

import threading
from datetime import date

from domain import (
    AlreadyRegistered,
    CourseFull,
    CourseNotFound,
    PrerequisiteNotMet,
    Registration,
    RegistrationNotFound,
    StudentNotFound,
)
from repositories import (
    CourseRepository,
    RegistrationRepository,
    StudentRepository,
)


class RegistrationService:
    def __init__(
        self,
        courses: CourseRepository,
        students: StudentRepository,
        registrations: RegistrationRepository,
    ) -> None:
        self.courses = courses
        self.students = students
        self.registrations = registrations
        # Serialize the "check capacity then insert" sequence.  A production
        # system would use a database transaction or a unique constraint plus
        # a retry, but a lock is enough to make the lab correct under threads.
        self._lock = threading.RLock()

    def register(self, student_id: str, course_code: str) -> Registration:
        with self._lock:
            student = self.students.get(student_id)
            if student is None:
                raise StudentNotFound(f"unknown student: {student_id}")

            course = self.courses.get(course_code)
            if course is None:
                raise CourseNotFound(f"unknown course: {course_code}")

            if self.registrations.find(student_id, course_code) is not None:
                raise AlreadyRegistered(
                    f"{student_id} is already registered in {course_code}"
                )

            missing = set(course.prerequisites) - set(student.completed_courses)
            if missing:
                raise PrerequisiteNotMet(missing)

            current = len(self.registrations.list_for_course(course_code))
            if current >= course.capacity:
                raise CourseFull(f"{course_code} is full ({course.capacity} seats)")

            return self.registrations.add(
                Registration(
                    student_id=student_id,
                    course_code=course_code,
                    registered_on=date.today(),
                )
            )

    def drop(self, student_id: str, course_code: str) -> None:
        with self._lock:
            if self.registrations.find(student_id, course_code) is None:
                raise RegistrationNotFound(
                    f"{student_id} is not registered in {course_code}"
                )
            self.registrations.delete(student_id, course_code)

    def list_for_student(self, student_id: str) -> list[Registration]:
        if self.students.get(student_id) is None:
            raise StudentNotFound(f"unknown student: {student_id}")
        return self.registrations.list_for_student(student_id)

    def list_for_course(self, course_code: str) -> list[Registration]:
        if self.courses.get(course_code) is None:
            raise CourseNotFound(f"unknown course: {course_code}")
        return self.registrations.list_for_course(course_code)
