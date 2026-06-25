"""Student-related models for the CRUD application."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Course:
    """Stores the basic information for a course."""

    course_name: str
    course_id: str

    def validate(self) -> None:
        """Validate required course fields."""
        if not self.course_name.strip():
            raise ValueError("Course name cannot be empty.")
        if not self.course_id.strip():
            raise ValueError("Course ID cannot be empty.")

    def to_dict(self) -> dict[str, str]:
        """Convert the course into a JSON-friendly dictionary."""
        return {"course_name": self.course_name, "course_id": self.course_id}

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Course":
        """Create a course object from saved data."""
        course = cls(
            course_name=data.get("course_name", ""),
            course_id=data.get("course_id", ""),
        )
        course.validate()
        return course


@dataclass
class StudentCourse:
    """Stores a student's enrolled course and grade."""

    course_name: str
    course_id: str
    grade: float = 0.0

    def validate(self) -> None:
        """Validate the enrolled course entry."""
        if not self.course_name.strip():
            raise ValueError("Course name cannot be empty.")
        if not self.course_id.strip():
            raise ValueError("Course ID cannot be empty.")
        if not 0 <= self.grade <= 100:
            raise ValueError("Grade must be between 0 and 100.")

    def to_dict(self) -> dict[str, str | float]:
        """Convert the enrolled course into a JSON-friendly dictionary."""
        return {
            "course_name": self.course_name,
            "course_id": self.course_id,
            "grade": self.grade,
        }

    @classmethod
    def from_course(cls, course: Course) -> "StudentCourse":
        """Create a student course entry with the default grade."""
        return cls(course_name=course.course_name, course_id=course.course_id, grade=0.0)

    @classmethod
    def from_dict(cls, data: dict[str, str | float]) -> "StudentCourse":
        """Create an enrolled course entry from saved data."""
        student_course = cls(
            course_name=str(data.get("course_name", "")),
            course_id=str(data.get("course_id", "")),
            grade=float(data.get("grade", 0)),
        )
        student_course.validate()
        return student_course


@dataclass
class Student:
    """Stores student details and enrolled courses."""

    student_id: str
    full_name: str
    age: int
    degree_program: str
    university: str
    email: str
    courses: list[StudentCourse] = field(default_factory=list)

    def validate(self) -> None:
        """Validate required student fields."""
        if not self.student_id.strip():
            raise ValueError("Student ID cannot be empty.")
        if not self.full_name.strip():
            raise ValueError("Full name cannot be empty.")
        if self.age <= 0:
            raise ValueError("Age must be greater than 0.")
        if not self.degree_program.strip():
            raise ValueError("Degree program cannot be empty.")
        if not self.university.strip():
            raise ValueError("University cannot be empty.")
        if not self.email.strip():
            raise ValueError("Email cannot be empty.")
        email_value = self.email.strip()
        # Keep email validation simple and readable for this project.
        if " " in email_value or "@" not in email_value:
            raise ValueError("Email must be a valid email address.")
        local_part, domain_part = email_value.split("@", maxsplit=1)
        if not local_part or "." not in domain_part or domain_part.startswith(".") or domain_part.endswith("."):
            raise ValueError("Email must be a valid email address.")

    def add_course(self, course: Course) -> None:
        """Enroll the student in a course with a default grade of 0."""
        if self.has_course(course.course_id):
            raise ValueError(f"Student already enrolled in {course.course_id}.")
        self.courses.append(StudentCourse.from_course(course))

    def has_course(self, course_id: str) -> bool:
        """Check whether the student is enrolled in the given course."""
        return any(item.course_id == course_id for item in self.courses)

    def remove_course(self, course_id: str) -> None:
        """Remove a course from the student's course list."""
        if not self.has_course(course_id):
            raise ValueError(f"Student is not enrolled in {course_id}.")
        self.courses = [item for item in self.courses if item.course_id != course_id]

    def set_grade(self, course_id: str, grade: float) -> None:
        """Update the student's grade for a specific course."""
        if not 0 <= grade <= 100:
            raise ValueError("Grade must be between 0 and 100.")
        for item in self.courses:
            if item.course_id == course_id:
                item.grade = grade
                return
        raise ValueError(f"Student is not enrolled in {course_id}.")

    def update_course_details(self, course: Course) -> None:
        """Sync course name changes into the student record."""
        for item in self.courses:
            if item.course_id == course.course_id:
                item.course_name = course.course_name

    def to_dict(self) -> dict[str, object]:
        """Convert the student into a JSON-friendly dictionary."""
        return {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "age": self.age,
            "degree_program": self.degree_program,
            "university": self.university,
            "email": self.email,
            # Each student keeps their own course-grade list.
            "courses": [course.to_dict() for course in self.courses],
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Student":
        """Create a student object from saved data."""
        student = cls(
            student_id=str(data.get("student_id", "")),
            full_name=str(data.get("full_name", "")),
            age=int(data.get("age", 0)),
            degree_program=str(data.get("degree_program", "")),
            university=str(data.get("university", "")),
            email=str(data.get("email", "")),
            courses=[
                StudentCourse.from_dict(course_data)
                for course_data in data.get("courses", [])
                if isinstance(course_data, dict)
            ],
        )
        student.validate()
        return student
