"""
app.py - Main Web Server & RESTful API Router for Smart Academic Task Assistant (S.A.)
Implements high-performance FastAPI backend with endpoints for Auth, Dashboard,
Courses, Tasks (with Smart Auto-Sort), Weighted GPA Calculator, and Persistent JSON Storage.
Runs locally via `uvicorn app:app --reload` and deploys seamlessly to Render, Railway, PythonAnywhere.
"""

import os
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.responses import FileResponse, JSONResponse

import storage
import courses
import tasks
import gpa

# Initialize FastAPI application
app = FastAPI(
    title="Smart Academic Task Assistant (S.A.) API",
    description="Backend engine for course management, auto-sorted deadlines, and weighted GPA calculations.",
    version="2.4.0"
)

# Enable CORS for open frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure data.json and static directories exist
storage.init_data_if_missing()
os.makedirs("templates", exist_ok=True)
os.makedirs("static/assets", exist_ok=True)

# Mount static assets
app.mount("/static", StaticFiles(directory="static"), name="static")


# ============================================================================
# Pydantic Request Models for Strong Validation
# ============================================================================

class ProfileUpdateModel(BaseModel):
    full_name: str
    student_id: Optional[str] = "849-POLY"
    major: Optional[str] = "Computer Science"
    email: Optional[str] = "student@university.edu"
    semester: Optional[str] = "Active Academic Term"
    standing: Optional[str] = "Good Standing"


class LoginModel(BaseModel):
    username_or_email: str
    password: Optional[str] = None
    remember_me: Optional[bool] = True


class RegisterModel(BaseModel):
    full_name: str
    student_id: Optional[str] = "849-POLY"
    major: Optional[str] = "Polytechnic Computer Science"
    email: str
    password: Optional[str] = None


class CourseCreateModel(BaseModel):
    course_code: str = Field(..., example="CS204")
    course_name: str = Field(..., example="Data Structures & Algorithms")
    credit_hours: int = Field(3, ge=1, le=10, example=3)
    grade: Optional[str] = Field("A", example="A")
    target_grade: Optional[str] = Field("A", example="A")
    syllabus_progress: Optional[int] = Field(70, ge=0, le=100)
    instructor: Optional[str] = Field("Faculty Academic Lead")
    room: Optional[str] = Field("Campus Hall")


class CourseUpdateModel(BaseModel):
    course_code: Optional[str] = None
    course_name: Optional[str] = None
    credit_hours: Optional[int] = Field(None, ge=1, le=10)
    grade: Optional[str] = None
    target_grade: Optional[str] = None
    syllabus_progress: Optional[int] = Field(None, ge=0, le=100)
    instructor: Optional[str] = None
    room: Optional[str] = None


class TaskCreateModel(BaseModel):
    title: str = Field(..., example="Algorithm Analysis & Big-O Benchmark Report")
    course_code: str = Field("CS204", example="CS204")
    due_date: str = Field(..., example="2026-11-21T23:59:00")
    priority: str = Field("high", example="high")
    completed: Optional[bool] = False
    description: Optional[str] = ""
    type: Optional[str] = "Assignment #3"
    weight: Optional[str] = "Worth 10% of Final Grade"


class TaskUpdateModel(BaseModel):
    title: Optional[str] = None
    course_code: Optional[str] = None
    due_date: Optional[str] = None
    priority: Optional[str] = None
    completed: Optional[bool] = None
    description: Optional[str] = None
    type: Optional[str] = None
    weight: Optional[str] = None


class GpaRecalculateModel(BaseModel):
    results_released: Optional[bool] = None
    override_grades: Optional[Dict[str, str]] = None


class GpaToggleModeModel(BaseModel):
    results_released: bool


# ============================================================================
# API Routes: Authentication & Student Profile
# ============================================================================

@app.get("/api/auth/profile")
def get_student_profile():
    """Returns current active student profile from data.json."""
    data = storage.load_data()
    return {
        "success": True,
        "profile": data.get("student_profile", {})
    }


@app.post("/api/auth/profile")
def update_student_profile(payload: ProfileUpdateModel):
    """Updates student profile in data.json."""
    data = storage.load_data()
    profile = data.setdefault("student_profile", {})
    profile["full_name"] = payload.full_name
    if payload.student_id:
        profile["student_id"] = payload.student_id
    if payload.major:
        profile["major"] = payload.major
    if payload.email:
        profile["email"] = payload.email
    if payload.semester:
        profile["semester"] = payload.semester
    if payload.standing:
        profile["standing"] = payload.standing
    
    storage.save_data(data)
    return {"success": True, "message": "Profile updated successfully.", "profile": profile}


@app.post("/api/auth/login")
def login_student(payload: LoginModel):
    """Simulates student authentication and returns active profile."""
    data = storage.load_data()
    profile = data.get("student_profile", {})
    # Update profile email/name if provided
    if "@" in payload.username_or_email:
        profile["email"] = payload.username_or_email
    elif payload.username_or_email.strip():
        profile["full_name"] = payload.username_or_email.strip()
    storage.save_data(data)
    return {
        "success": True,
        "message": f"Welcome back, {profile.get('full_name')}!",
        "profile": profile
    }


