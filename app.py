"""Entry point for the student course CRUD application."""

from pathlib import Path

from university_manager import UniversityManager


def main() -> None:
    """Start the CRUD application."""
    data_file = Path(__file__).resolve().parent / "student_course_data.json"
    manager = UniversityManager(data_file)
    manager.run()


if __name__ == "__main__":
    main()
