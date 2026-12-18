"""
courses.py - Course Management Module for Smart Academic Task Assistant (S.A.)
Handles university course CRUD, validation (credit_hours > 0, unique course_code),
syllabus tracking, and linkage to academic tasks and GPA calculations.
"""

from typing import Any, Dict, List, Optional
import storage


def get_all_courses(search: Optional[str] = None) -> List[Dict[str, Any]]:
    """Fetches all registered courses, optionally filtered by keyword."""
    data = storage.load_data()
    courses = data.get("courses", [])

    if search and isinstance(search, str):
        query = search.strip().lower()
        courses = [
            c for c in courses
            if query in c.get("course_code", "").lower()
            or query in c.get("course_name", "").lower()
            or query in c.get("instructor", "").lower()
        ]

    # Annotate courses with their active task counts
    tasks = data.get("tasks", [])
    for course in courses:
        code = course.get("course_code", "").upper()
        active_count = sum(1 for t in tasks if t.get("course_code", "").upper() == code and not t.get("completed", False))
        course["active_tasks_count"] = active_count

    return courses


def get_course_by_code(course_code: str) -> Optional[Dict[str, Any]]:
    """Retrieves a single course by its unique code (case-insensitive)."""
    data = storage.load_data()
    code_upper = course_code.strip().upper()
    for course in data.get("courses", []):
        if course.get("course_code", "").upper() == code_upper:
            # Annotate active task count
            tasks = data.get("tasks", [])
            course["active_tasks_count"] = sum(
                1 for t in tasks if t.get("course_code", "").upper() == code_upper and not t.get("completed", False)
            )
            return course
    return None


def add_course(course_payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Registers a new course.
    Validations:
      - course_code must be provided and unique.
      - credit_hours must be an integer > 0.
      - syllabus_progress must be between 0 and 100.
    """
    raw_code = course_payload.get("course_code", "")
    if not raw_code or not str(raw_code).strip():
        raise ValueError("Course code is required (e.g., CS204).")
    
    code_upper = str(raw_code).strip().upper()
    course_name = str(course_payload.get("course_name", "")).strip()
    if not course_name:
        raise ValueError("Course name/title is required.")

    try:
        credit_hours = int(course_payload.get("credit_hours", 3))
        if credit_hours <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        raise ValueError("Credit hours must be a positive integer greater than 0.")

    try:
        syllabus_progress = int(course_payload.get("syllabus_progress", 0))
        syllabus_progress = max(0, min(100, syllabus_progress))
    except (ValueError, TypeError):
        syllabus_progress = 0

    grade = course_payload.get("grade")
    target_grade = course_payload.get("target_grade", grade or "A")
    instructor = str(course_payload.get("instructor", "Faculty Academic Lead")).strip()
    room = str(course_payload.get("room", "Campus Hall")).strip()

    data = storage.load_data()
    existing_codes = {c.get("course_code", "").upper() for c in data.get("courses", [])}
    if code_upper in existing_codes:
        raise ValueError(f"Course with code '{code_upper}' already exists.")

    new_course = {
        "course_code": code_upper,
        "course_name": course_name,
        "credit_hours": credit_hours,
        "grade": grade,
        "target_grade": target_grade,
        "syllabus_progress": syllabus_progress,
        "instructor": instructor,
        "room": room,
        "active_tasks_count": 0
    }

    data["courses"].append(new_course)
    storage.save_data(data)

    # Auto trigger GPA recalculation whenever courses change
    try:
        import gpa
        gpa.calculate_and_save_gpa()
    except Exception as e:
        print(f"[courses.py] GPA auto-recalc warning: {e}")

    return new_course


def update_course(course_code: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Updates an existing course."""
    code_upper = course_code.strip().upper()
    data = storage.load_data()
    
    course_idx = None
    for idx, c in enumerate(data.get("courses", [])):
        if c.get("course_code", "").upper() == code_upper:
            course_idx = idx
            break

    if course_idx is None:
        raise ValueError(f"Course with code '{code_upper}' not found.")

    target = data["courses"][course_idx]

    # Handle renaming course_code if requested
    new_code = updates.get("course_code")
    if new_code:
        new_code_clean = str(new_code).strip().upper()
        if new_code_clean != code_upper:
            existing_codes = {c.get("course_code", "").upper() for c in data["courses"]}
            if new_code_clean in existing_codes:
                raise ValueError(f"Course code '{new_code_clean}' already in use.")
            target["course_code"] = new_code_clean
            # Cascade update linked tasks
            for task in data.get("tasks", []):
                if task.get("course_code", "").upper() == code_upper:
                    task["course_code"] = new_code_clean
            code_upper = new_code_clean

    if "course_name" in updates:
        target["course_name"] = str(updates["course_name"]).strip()

    if "credit_hours" in updates:
        try:
            credits_val = int(updates["credit_hours"])
            if credits_val <= 0:
                raise ValueError()
            target["credit_hours"] = credits_val
        except (ValueError, TypeError):
            raise ValueError("Credit hours must be a positive integer greater than 0.")

    if "grade" in updates:
        target["grade"] = updates["grade"]

    if "target_grade" in updates:
        target["target_grade"] = updates["target_grade"]

    if "syllabus_progress" in updates:
        try:
            target["syllabus_progress"] = max(0, min(100, int(updates["syllabus_progress"])))
        except (ValueError, TypeError):
            pass

    if "instructor" in updates:
        target["instructor"] = str(updates["instructor"]).strip()

    if "room" in updates:
        target["room"] = str(updates["room"]).strip()

    data["courses"][course_idx] = target
    storage.save_data(data)

    # Recalculate GPA
    try:
        import gpa
        gpa.calculate_and_save_gpa()
    except Exception as e:
        print(f"[courses.py] GPA auto-recalc warning: {e}")

    return target


def delete_course(course_code: str) -> bool:
    """Deletes a course and updates storage and GPA."""
    code_upper = course_code.strip().upper()
    data = storage.load_data()
    initial_len = len(data.get("courses", []))
    data["courses"] = [c for c in data.get("courses", []) if c.get("course_code", "").upper() != code_upper]

    if len(data["courses"]) == initial_len:
        return False

    storage.save_data(data)

    # Recalculate GPA
    try:
        import gpa
        gpa.calculate_and_save_gpa()
    except Exception as e:
        print(f"[courses.py] GPA auto-recalc warning: {e}")

    return True


def get_courses_summary() -> Dict[str, Any]:
    """Computes high-level analytics over registered courses."""
    data = storage.load_data()
    courses = data.get("courses", [])
    total_courses = len(courses)
    total_credits = sum(int(c.get("credit_hours", 0)) for c in courses)
    
    avg_syllabus = 0
    if total_courses > 0:
        avg_syllabus = round(sum(int(c.get("syllabus_progress", 0)) for c in courses) / total_courses, 1)

    return {
        "total_courses": total_courses,
        "total_credits": total_credits,
        "average_syllabus_progress": avg_syllabus
    }
