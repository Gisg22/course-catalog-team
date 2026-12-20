"""Idempotent startup seed for Docker and fresh databases.

Unlike seed.sql / seed_users.py (which TRUNCATE tables), this script only
inserts starter data when the database tables are empty, so restarts preserve
existing data and never create duplicates.
"""

from sqlalchemy import select

from db import SessionLocal
from models import Course, Enrollment, Student, User
from security import password_hash
from seed_users import USERS

COURSES = [
    {
        "id": "modern-frontend",
        "title": "Modern Frontend: React & Next.js",
        "description": "React 19, Server Components, and the App Router.",
        "credits": 5,
        "is_elective": False,
        "likes": 24,
        "level": "intermediate",
    },
    {
        "id": "backend-fastapi",
        "title": "Backend Foundations: FastAPI",
        "description": "Async REST APIs in Python with FastAPI and Pydantic.",
        "credits": 5,
        "is_elective": False,
        "likes": 19,
        "level": "beginner",
    },
    {
        "id": "databases-postgresql",
        "title": "Relational Databases: PostgreSQL",
        "description": "Schemas, SQLAlchemy, and migrations with Alembic.",
        "credits": 5,
        "is_elective": False,
        "likes": 15,
        "level": "intermediate",
    },
    {
        "id": "api-design",
        "title": "API Design: REST vs GraphQL",
        "description": "Comparing REST and GraphQL in one hands-on project.",
        "credits": 4,
        "is_elective": True,
        "likes": 11,
        "level": "advanced",
    },
    {
        "id": "web-security",
        "title": "Web Security Essentials",
        "description": "JWT/OAuth2, XSS, CSRF, and SQL injection defense.",
        "credits": 4,
        "is_elective": False,
        "likes": 21,
        "level": "intermediate",
    },
    {
        "id": "ai-integration",
        "title": "AI/LLM Integration",
        "description": "LLM features in an app via the OpenAI API.",
        "credits": 5,
        "is_elective": True,
        "likes": 32,
        "level": "advanced",
    },
]

STUDENTS = [
    ("Aigerim Sadykova", "aigerim@example.com"),
    ("Daniyar Bekov", "daniyar@example.com"),
    ("Asel Omarova", "asel@example.com"),
]

# (course_id, student_email)
ENROLLMENTS = [
    ("modern-frontend", "aigerim@example.com"),
    ("ai-integration", "aigerim@example.com"),
    ("modern-frontend", "daniyar@example.com"),
    ("backend-fastapi", "daniyar@example.com"),
    ("ai-integration", "daniyar@example.com"),
    ("ai-integration", "asel@example.com"),
]


def seed_if_empty() -> None:
    with SessionLocal() as db:
        has_courses = db.scalar(select(Course.id).limit(1)) is not None
        if not has_courses:
            for item in COURSES:
                db.add(Course(**item))

            student_by_email: dict[str, Student] = {}
            for name, email in STUDENTS:
                student = Student(name=name, email=email)
                db.add(student)
                student_by_email[email] = student

            db.flush()

            for course_id, email in ENROLLMENTS:
                db.add(
                    Enrollment(
                        course_id=course_id,
                        student_id=student_by_email[email].id,
                    )
                )
            print(
                f"seeded catalog: {len(COURSES)} courses, "
                f"{len(STUDENTS)} students, {len(ENROLLMENTS)} enrollments"
            )
        else:
            print("catalog seed skipped (data already exists)")

        has_users = db.scalar(select(User.id).limit(1)) is not None
        if not has_users:
            students = db.scalars(select(Student)).all()
            id_by_email = {s.email: s.id for s in students}
            for email, role, _student_index, password in USERS:
                linked_student_id = (
                    id_by_email.get(email) if role == "student" else None
                )
                db.add(
                    User(
                        email=email,
                        role=role,
                        student_id=linked_student_id,
                        password_hash=password_hash.hash(password),
                    )
                )
            print(f"seeded users: {len(USERS)}")
        else:
            print("users seed skipped (data already exists)")

        db.commit()


if __name__ == "__main__":
    seed_if_empty()
