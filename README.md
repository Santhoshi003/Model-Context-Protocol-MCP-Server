# University Course Catalog MCP Server

This project exposes a university course catalog through a Model Context Protocol (MCP) server so large language model clients can query offerings, prerequisites, and faculty information in a structured and validated way.

## Overview

The server provides:

- Course search tools for catalog lookups
- Prerequisite queries and dependency graphs
- Instructor lookup by name
- Course and department resources for LLM context
- A reusable prompt template for course comparisons
- A SQLite-backed local data store seeded with sample academic data

## Project structure

- `src/server.py` — MCP server and HTTP entry point
- `src/database.py` — SQLAlchemy models and database initialization
- `src/catalog_service.py` — business logic for catalog queries
- `data/seed.py` — database seeding script
- `data/catalog.db` — local SQLite database
- `Dockerfile` — container definition
- `docker-compose.yml` — service orchestration
- `.env.example` — environment variable template

## Local setup

1. Create and activate a Python 3.12 virtual environment.
2. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Seed the SQLite database:

   ```bash
   python data/seed.py
   ```

4. Start the MCP server:

   ```bash
   python src/server.py
   ```

5. Access the health endpoint:

   ```bash
   curl http://localhost:8080/health
   ```

## Docker

Build and run the app with one command:

```bash
docker compose up
```

The app listens on port `8080` and mounts the local `./data` directory into the container to preserve the database across restarts.

The committed `data/catalog.db` is already seeded. The container also creates the schema and seeds the database automatically if the file is missing or empty.

## Environment variables

Copy `.env.example` to `.env` when running the application outside Compose. The only application setting is:

- `DATABASE_URL` — SQLAlchemy database URL. The default is `sqlite:///./data/catalog.db`.

Compose sets this value automatically, so no additional configuration is required for `docker compose up`.

## MCP tools

### `search_courses`

Searches the course catalog by keyword and optionally filters by department code.

Example:

```json
{"query": "programming", "department_code": "CS"}
```

Returns course code, title, and credits.

### `get_prerequisites`

Returns the direct prerequisite chain for a course.

Example:

```json
{"course_code": "CS201"}
```

### `lookup_instructor`

Finds an instructor record by name and returns their email and department.

Example:

```json
{"instructor_name": "Ada Lopez"}
```

### `get_prerequisite_graph`

Returns a full dependency graph for a course using an adjacency-list structure.

Example:

```json
{"course_code": "CS301"}
```

## Resources

### `course_descriptions`

A plain-text resource containing the course catalog, with each entry formatted as:

```text
[CS101] Introduction to Programming: A foundational course on programming principles.
```

### `department_directory`

A plain-text resource listing departments and codes, such as:

```text
Computer Science (CS)
```

## Prompt template

The `course_comparison_template` prompt helps an LLM compare two courses using placeholders:

```text
Create a table comparing the following two courses: {{course_code_1}} and {{course_code_2}}. Include columns for Title, Credits, Description, and Prerequisites.
```

## Example natural language queries

- "Find all intro-level courses in the Computer Science department."
- "What are the prerequisites of CS301?"
- "Who is the instructor for MTH202?"
- "Compare CS201 and CS202 for a student planning a degree roadmap."
- "Show me the full prerequisite graph for CS350."

## Notes

- The database uses SQLite for portability and evaluation simplicity.
- The server is designed to be consumed by an MCP-compatible client or agent.
- The data is seeded automatically when the application starts if the database is empty.
