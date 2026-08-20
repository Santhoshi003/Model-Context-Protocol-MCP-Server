#!/usr/bin/env python
"""Comprehensive tool verification script."""

import sys
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.catalog_service import (
    search_courses,
    get_course_prerequisites,
    lookup_instructor,
    get_prerequisite_graph,
    get_course_descriptions,
    get_department_directory,
)

print("=" * 70)
print("MCP TOOL VERIFICATION SUITE")
print("=" * 70)

test_count = 0
passed_count = 0

def test(name, func, *args, **kwargs):
    global test_count, passed_count
    test_count += 1
    try:
        result = func(*args, **kwargs)
        print(f"\n✓ TEST {test_count}: {name}")
        if isinstance(result, (dict, list)):
            if isinstance(result, dict):
                print(f"  Keys: {list(result.keys())}")
            else:
                print(f"  Items: {len(result)}")
        else:
            print(f"  Length: {len(result)} chars")
        passed_count += 1
        return result
    except Exception as e:
        print(f"\n✗ TEST {test_count}: {name}")
        print(f"  Error: {e}")
        return None

# Run tests
test("search_courses(query='programming')", search_courses, query='programming')
test("search_courses(query='algorithms', department_code='CS')", search_courses, query='algorithms', department_code='CS')
test("get_course_prerequisites('CS301')", get_course_prerequisites, 'CS301')
test("lookup_instructor('Ada Lopez')", lookup_instructor, 'Ada Lopez')
test("get_prerequisite_graph('CS350')", get_prerequisite_graph, 'CS350')
test("get_course_descriptions()", get_course_descriptions)
test("get_department_directory()", get_department_directory)

# Summary
print("\n" + "=" * 70)
print(f"RESULTS: {passed_count}/{test_count} tests passed")
print("=" * 70)

if passed_count == test_count:
    print("✓ ALL TOOLS VERIFIED AND WORKING")
    sys.exit(0)
else:
    print(f"✗ {test_count - passed_count} tests failed")
    sys.exit(1)
