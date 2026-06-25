# Simple Student Course CRUD

This project is a simple Python application for managing students, courses, and grades.

## Student Schema

- `student_id`
- `full_name`
- `age`
- `degree_program`
- `university`
- `email`
- `courses`

Each student course entry contains:

- `course_name`
- `course_id`
- `grade`

If no grade is entered yet, the default grade is `0`.

## Course Schema

- `course_name`
- `course_id`

## Features

- Create, read, update, and delete students
- Create, read, update, and delete courses
- Enroll a student in a course
- Remove a course from a student
- Update student grades
- Save and load data from one JSON file

## Project Structure

- `app.py` - application entry point
- `student.py` - student, course, and grade-related models
- `university_manager.py` - CRUD operations and menu handling
- `student_course_data.json` - saved application data created after running the app

## Run

```bash
python app.py
```
