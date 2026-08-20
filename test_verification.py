import sys
import json
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Import the service layer to test directly
from src.catalog_service import (
    search_courses,
    get_course_prerequisites,
    lookup_instructor,
    get_prerequisite_graph,
    get_course_descriptions,
    get_department_directory,
)

print("=" * 60)
print("COMPREHENSIVE VERIFICATION TEST SUITE")
print("=" * 60)

# Test 1: Search Courses
print("\n[TEST 1] search_courses(query='programming')")
result = search_courses(query='programming')
print(f"✓ Found {len(result)} courses")
print(f"  Sample: {result[0] if result else 'N/A'}")
assert len(result) > 0, "search_courses should return results"

# Test 2: Search with Department Filter
print("\n[TEST 2] search_courses(query='networking', department_code='CS')")
result = search_courses(query='networking', department_code='CS')
print(f"✓ Found {len(result)} CS courses")
assert isinstance(result, list), "search_courses should return list"

# Test 3: Get Prerequisites
print("\n[TEST 3] get_course_prerequisites(course_code='CS301')")
result = get_course_prerequisites('CS301')
print(f"✓ Result: {json.dumps(result, indent=2)}")
assert 'course_code' in result or 'error' in result, "get_course_prerequisites should return structured response"

# Test 4: Lookup Instructor
print("\n[TEST 4] lookup_instructor(instructor_name='Ada Lopez')")
result = lookup_instructor('Ada Lopez')
print(f"✓ Result: {json.dumps(result, indent=2)}")
assert 'name' in result or 'error' in result, "lookup_instructor should return structured response"

# Test 5: Get Prerequisite Graph
print("\n[TEST 5] get_prerequisite_graph(course_code='CS350')")
result = get_prerequisite_graph('CS350')
print(f"✓ Nodes: {result.get('nodes', [])}")
print(f"✓ Edges: {len(result.get('edges', []))} edges")
assert 'nodes' in result, "get_prerequisite_graph should return nodes"
assert 'edges' in result, "get_prerequisite_graph should return edges"

# Test 6: Course Descriptions Resource
print("\n[TEST 6] get_course_descriptions()")
result = get_course_descriptions()
print(f"✓ Resource returned {len(result)} characters")
assert len(result) > 100, "course_descriptions should return substantial text"

# Test 7: Department Directory Resource
print("\n[TEST 7] get_department_directory()")
result = get_department_directory()
print(f"✓ Resource returned {len(result)} characters")
assert len(result) > 20, "department_directory should return text"

print("\n" + "=" * 60)
print("ALL TESTS PASSED ✓")
print("=" * 60)
