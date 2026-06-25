"""University manager module for the CRUD application."""

from __future__ import annotations

import json
from pathlib import Path

from student import Course, Student


class UniversityManager:
    """Handles CRUD operations and saving/loading data."""

    def __init__(self, data_file: str | Path) -> None:
        self.data_file = Path(data_file)
        self.students: dict[str, Student] = {}
        self.courses: dict[str, Course] = {}

    def load_data(self) -> None:
        """Load saved students and courses from a JSON file."""
        if not self.data_file.exists():
            return
        try:
            raw_data = json.loads(self.data_file.read_text(encoding="utf-8"))
            self.students = {
                item["student_id"]: Student.from_dict(item)
                for item in raw_data.get("students", [])
            }
            self.courses = {
                item["course_id"]: Course.from_dict(item)
                for item in raw_data.get("courses", [])
            }
        except (OSError, json.JSONDecodeError, ValueError) as error:
            raise ValueError(f"Could not load saved data: {error}") from error

    def save_data(self) -> None:
        """Save all students and courses into a JSON file."""
        payload = {
            "students": [student.to_dict() for student in self.students.values()],
            "courses": [course.to_dict() for course in self.courses.values()],
        }
        try:
            # Store everything in one file to keep the project simple.
            self.data_file.write_text(json.dumps(payload, indent=4), encoding="utf-8")
        except OSError as error:
            raise ValueError(f"Could not save data: {error}") from error

    def add_student(
        self,
        student_id: str,
        full_name: str,
        age: int,
        degree_program: str,
        university: str,
        email: str,
    ) -> None:
        """Create a new student."""
        normalized_id = student_id.strip().upper()
        if normalized_id in self.students:
            raise ValueError(f"Student {normalized_id} already exists.")
        student = Student(
            student_id=normalized_id,
            full_name=full_name.strip(),
            age=age,
            degree_program=degree_program.strip(),
            university=university.strip(),
            email=email.strip(),
        )
        student.validate()
        self.students[normalized_id] = student

    def list_students(self) -> str:
        """Return a readable list of students."""
        if not self.students:
            return "No students found."

        lines = []
        for student in sorted(self.students.values(), key=lambda item: item.student_id):
            lines.append(
                f"{student.student_id} | {student.full_name} | Age: {student.age} | "
                f"{student.degree_program} | {student.university} | {student.email} | "
                f"Courses: {len(student.courses)}"
            )
        return "\n".join(lines)

    def get_student(self, student_id: str) -> Student:
        """Find a student by ID."""
        normalized_id = student_id.strip().upper()
        if normalized_id not in self.students:
            raise ValueError(f"Student {normalized_id} not found.")
        return self.students[normalized_id]

    def update_student(
        self,
        student_id: str,
        full_name: str,
        age: int,
        degree_program: str,
        university: str,
        email: str,
    ) -> None:
        """Update an existing student."""
        student = self.get_student(student_id)
        student.full_name = full_name.strip()
        student.age = age
        student.degree_program = degree_program.strip()
        student.university = university.strip()
        student.email = email.strip()
        student.validate()

    def delete_student(self, student_id: str) -> None:
        """Delete a student by ID."""
        student = self.get_student(student_id)
        del self.students[student.student_id]

    def add_course(self, course_name: str, course_id: str) -> None:
        """Create a new course."""
        normalized_id = course_id.strip().upper()
        if normalized_id in self.courses:
            raise ValueError(f"Course {normalized_id} already exists.")
        course = Course(course_name=course_name.strip(), course_id=normalized_id)
        course.validate()
        self.courses[normalized_id] = course

    def list_courses(self) -> str:
        """Return a readable list of courses."""
        if not self.courses:
            return "No courses found."

        lines = []
        for course in sorted(self.courses.values(), key=lambda item: item.course_id):
            lines.append(f"{course.course_id} | {course.course_name}")
        return "\n".join(lines)

    def get_course(self, course_id: str) -> Course:
        """Find a course by ID."""
        normalized_id = course_id.strip().upper()
        if normalized_id not in self.courses:
            raise ValueError(f"Course {normalized_id} not found.")
        return self.courses[normalized_id]

    def update_course(self, course_id: str, course_name: str) -> None:
        """Update an existing course and sync student course names."""
        course = self.get_course(course_id)
        course.course_name = course_name.strip()
        course.validate()
        # Keep student course snapshots aligned with the master course name.
        for student in self.students.values():
            student.update_course_details(course)

    def delete_course(self, course_id: str) -> None:
        """Delete a course and remove it from all students."""
        course = self.get_course(course_id)
        del self.courses[course.course_id]
        for student in self.students.values():
            if student.has_course(course.course_id):
                student.remove_course(course.course_id)

    def enroll_student_in_course(self, student_id: str, course_id: str) -> None:
        """Add a course to a student's course list."""
        student = self.get_student(student_id)
        course = self.get_course(course_id)
        student.add_course(course)

    def remove_student_course(self, student_id: str, course_id: str) -> None:
        """Remove a course from a student's course list."""
        student = self.get_student(student_id)
        student.remove_course(course_id.strip().upper())

    def update_grade(self, student_id: str, course_id: str, grade: float) -> None:
        """Update a student's grade for a course."""
        student = self.get_student(student_id)
        student.set_grade(course_id.strip().upper(), grade)

    def student_details(self, student_id: str) -> str:
        """Return full details for one student."""
        student = self.get_student(student_id)
        lines = [
            f"Student ID: {student.student_id}",
            f"Full Name: {student.full_name}",
            f"Age: {student.age}",
            f"Degree Program: {student.degree_program}",
            f"University: {student.university}",
            f"Email: {student.email}",
            "Courses:",
        ]
        if not student.courses:
            lines.append("  None")
        else:
            for course in student.courses:
                lines.append(
                    f"  {course.course_id} | {course.course_name} | Grade: {course.grade}"
                )
        return "\n".join(lines)

    def menu_text(self) -> str:
        """Return the simple interactive menu."""
        return (
            "\nSimple Student Course CRUD\n"
            "1. Add student\n"
            "2. List students\n"
            "3. Update student\n"
            "4. Delete student\n"
            "5. Add course\n"
            "6. List courses\n"
            "7. Update course\n"
            "8. Delete course\n"
            "9. Enroll student in course\n"
            "10. Remove student from course\n"
            "11. Update grade\n"
            "12. View student details\n"
            "13. Save data\n"
            "0. Exit\n"
        )

    def prompt(self, message: str) -> str:
        """Read and trim user input."""
        return input(message).strip()

    def run(self) -> None:
        """Run the menu-driven application."""
        try:
            self.load_data()
        except ValueError as error:
            print(f"Load error: {error}")

        while True:
            try:
                print(self.menu_text())
                choice = self.prompt("Select an option: ")

                if choice == "1":
                    self.add_student(
                        self.prompt("Student ID: "),
                        self.prompt("Full Name: "),
                        int(self.prompt("Age: ")),
                        self.prompt("Degree Program: "),
                        self.prompt("University: "),
                        self.prompt("Email: "),
                    )
                    print("Student added successfully.")
                elif choice == "2":
                    print(f"\n{self.list_students()}")
                elif choice == "3":
                    self.update_student(
                        self.prompt("Student ID: "),
                        self.prompt("Full Name: "),
                        int(self.prompt("Age: ")),
                        self.prompt("Degree Program: "),
                        self.prompt("University: "),
                        self.prompt("Email: "),
                    )
                    print("Student updated successfully.")
                elif choice == "4":
                    self.delete_student(self.prompt("Student ID: "))
                    print("Student deleted successfully.")
                elif choice == "5":
                    self.add_course(
                        self.prompt("Course Name: "),
                        self.prompt("Course ID: "),
                    )
                    print("Course added successfully.")
                elif choice == "6":
                    print(f"\n{self.list_courses()}")
                elif choice == "7":
                    self.update_course(
                        self.prompt("Course ID: "),
                        self.prompt("New Course Name: "),
                    )
                    print("Course updated successfully.")
                elif choice == "8":
                    self.delete_course(self.prompt("Course ID: "))
                    print("Course deleted successfully.")
                elif choice == "9":
                    self.enroll_student_in_course(
                        self.prompt("Student ID: "),
                        self.prompt("Course ID: "),
                    )
                    print("Student enrolled successfully.")
                elif choice == "10":
                    self.remove_student_course(
                        self.prompt("Student ID: "),
                        self.prompt("Course ID: "),
                    )
                    print("Student course removed successfully.")
                elif choice == "11":
                    self.update_grade(
                        self.prompt("Student ID: "),
                        self.prompt("Course ID: "),
                        float(self.prompt("Grade: ")),
                    )
                    print("Grade updated successfully.")
                elif choice == "12":
                    print(f"\n{self.student_details(self.prompt('Student ID: '))}")
                elif choice == "13":
                    self.save_data()
                    print("Data saved successfully.")
                elif choice == "0":
                    self.save_data()
                    print("Data saved. Goodbye.")
                    break
                else:
                    print("Invalid option. Please choose a valid number.")
            except ValueError as error:
                print(f"Input error: {error}")
