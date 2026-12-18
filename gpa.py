"""
gpa.py - Weighted GPA Calculator Engine for Smart Academic Task Assistant (S.A.)
Implements exact weighted 4.0 scale GPA calculation, letter grade conversions,
the 'Results Released? (Yes / No)' official vs projected workflow, and persistence to data.json.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
import storage

# Standard 4.0 university letter grade to grade points mapping
GRADE_POINTS_MAP = {
    "A+": 4.00,
    "A": 4.00,
    "A-": 3.70,
    "B+": 3.30,
    "B": 3.00,
    "B-": 2.70,
    "C+": 2.30,
    "C": 2.00,
    "D": 1.00,
    "F": 0.00
}


def get_grade_points(grade_str: Optional[str]) -> float:
    """Converts a letter grade or numeric string to standard grade points."""
    if not grade_str:
        return 4.00
    cleaned = str(grade_str).strip().upper()
    if cleaned in GRADE_POINTS_MAP:
        return GRADE_POINTS_MAP[cleaned]
    try:
        val = float(cleaned)
        return max(0.0, min(4.0, val))
    except ValueError:
        return 0.00


def get_academic_standing(gpa: float) -> str:
    """Computes university academic standing honor designation based on GPA."""
    if gpa >= 3.80:
        return "Summa Cum Laude • Dean's Highest Honors"
    elif gpa >= 3.65:
        return "Magna Cum Laude"
    elif gpa >= 3.50:
        return "Cum Laude"
    elif gpa >= 3.00:
        return "Good Standing • Dean's List"
    elif gpa >= 2.00:
        return "Satisfactory Academic Standing"
    else:
        return "Academic Warning"


def calculate_and_save_gpa(
    results_released: Optional[bool] = None,
    override_grades: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """
    Computes exact weighted GPA:
      Quality Points = Credit Hours * Grade Points
      Weighted GPA = Sum(Quality Points) / Sum(Credit Hours)
    
    If results_released is True: uses official 'grade' field.
    If results_released is False: uses 'target_grade' or hypothetical projections.
    Persists calculations to data.json.
    """
    data = storage.load_data()
    courses = data.get("courses", [])
    gpa_settings = data.get("gpa_settings", {})

    if results_released is not None:
        is_official = bool(results_released)
    else:
        is_official = bool(gpa_settings.get("results_released", True))

    total_credits = 0
    total_quality_points = 0.0
    detailed_rows: List[Dict[str, Any]] = []

    for course in courses:
        code = course.get("course_code", "").upper()
        credits_val = int(course.get("credit_hours", 3))

        # Check for user-selected grade overrides in the calculator table
        if override_grades and code in override_grades:
            active_grade = override_grades[code]
        elif is_official:
            active_grade = course.get("grade") or course.get("target_grade") or "A"
        else:
            active_grade = course.get("target_grade") or course.get("grade") or "A"

        pts = get_grade_points(active_grade)
        qp = round(credits_val * pts, 2)

        total_credits += credits_val
        total_quality_points += qp

        detailed_rows.append({
            "course_code": code,
            "course_name": course.get("course_name", "Academic Course"),
            "credit_hours": credits_val,
            "selected_grade": active_grade,
            "grade_points": pts,
            "earned_quality_points": qp,
            "status": "Official Record" if is_official else "Projected Scenario"
        })

    # Exact weighted division
    if total_credits > 0:
        weighted_gpa = round(total_quality_points / total_credits, 2)
    else:
        weighted_gpa = 0.00

    standing = get_academic_standing(weighted_gpa)
    now_iso = datetime.now().isoformat()

    # Update gpa_settings
    gpa_settings["results_released"] = is_official
    gpa_settings["cumulative_gpa"] = weighted_gpa
    gpa_settings["semester_gpa"] = weighted_gpa
    gpa_settings["total_credit_hours"] = total_credits
    gpa_settings["total_quality_points"] = round(total_quality_points, 2)
    gpa_settings["academic_standing"] = standing
    gpa_settings["last_calculated"] = now_iso

    data["gpa_settings"] = gpa_settings
    storage.save_data(data)

    return {
        "results_released": is_official,
        "cumulative_gpa": weighted_gpa,
        "semester_gpa": weighted_gpa,
        "total_credit_hours": total_credits,
        "total_quality_points": round(total_quality_points, 2),
        "academic_standing": standing,
        "last_calculated": now_iso,
        "courses_breakdown": detailed_rows
    }


def update_course_grade_and_recalc(course_code: str, grade: str, is_target: bool = False) -> Dict[str, Any]:
    """Updates a single course grade in data.json and recalculates GPA."""
    code_upper = course_code.strip().upper()
    data = storage.load_data()
    found = False

    for c in data.get("courses", []):
        if c.get("course_code", "").upper() == code_upper:
            if is_target:
                c["target_grade"] = grade.strip().upper()
            else:
                c["grade"] = grade.strip().upper()
                c["target_grade"] = grade.strip().upper()
            found = True
            break

    if not found:
        raise ValueError(f"Course '{code_upper}' not found.")

    storage.save_data(data)
    return calculate_and_save_gpa()


def toggle_results_released(state: bool) -> Dict[str, Any]:
    """Switches calculation mode between official transcript records and projected scenario analysis."""
    return calculate_and_save_gpa(results_released=state)


def get_gpa_summary() -> Dict[str, Any]:
    """Retrieves current GPA settings and breakdown."""
    data = storage.load_data()
    gpa_settings = data.get("gpa_settings", {})
    return calculate_and_save_gpa(results_released=gpa_settings.get("results_released", True))