@app.post("/api/auth/register")
def register_student(payload: RegisterModel):
    """Registers a new student profile and persists to data.json."""
    data = storage.load_data()
    profile = {
        "full_name": payload.full_name,
        "student_id": payload.student_id or "",
        "major": payload.major or "",
        "email": payload.email,
        "semester": "Active Academic Term",
        "standing": "Good Standing",
        "avatar_url": "/static/assets/logo-emblem.png"
    }
    data["student_profile"] = profile
    storage.save_data(data)
    return {
        "success": True,
        "message": f"Profile created for {payload.full_name}.",
        "profile": profile
    }


# ============================================================================
# API Routes: Dashboard & Aggregated Analytics
# ============================================================================

@app.get("/api/dashboard")
def get_dashboard_summary():
    """
    Returns aggregated KPIs, GPA analytics, task breakdown, course list,
    and upcoming deadlines for the Academic Dashboard screen.
    """
    courses_list = courses.get_all_courses()
    tasks_list = tasks.get_all_tasks()
    courses_summary = courses.get_courses_summary()
    tasks_summary = tasks.get_tasks_summary()
    gpa_data = gpa.get_gpa_summary()
    data = storage.load_data()

    # Calculate task distribution for donut chart
    total_tasks = tasks_summary["total"]
    completed_tasks = tasks_summary["completed"]
    urgent_tasks = tasks_summary["due_soon_48h"]
    in_progress_tasks = max(0, total_tasks - completed_tasks - urgent_tasks)

    # Historical / Trend GPA points (for the area line chart)
    current_gpa = gpa_data.get("cumulative_gpa", 3.78)
    trend_history = [
        {"term": "Fall '23", "gpa": 3.45},
        {"term": "Spring '24", "gpa": 3.60},
        {"term": "Summer '24", "gpa": 3.72},
        {"term": "Fall '24 (Current)", "gpa": current_gpa}
    ]

    return {
        "success": True,
        "student_profile": data.get("student_profile", {}),
        "kpis": {
            "cumulative_gpa": current_gpa,
            "max_gpa": 4.00,
            "gpa_delta_text": "+0.12 this term",
            "enrolled_courses_count": courses_summary["total_courses"],
            "total_credit_hours": courses_summary["total_credits"],
            "upcoming_deadlines_count": tasks_summary["pending"],
            "due_soon_count": tasks_summary["due_soon_48h"],
            "task_completion_rate": tasks_summary["completion_rate"],
            "completed_tasks_count": tasks_summary["completed"],
            "total_tasks_count": total_tasks,
            "academic_standing": gpa_data.get("academic_standing", "Dean's Honor List")
        },
        "trend_history": trend_history,
        "task_breakdown": {
            "total": total_tasks,
            "completed": completed_tasks,
            "completed_pct": round((completed_tasks / total_tasks * 100) if total_tasks else 0, 1),
            "in_progress": in_progress_tasks,
            "in_progress_pct": round((in_progress_tasks / total_tasks * 100) if total_tasks else 0, 1),
            "urgent": urgent_tasks,
            "urgent_pct": round((urgent_tasks / total_tasks * 100) if total_tasks else 0, 1)
        },
        "courses": courses_list,
        "upcoming_tasks": [t for t in tasks_list if not t.get("completed", False)][:5]
    }


# ============================================================================
# API Routes: Course Management
# ============================================================================

@app.get("/api/courses")
def list_courses(search: Optional[str] = None):
    """Fetches all registered university courses with search filtering."""
    course_list = courses.get_all_courses(search=search)
    summary = courses.get_courses_summary()
    return {
        "success": True,
        "courses": course_list,
        "summary": summary
    }


@app.get("/api/courses/{course_code}")
def get_course(course_code: str):
    """Retrieves a single course by code."""
    c = courses.get_course_by_code(course_code)
    if not c:
        raise HTTPException(status_code=404, detail=f"Course '{course_code}' not found.")
    return {"success": True, "course": c}


