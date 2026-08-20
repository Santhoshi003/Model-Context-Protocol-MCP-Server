from __future__ import annotations

from typing import Any

import networkx as nx
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from src.database import Course, Department, Instructor, Prerequisite, SessionLocal


def search_courses(query: str, department_code: str | None = None) -> list[dict[str, Any]]:
    with SessionLocal() as session:
        q = session.query(Course.course_code, Course.title, Course.credits).join(Department, Course.department_id == Department.id)
        like_term = f"%{query.strip().lower()}%"
        q = q.filter(
            or_(
                func.lower(Course.title).like(like_term),
                func.lower(Course.course_code).like(like_term),
                func.lower(Course.description).like(like_term),
            )
        )
        if department_code:
            q = q.filter(func.upper(Department.code) == department_code.strip().upper())
        rows = q.order_by(Course.course_code).all()
        return [{"course_code": row[0], "title": row[1], "credits": row[2]} for row in rows]


def get_course_prerequisites(course_code: str) -> dict[str, Any]:
    with SessionLocal() as session:
        course = session.query(Course).filter(Course.course_code == course_code.upper()).first()
        if course is None:
            return {"error": "Course not found"}

        rows = (
            session.query(Course.course_code, Course.title)
            .join(Prerequisite, Prerequisite.prerequisite_id == Course.id)
            .filter(Prerequisite.course_id == course.id)
            .order_by(Course.course_code)
            .all()
        )
        return {
            "course_code": course.course_code,
            "prerequisites": [{"course_code": row[0], "title": row[1]} for row in rows],
        }


def lookup_instructor(instructor_name: str) -> dict[str, Any]:
    with SessionLocal() as session:
        instructor = (
            session.query(Instructor, Department)
            .join(Department, Instructor.department_id == Department.id)
            .filter(func.lower(Instructor.name) == instructor_name.strip().lower())
            .first()
        )
        if instructor is None:
            return {"error": "Instructor not found"}
        instructor_row, department = instructor
        return {"name": instructor_row.name, "email": instructor_row.email, "department_name": department.name}


def get_prerequisite_graph(course_code: str) -> dict[str, Any]:
    with SessionLocal() as session:
        course = session.query(Course).filter(Course.course_code == course_code.upper()).first()
        if course is None:
            return {"nodes": [], "edges": []}

        graph = nx.DiGraph()
        all_courses = session.query(Course.course_code).all()
        for (code,) in all_courses:
            graph.add_node(code)

        rows = (
            session.query(Course.course_code, Prerequisite.prerequisite_id)
            .join(Prerequisite, Prerequisite.course_id == Course.id)
            .all()
        )
        for course_name, prereq_id in rows:
            prereq_code = session.query(Course.course_code).filter(Course.id == prereq_id).scalar()
            if prereq_code:
                graph.add_edge(prereq_code, course_name)

        target = course.course_code
        all_related = {target}.union(nx.ancestors(graph, target))
        relevant_edges = [
            {"source": source, "target": target_node}
            for source, target_node in graph.edges()
            if source in all_related and target_node in all_related
        ]
        nodes = [{"id": node} for node in sorted(all_related)]
        return {"nodes": nodes, "edges": relevant_edges}


def get_course_descriptions() -> str:
    with SessionLocal() as session:
        rows = (
            session.query(Course.course_code, Course.title, Course.description)
            .order_by(Course.course_code)
            .all()
        )
        return "\n".join(f"[{code}] {title}: {description}" for code, title, description in rows)


def get_department_directory() -> str:
    with SessionLocal() as session:
        rows = session.query(Department.name, Department.code).order_by(Department.code).all()
        return "\n".join(f"{name} ({code})" for name, code in rows)
