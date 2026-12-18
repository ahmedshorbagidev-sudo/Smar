"""
storage.py - Data Persistence Engine for Smart Academic Task Assistant (S.A.)
Handles thread-safe reading and writing to data.json, schema initialization,
input validation, safe error handling, and demo sample data management.
"""

import json
import os
import threading
from datetime import datetime
from typing import Any, Dict, Optional

# Base file path
DATA_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")

# Thread lock for concurrent safe operations
_file_lock = threading.RLock()


def get_default_schema() -> Dict[str, Any]:
    """Returns the pristine initial schema for a student."""
    return {
        "student_profile": {
            "full_name": "Ahmed El Shorbagi",
            "student_id": "1233456789",
            "major": " Computer Science",
            "email": "student@sut.edu.eg",
            "semester": "Fall Semester 2026 • Week 9",
            "standing": "Dean's Honor List",
            "avatar_url": "/static/assets/logo-emblem.png"
        },
        "courses": [],
        "tasks": [],
        "gpa_settings": {
            "results_released": True,
            "cumulative_gpa": 0.0,
            "semester_gpa": 0.0,
            "total_credit_hours": 0,
            "total_quality_points": 0.0,
            "academic_standing": "Good Standing",
            "last_calculated": datetime.now().isoformat()
        }
    }


def get_sample_data() -> Dict[str, Any]:
    """
    Returns realistic academic seed data derived strictly from the reference mockups
    (Polytechnic CS curriculum, courses CS204, MATH301, CS305, ENG102, PHY201, AI101).
    """
    return {
        "student_profile": {
            "full_name": "Nour El-Din",
            "student_id": "849-POLY",
            "major": "Polytechnic Computer Science",
            "email": "nour.eldin@polytechnic.edu",
            "semester": "Fall Semester 2024 • Week 9",
            "standing": "Dean's Honor List",
            "avatar_url": "/static/assets/logo-emblem.png"
        },
        "courses": [
            {
                "course_code": "CS204",
                "course_name": "Data Structures & Algorithms",
                "credit_hours": 3,
                "grade": "A",
                "target_grade": "A",
                "syllabus_progress": 78,
                "instructor": "Prof. Dr. Mostafa",
                "room": "Room 302B"
            },
            {
                "course_code": "MATH301",
                "course_name": "Discrete Mathematics & Logic",
                "credit_hours": 3,
                "grade": "A-",
                "target_grade": "A-",
                "syllabus_progress": 65,
                "instructor": "Prof. Sarah Adel",
                "room": "Hall C"
            },
            {
                "course_code": "CS305",
                "course_name": "Database Systems & SQL",
                "credit_hours": 4,
                "grade": "A",
                "target_grade": "A",
                "syllabus_progress": 82,
                "instructor": "Dr. Tarek Hamed",
                "room": "Computing Wing Lab 2"
            },
            {
                "course_code": "ENG102",
                "course_name": "Technical Writing & Ethics",
                "credit_hours": 2,
                "grade": "B+",
                "target_grade": "B+",
                "syllabus_progress": 90,
                "instructor": "Prof. Karen Miller",
                "room": "Virtual Lab"
            },
            {
                "course_code": "PHY201",
                "course_name": "Applied Physics for Computing",
                "credit_hours": 3,
                "grade": "A-",
                "target_grade": "A-",
                "syllabus_progress": 70,
                "instructor": "Dr. Sherif Zaki",
                "room": "Physics Lab 1"
            },
            {
                "course_code": "AI101",
                "course_name": "Introduction to Artificial Intelligence",
                "credit_hours": 3,
                "grade": "A+",
                "target_grade": "A+",
                "syllabus_progress": 85,
                "instructor": "Prof. Hany Omar",
                "room": "Auditorium A"
            }
        ],
        "tasks": [
            {
                "id": "task-1",
                "title": "Algorithm Analysis & Big-O Benchmark Report",
                "course_code": "CS204",
                "due_date": "2026-11-21T23:59:00",
                "priority": "high",
                "completed": False,
                "description": "Analyze empirical execution time and space complexity across dense and sparse graph structures.",
                "type": "Assignment #3",
                "weight": "Worth 10% of Final Grade"
            },
            {
                "id": "task-2",
                "title": "Discrete Mathematics Problem Set #4 - Graph Theory & Proofs",
                "course_code": "MATH301",
                "due_date": "2026-11-23T23:59:00",
                "priority": "high",
                "completed": False,
                "description": "Complete exercises 4.1 through 4.8 on Euler tours, Hamiltonian cycles, and planar embeddings.",
                "type": "Homework",
                "weight": "PDF Submission"
            },
            {
                "id": "task-3",
                "title": "Database Relational Schema & 3NF Normalization Diagram",
                "course_code": "CS305",
                "due_date": "2026-11-27T23:59:00",
                "priority": "med",
                "completed": False,
                "description": "Design schema in Crow's Foot notation ensuring Third Normal Form decomposition for inventory subsystem.",
                "type": "Midterm Project Milestone 1",
                "weight": "Group Submission"
            },
            {
                "id": "task-4",
                "title": "Technical Engineering Proposal Draft Review",
                "course_code": "ENG102",
                "due_date": "2026-12-01T23:59:00",
                "priority": "low",
                "completed": False,
                "description": "Review literature citation integrity according to IEEE formatting standards with collaborative group.",
                "type": "Team Milestone",
                "weight": "Draft Revision"
            },
            {
                "id": "task-5",
                "title": "AI Search Algorithms Jupyter Notebook Quiz",
                "course_code": "AI101",
                "due_date": "2026-11-15T23:59:00",
                "priority": "med",
                "completed": True,
                "description": "A* Search heuristic calculation and minimax tree traversal evaluation.",
                "type": "Lab Assessment",
                "weight": "Grade: 100/100"
            },
            {
                "id": "task-6",
                "title": "Physics Semiconductor Lab Simulation Analysis",
                "course_code": "PHY201",
                "due_date": "2026-11-16T23:59:00",
                "priority": "low",
                "completed": True,
                "description": "Simulation data export and V-I curve plotting for p-n junction diode.",
                "type": "Lab Report",
                "weight": "Grade: 95/100"
            }
        ],
        "gpa_settings": {
            "results_released": True,
            "cumulative_gpa": 3.78,
            "semester_gpa": 3.82,
            "total_credit_hours": 18,
            "total_quality_points": 68.80,
            "academic_standing": "Magna Cum Laude",
            "last_calculated": datetime.now().isoformat()
        }
    }