@app.post("/api/courses", status_code=status.HTTP_201_CREATED)
def create_course(payload: CourseCreateModel):
    """Adds a new course."""
    try:
        new_course = courses.add_course(payload.model_dump())
        return {
            "success": True,
            "message": f"Course {new_course['course_code']} added successfully.",
            "course": new_course
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/courses/{course_code}")
def update_course_endpoint(course_code: str, payload: CourseUpdateModel):
    """Updates an existing course."""
    try:
        updated = courses.update_course(course_code, payload.model_dump(exclude_unset=True))
        return {
            "success": True,
            "message": f"Course {course_code} updated.",
            "course": updated
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/courses/{course_code}")
def delete_course_endpoint(course_code: str):
    """Deletes a course."""
    success = courses.delete_course(course_code)
    if not success:
        raise HTTPException(status_code=404, detail=f"Course '{course_code}' not found.")
    return {
        "success": True,
        "message": f"Course {course_code} deleted successfully."
    }


# ============================================================================
# API Routes: Tasks & Deadlines (Smart Auto-Sort)
# ============================================================================

@app.get("/api/tasks")
def list_tasks(
    filter_by: str = "all",
    course_code: Optional[str] = None,
    search: Optional[str] = None
):
    """
    Fetches tasks auto-sorted by due_date ascending (nearest deadline first)
    with dynamic countdown badges.
    """
    items = tasks.get_all_tasks(filter_by=filter_by, course_code=course_code, search=search)
    summary = tasks.get_tasks_summary()
    return {
        "success": True,
        "tasks": items,
        "summary": summary
    }


@app.get("/api/tasks/{task_id}")
def get_task(task_id: str):
    """Retrieves a single task by ID."""
    t = tasks.get_task_by_id(task_id)
    if not t:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    return {"success": True, "task": t}


@app.post("/api/tasks", status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateModel):
    """Creates a new academic task and auto-sorts."""
    try:
        new_task = tasks.add_task(payload.model_dump())
        return {
            "success": True,
            "message": "Task created and sorted by nearest deadline.",
            "task": new_task
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/tasks/{task_id}")
def update_task_endpoint(task_id: str, payload: TaskUpdateModel):
    """Updates an academic task and re-sorts."""
    try:
        updated = tasks.update_task(task_id, payload.model_dump(exclude_unset=True))
        return {
            "success": True,
            "message": "Task updated.",
            "task": updated
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/tasks/{task_id}/toggle")
def toggle_task(task_id: str):
    """Toggles task completed status."""
    try:
        updated = tasks.toggle_task_completion(task_id)
        return {
            "success": True,
            "message": f"Task marked as {'completed' if updated.get('completed') else 'pending'}.",
            "task": updated
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.delete("/api/tasks/{task_id}")
def delete_task_endpoint(task_id: str):
    """Deletes an academic task."""
    success = tasks.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    return {
        "success": True,
        "message": f"Task {task_id} deleted."
    }


# ============================================================================
# API Routes: Weighted GPA Calculator
# ============================================================================

@app.get("/api/gpa")
def get_gpa_data():
    """Returns current weighted GPA calculations, course breakdown, and quality points."""
    data = gpa.get_gpa_summary()
    return {
        "success": True,
        "gpa": data
    }


@app.post("/api/gpa/calculate")
def recalculate_gpa(payload: GpaRecalculateModel):
    """
    Recalculates weighted GPA on-the-fly with hypothetical grade overrides
    or official toggle state.
    """
    result = gpa.calculate_and_save_gpa(
        results_released=payload.results_released,
        override_grades=payload.override_grades
    )
    return {
        "success": True,
        "gpa": result
    }


@app.post("/api/gpa/toggle-results-mode")
def toggle_gpa_mode(payload: GpaToggleModeModel):
    """Toggles calculation mode between official transcript records and hypothetical scenario analysis."""
    result = gpa.toggle_results_released(payload.results_released)
    return {
        "success": True,
        "message": f"Calculation mode switched to {'Official Transcript' if payload.results_released else 'Projected Scenario'}.",
        "gpa": result
    }


@app.post("/api/gpa/course-grade")
def update_course_grade_api(course_code: str = Query(...), grade: str = Query(...)):
    """Updates a single course's grade and recalculates GPA."""
    try:
        result = gpa.update_course_grade_and_recalc(course_code, grade)
        return {"success": True, "gpa": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# API Routes: Data Persistence, Export & Demo Controls
# ============================================================================

@app.get("/api/storage/export")
def export_storage():
    """Exports raw data.json as a downloadable JSON object."""
    data = storage.load_data()
    return JSONResponse(
        content=data,
        headers={"Content-Disposition": "attachment; filename=smart_academic_data.json"}
    )


@app.post("/api/storage/reset")
def reset_storage():
    """Clears all courses and tasks, resetting to empty template."""
    clean = storage.reset_data()
    gpa.calculate_and_save_gpa()
    return {
        "success": True,
        "message": "Storage reset to pristine blank schema.",
        "data": clean
    }


@app.post("/api/storage/sample-data")
def reload_sample_data():
    """Loads the rich demo Polytechnic CS student dataset."""
    sample = storage.load_sample_data()
    gpa.calculate_and_save_gpa()
    return {
        "success": True,
        "message": "Sample academic dataset restored successfully.",
        "data": sample
    }


# ============================================================================
# Front-end Template & SPA Route Handling
# ============================================================================

@app.get("/")
@app.get("/dashboard")
@app.get("/courses")
@app.get("/tasks")
@app.get("/tasks-and-deadlines")
@app.get("/gpa")
@app.get("/gpa-calculator")
@app.get("/login")
@app.get("/register")
@app.get("/analytics")
def serve_index_page():
    """Serves the unified Frosted Glassmorphic web application."""
    index_path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse(
        {"status": "Smart Academic Task Assistant API Live", "docs_url": "/docs"}
    )
