import os
from pathlib import Path

from sqlalchemy import Column, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "catalog.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String, unique=True, nullable=False)

    instructors = relationship("Instructor", back_populates="department")
    courses = relationship("Course", back_populates="department")


class Instructor(Base):
    __tablename__ = "instructors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    office = Column(String, nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)

    department = relationship("Department", back_populates="instructors")
    courses = relationship("Course", back_populates="instructor")


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    course_code = Column(String, unique=True, nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    credits = Column(Integer, nullable=False)
    instructor_id = Column(Integer, ForeignKey("instructors.id"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)

    instructor = relationship("Instructor", back_populates="courses")
    department = relationship("Department", back_populates="courses")


class Prerequisite(Base):
    __tablename__ = "prerequisites"

    course_id = Column(Integer, ForeignKey("courses.id"), primary_key=True)
    prerequisite_id = Column(Integer, ForeignKey("courses.id"), primary_key=True)


def ensure_db() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        if session.query(Department).count() == 0:
            seed_database()


def seed_database() -> None:
    with SessionLocal() as session:
        if session.query(Department).count() > 0:
            return

        departments = [
            Department(id=1, name="Computer Science", code="CS"),
            Department(id=2, name="Mathematics", code="MTH"),
            Department(id=3, name="Physics", code="PHY"),
        ]
        session.add_all(departments)
        session.flush()

        instructors = [
            Instructor(id=1, name="Ada Lopez", email="ada.lopez@university.edu", office="CS-204", department_id=1),
            Instructor(id=2, name="Benjamin Park", email="ben.park@university.edu", office="CS-118", department_id=1),
            Instructor(id=3, name="Carmen Singh", email="carmen.singh@university.edu", office="MTH-305", department_id=2),
            Instructor(id=4, name="David Chen", email="david.chen@university.edu", office="MTH-221", department_id=2),
            Instructor(id=5, name="Elaine Roberts", email="elaine.roberts@university.edu", office="PHY-112", department_id=3),
        ]
        session.add_all(instructors)
        session.flush()

        courses = [
            Course(id=1, course_code="CS101", title="Introduction to Programming", description="A foundational course on programming principles and problem solving.", credits=3, instructor_id=1, department_id=1),
            Course(id=2, course_code="CS201", title="Data Structures", description="Covers common data structures, algorithmic analysis, and implementation strategies.", credits=4, instructor_id=2, department_id=1),
            Course(id=3, course_code="CS202", title="Algorithms", description="Explores algorithm design, correctness, and computational complexity.", credits=4, instructor_id=2, department_id=1),
            Course(id=4, course_code="CS203", title="Computer Architecture", description="Introduces instruction sets, memory hierarchy, and processor organization.", credits=3, instructor_id=1, department_id=1),
            Course(id=5, course_code="CS301", title="Operating Systems", description="Studies process management, memory allocation, and concurrency in modern operating systems.", credits=4, instructor_id=2, department_id=1),
            Course(id=6, course_code="CS350", title="Database Systems", description="Covers relational databases, transactions, query processing, and schema design.", credits=4, instructor_id=1, department_id=1),
            Course(id=7, course_code="CS351", title="Machine Learning", description="Introduces supervised learning, model evaluation, and feature engineering.", credits=4, instructor_id=2, department_id=1),
            Course(id=8, course_code="MTH101", title="Calculus I", description="Covers limits, derivatives, and applications of single-variable calculus.", credits=4, instructor_id=3, department_id=2),
            Course(id=9, course_code="MTH201", title="Discrete Mathematics", description="Covers logic, combinatorics, and formal proof techniques used in computing.", credits=3, instructor_id=4, department_id=2),
            Course(id=10, course_code="MTH202", title="Calculus II", description="Covers integration, sequences, series, and multivariable methods.", credits=4, instructor_id=4, department_id=2),
        ]
        session.add_all(courses)
        session.flush()

        prerequisite_rows = [
            Prerequisite(course_id=2, prerequisite_id=1),
            Prerequisite(course_id=3, prerequisite_id=2),
            Prerequisite(course_id=4, prerequisite_id=1),
            Prerequisite(course_id=5, prerequisite_id=2),
            Prerequisite(course_id=6, prerequisite_id=2),
            Prerequisite(course_id=6, prerequisite_id=3),
            Prerequisite(course_id=7, prerequisite_id=2),
            Prerequisite(course_id=7, prerequisite_id=9),
            Prerequisite(course_id=10, prerequisite_id=8),
        ]
        session.add_all(prerequisite_rows)
        session.commit()