def validate_schema(data: Any) -> Dict[str, Any]:
    """
    Validates and repairs the in-memory dictionary to match the application schema,
    ensuring corrupted or missing keys never cause unhandled exceptions.
    Preserves empty schemas cleanly.
    """
    default = get_default_schema()
    if not isinstance(data, dict):
        return default

    # Validate student_profile
    if "student_profile" not in data or not isinstance(data["student_profile"], dict):
        data["student_profile"] = {}

    # Validate courses
    if "courses" not in data or not isinstance(data["courses"], list):
        data["courses"] = []
    
    # Validate tasks
    if "tasks" not in data or not isinstance(data["tasks"], list):
        data["tasks"] = []

    # Validate gpa_settings
    if "gpa_settings" not in data or not isinstance(data["gpa_settings"], dict):
        data["gpa_settings"] = {
            "results_released": True,
            "cumulative_gps": 0
        }

    return data


def init_data_if_missing() -> Dict[str, Any]:
    """Initializes data.json with sample data if it does not exist."""
    with _file_lock:
        if not os.path.exists(DATA_FILE_PATH):
            sample = get_sample_data()
            save_data(sample)
            return sample
        return load_data()


def load_data() -> Dict[str, Any]:
    """Thread-safe read from data.json with validation."""
    with _file_lock:
        if not os.path.exists(DATA_FILE_PATH):
            return init_data_if_missing()
        
        try:
            with open(DATA_FILE_PATH, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return get_sample_data()
                data = json.loads(content)
                return validate_schema(data)
        except (json.JSONDecodeError, IOError) as e:
            # Fallback safely to sample data in case of file corruption
            print(f"[storage.py] Warning: Error reading data.json ({e}). Restoring sample schema.")
            fallback = get_sample_data()
            save_data(fallback)
            return fallback


def save_data(data: Dict[str, Any]) -> bool:
    """Thread-safe atomic write to data.json."""
    with _file_lock:
        validated = validate_schema(data)
        temp_path = f"{DATA_FILE_PATH}.tmp"
        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(validated, f, indent=2, ensure_ascii=False)
            
            # Atomic replace on Windows/POSIX
            if os.path.exists(DATA_FILE_PATH):
                os.replace(temp_path, DATA_FILE_PATH)
            else:
                os.rename(temp_path, DATA_FILE_PATH)
            return True
        except Exception as e:
            print(f"[storage.py] Error saving data.json: {e}")
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass
            return False


def load_sample_data() -> Dict[str, Any]:
    """Forces reloading the full sample demo dataset."""
    with _file_lock:
        sample = get_sample_data()
        save_data(sample)
        return sample


def reset_data() -> Dict[str, Any]:
    """Resets data to a fresh blank schema."""
    with _file_lock:
        blank = get_default_schema()
        save_data(blank)
        return blank
