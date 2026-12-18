"""
tasks.py - Tasks & Deadlines Engine with Smart Auto-Sort for Smart Academic Task Assistant (S.A.)
Implements full CRUD, strict ascending auto-sort by due_date (nearest deadline first),
and dynamic countdown badges (e.g., "Due Tomorrow • 14 Hours Left", "Overdue", "Due in 2 Days").
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import storage


def parse_datetime_safely(date_str: str) -> datetime:
    """Parses various date/time representations into a naive local datetime."""
    if not date_str:
        return datetime.max
    
    clean_str = str(date_str).strip()
    # Try ISO formats
    for fmt in (
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%b %d, %Y, %I:%M %p",
        "%b %d, %Y",
        "%b %d, %I:%M %p",
        "%b %d"
    ):
        try:
            return datetime.strptime(clean_str, fmt)
        except ValueError:
            continue

    # Fallback with fromisoformat
    try:
        dt = datetime.fromisoformat(clean_str)
        if dt.tzinfo:
            dt = dt.replace(tzinfo=None)
        return dt
    except Exception:
        return datetime.max


def compute_countdown_badge(due_date_str: str, completed: bool = False) -> Dict[str, Any]:
    """
    Computes dynamic countdown metrics and badge presentation derived from
    the Frosted Glass Warm Orange (#F5824A) and Sky Blue design guidelines.
    """
    if completed:
        return {
            "status": "completed",
            "badge_text": "Completed • Safe Saved",
            "urgency": "none",
            "hours_remaining": None,
            "badge_classes": "bg-secondary-fixed/50 text-on-secondary-fixed",
            "icon": "check_circle"
        }

    due_dt = parse_datetime_safely(due_date_str)
    if due_dt == datetime.max:
        return {
            "status": "upcoming",
            "badge_text": "No Deadline Specified",
            "urgency": "low",
            "hours_remaining": 9999,
            "badge_classes": "bg-surface-container-low text-on-surface-variant",
            "icon": "schedule"
        }

    now = datetime.now()
    diff = due_dt - now
    total_seconds = diff.total_seconds()
    total_hours = total_seconds / 3600.0
    total_days = int(diff.days)

    if total_seconds < 0:
        # Overdue
        abs_hours = int(abs(total_hours))
        if abs_hours < 24:
            text = f"Overdue • {abs_hours}h ago"
        else:
            abs_days = int(abs(diff.days))
            text = f"Overdue by {abs_days} Day{'s' if abs_days > 1 else ''}"
        return {
            "status": "overdue",
            "badge_text": text,
            "urgency": "critical",
            "hours_remaining": total_hours,
            "badge_classes": "bg-error-container text-on-error-container font-bold shadow-sm animate-pulse",
            "icon": "warning"
        }
    elif total_hours <= 12:
        hours_left = max(1, int(total_hours))
        return {
            "status": "urgent",
            "badge_text": f"Due Today • {hours_left} Hours Left",
            "urgency": "critical",
            "hours_remaining": total_hours,
            "badge_classes": "bg-tertiary-fixed text-on-tertiary-fixed font-bold shadow-[0_4px_16px_rgba(225,114,60,0.3)] animate-pulse",
            "icon": "timer"
        }
    elif total_hours <= 24:
        return {
            "status": "urgent",
            "badge_text": f"Due Tomorrow • {int(total_hours)} Hours Left",
            "urgency": "high",
            "hours_remaining": total_hours,
            "badge_classes": "bg-tertiary-fixed text-on-tertiary-fixed font-bold shadow-[0_4px_16px_rgba(225,114,60,0.25)]",
            "icon": "notifications_active"
        }
    elif total_days <= 2:
        return {
            "status": "soon",
            "badge_text": f"Due in 2 Days ({due_dt.strftime('%b %d')})",
            "urgency": "medium",
            "hours_remaining": total_hours,
            "badge_classes": "bg-secondary-fixed/60 text-on-secondary-fixed font-semibold",
            "icon": "pace"
        }
    elif total_days <= 7:
        return {
            "status": "upcoming",
            "badge_text": f"Due in {total_days} Days ({due_dt.strftime('%b %d')})",
            "urgency": "medium",
            "hours_remaining": total_hours,
            "badge_classes": "bg-secondary-fixed/40 text-on-secondary-fixed font-semibold",
            "icon": "calendar_today"
        }
    else:
        return {
            "status": "normal",
            "badge_text": f"Due in {total_days} Days ({due_dt.strftime('%b %d')})",
            "urgency": "low",
            "hours_remaining": total_hours,
            "badge_classes": "bg-surface-container-high text-on-surface-variant font-medium",
            "icon": "schedule"
        }


def format_task_payload(task: Dict[str, Any]) -> Dict[str, Any]:
    """Appends computed countdown badge and metadata to a task."""
    task_copy = dict(task)
    badge = compute_countdown_badge(
        task_copy.get("due_date", ""),
        task_copy.get("completed", False)
    )
    task_copy["countdown"] = badge
    task_copy["hours_remaining"] = badge.get("hours_remaining")
    return task_copy


def get_all_tasks(
    filter_by: str = "all",
    course_code: Optional[str] = None,
    search: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Fetches tasks with SMART AUTO-SORT:
    Always sorted in ascending order by due_date (nearest deadline first).
    Completed tasks sit neatly at the tail unless filtered.
    """
    data = storage.load_data()
    raw_tasks = data.get("tasks", [])

    # Process and annotate
    enriched = [format_task_payload(t) for t in raw_tasks]

    # Smart Auto-Sort: Ascending due_date (nearest deadline first)
    # Sort key: completed flag first (uncompleted first), then parsed datetime
    enriched.sort(
        key=lambda item: (
            1 if item.get("completed", False) else 0,
            parse_datetime_safely(item.get("due_date", ""))
        )
    )

    # Filter by course
    if course_code and isinstance(course_code, str):
        c_clean = course_code.strip().upper()
        enriched = [t for t in enriched if t.get("course_code", "").upper() == c_clean]

    # Filter by search keyword
    if search and isinstance(search, str):
        query = search.strip().lower()
        enriched = [
            t for t in enriched
            if query in t.get("title", "").lower()
            or query in t.get("course_code", "").lower()
            or query in t.get("description", "").lower()
        ]

    # Filter tabs
    now = datetime.now()
    if filter_by == "completed":
        return [t for t in enriched if t.get("completed", False)]
    elif filter_by == "high":
        return [t for t in enriched if not t.get("completed", False) and t.get("priority", "").lower() == "high"]
    elif filter_by == "week":
        # Due within 7 days and not completed
        def is_this_week(t):
            if t.get("completed", False):
                return False
            dt = parse_datetime_safely(t.get("due_date", ""))
            if dt == datetime.max:
                return False
            diff = (dt - now).total_seconds()
            return 0 <= diff <= (7 * 86400)
        return [t for t in enriched if is_this_week(t)]
    elif filter_by == "pending":
        return [t for t in enriched if not t.get("completed", False)]

    return enriched


def get_task_by_id(task_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves a single task by ID."""
    data = storage.load_data()
    for task in data.get("tasks", []):
        if task.get("id") == task_id:
            return format_task_payload(task)
    return None


def add_task(task_payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates and appends an academic task, then re-sorts all tasks by due_date.
    """
    title = str(task_payload.get("title", "")).strip()
    if not title:
        raise ValueError("Task title is required.")

    course_code = str(task_payload.get("course_code", "GEN100")).strip().upper()
    due_date = str(task_payload.get("due_date", "")).strip()
    if not due_date:
        # Default to 48 hours from now if omitted
        from datetime import timedelta
        due_date = (datetime.now() + timedelta(days=2)).replace(hour=23, minute=59, second=0).isoformat()

    priority = str(task_payload.get("priority", "med")).lower()
    if priority not in ("high", "med", "low"):
        priority = "med"

    completed = bool(task_payload.get("completed", False))
    description = str(task_payload.get("description", "")).strip()
    task_type = str(task_payload.get("type", "Assignment")).strip()
    weight = str(task_payload.get("weight", "")).strip()

    new_task = {
        "id": f"task-{uuid.uuid4().hex[:8]}",
        "title": title,
        "course_code": course_code,
        "due_date": due_date,
        "priority": priority,
        "completed": completed,
        "description": description,
        "type": task_type,
        "weight": weight
    }

    data = storage.load_data()
    data.setdefault("tasks", []).append(new_task)

    # Persist in ascending order by due_date
    data["tasks"].sort(
        key=lambda item: (
            1 if item.get("completed", False) else 0,
            parse_datetime_safely(item.get("due_date", ""))
        )
    )
    storage.save_data(data)

    return format_task_payload(new_task)


def update_task(task_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Updates an existing academic task."""
    data = storage.load_data()
    tasks = data.get("tasks", [])
    
    target_idx = None
    for idx, t in enumerate(tasks):
        if t.get("id") == task_id:
            target_idx = idx
            break

    if target_idx is None:
        raise ValueError(f"Task with ID '{task_id}' not found.")

    target = tasks[target_idx]

    if "title" in updates:
        target["title"] = str(updates["title"]).strip()
    if "course_code" in updates:
        target["course_code"] = str(updates["course_code"]).strip().upper()
    if "due_date" in updates:
        target["due_date"] = str(updates["due_date"]).strip()
    if "priority" in updates:
        pri = str(updates["priority"]).lower()
        if pri in ("high", "med", "low"):
            target["priority"] = pri
    if "completed" in updates:
        target["completed"] = bool(updates["completed"])
    if "description" in updates:
        target["description"] = str(updates["description"]).strip()
    if "type" in updates:
        target["type"] = str(updates["type"]).strip()
    if "weight" in updates:
        target["weight"] = str(updates["weight"]).strip()

    # Re-sort tasks
    tasks.sort(
        key=lambda item: (
            1 if item.get("completed", False) else 0,
            parse_datetime_safely(item.get("due_date", ""))
        )
    )
    data["tasks"] = tasks
    storage.save_data(data)

    return format_task_payload(target)


def toggle_task_completion(task_id: str) -> Dict[str, Any]:
    """Toggles task completed status."""
    data = storage.load_data()
    for task in data.get("tasks", []):
        if task.get("id") == task_id:
            task["completed"] = not task.get("completed", False)
            # Re-sort
            data["tasks"].sort(
                key=lambda item: (
                    1 if item.get("completed", False) else 0,
                    parse_datetime_safely(item.get("due_date", ""))
                )
            )
            storage.save_data(data)
            return format_task_payload(task)

    raise ValueError(f"Task with ID '{task_id}' not found.")


def delete_task(task_id: str) -> bool:
    """Deletes an academic task."""
    data = storage.load_data()
    tasks = data.get("tasks", [])
    initial_len = len(tasks)
    data["tasks"] = [t for t in tasks if t.get("id") != task_id]

    if len(data["tasks"]) == initial_len:
        return False

    storage.save_data(data)
    return True


def get_tasks_summary() -> Dict[str, Any]:
    """Aggregates metrics for the academic dashboard and status bar."""
    data = storage.load_data()
    raw_tasks = data.get("tasks", [])
    total = len(raw_tasks)
    completed = sum(1 for t in raw_tasks if t.get("completed", False))
    pending = total - completed
    
    # Urgent count (< 48 hours)
    now = datetime.now()
    due_soon = 0
    high_priority = 0
    for t in raw_tasks:
        if not t.get("completed", False):
            if t.get("priority", "").lower() == "high":
                high_priority += 1
            dt = parse_datetime_safely(t.get("due_date", ""))
            if dt != datetime.max:
                secs = (dt - now).total_seconds()
                if 0 <= secs <= (48 * 3600):
                    due_soon += 1

    completion_rate = 0.0
    if total > 0:
        completion_rate = round((completed / total) * 100, 1)

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "due_soon_48h": due_soon,
        "high_priority": high_priority,
        "completion_rate": completion_rate
    }
