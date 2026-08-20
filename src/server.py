from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import Response
from mcp.server import MCPServer

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.catalog_service import (
    get_course_descriptions,
    get_course_prerequisites,
    get_department_directory,
    get_prerequisite_graph,
    lookup_instructor,
    search_courses,
)
from src.database import ensure_db

server = MCPServer(
    "university-course-catalog",
    title="University Course Catalog",
    description="Query the university catalog for courses, instructors, and prerequisites.",
    version="1.0.0",
)


@server.tool(name="search_courses", description="Search the university course catalog by keyword and optionally filter by department code. Returns a list of matching courses with code, title, and credits.")
def search_courses_tool(query: str, department_code: str | None = None) -> list[dict[str, Any]]:
    return search_courses(query=query, department_code=department_code)


@server.tool(name="get_prerequisites", description="Return the direct prerequisites for a given course code. Returns the course code and an array of prerequisite course codes and titles.")
def get_prerequisites_tool(course_code: str) -> dict[str, Any]:
    result = get_course_prerequisites(course_code)
    if "error" in result:
        return {"error": result["error"]}
    return result


@server.tool(name="lookup_instructor", description="Look up an instructor by full name and return their email and department.")
def lookup_instructor_tool(instructor_name: str) -> dict[str, Any]:
    result = lookup_instructor(instructor_name)
    if "error" in result:
        return {"error": result["error"]}
    return result


@server.tool(name="get_prerequisite_graph", description="Return the full prerequisite graph for a course using adjacency-list format with source prerequisite -> target course edges.")
def prerequisite_graph_tool(course_code: str) -> dict[str, Any]:
    return get_prerequisite_graph(course_code)


@server.resource("resource://course_descriptions", name="course_descriptions", description="A formatted text resource listing every course in the catalog and its description.")
def course_descriptions_resource() -> str:
    return get_course_descriptions()


@server.resource("resource://department_directory", name="department_directory", description="A formatted text resource listing each department and its code.")
def department_directory_resource() -> str:
    return get_department_directory()


@server.prompt(name="course_comparison_template", description="Generate a comparison table for two courses.")
def course_comparison_template(course_code_1: str, course_code_2: str) -> str:
    return (
        f"Create a table comparing the following two courses: {course_code_1} and {course_code_2}. "
        "Include columns for Title, Credits, Description, and Prerequisites."
    )


@server.custom_route("/health", methods=["GET"])
async def health_check(request) -> Response:
    return Response(content='{"status": "ok"}', media_type="application/json")


app = server.streamable_http_app(host="0.0.0.0", streamable_http_path="/mcp")


def main() -> None:
    ensure_db()
    uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")


if __name__ == "__main__":
    main()
