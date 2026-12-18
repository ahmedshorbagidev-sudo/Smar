# Smart Academic Task Assistant (S.A.) 🎓

> **Production-Ready, Modular Python Academic Assistant & Grade Predictor**  
> Built with **FastAPI**, **Thread-Safe JSON Storage Engine**, and a pixel-accurate **Cool Frosted Glassmorphism** frontend derived strictly from the official reference mockups and brand identity.

---

## 🌟 Key Features

1. **Strict 5-File Modular Backend Architecture:**
   - [`storage.py`](storage.py): Thread-safe `data.json` persistence engine with auto-initialization, corrupted schema recovery, and demo data loader.
   - [`courses.py`](courses.py): Course management CRUD with validation (credit hours > 0, unique course code) and dynamic task/GPA linkage.
   - [`tasks.py`](tasks.py): Task deadline scheduler featuring **Smart Auto-Sort** (nearest deadline first) and dynamic countdown badges (`Due Today • 14 Hours Left`, `Overdue`, `Due in 2 Days`).
   - [`gpa.py`](gpa.py): Weighted 4.0 university GPA calculator supporting the **"Results Released? (Yes / No)"** workflow state (Official Transcript vs. Projected Estimator).
   - [`app.py`](app.py): RESTful FastAPI web router exposing endpoints for Auth, Dashboard, Courses, Tasks, GPA, and Data persistence.

2. **Cool Frosted Glassmorphism UI/UX:**
   - Luminous ice-blue ambient glow mesh background (`#F8FAFC`).
   - Frosted translucent glass cards (`backdrop-filter: blur(18px) saturate(160%)`, `rounded-[22px]`).
   - Official brand palette: Deep Academic Navy (`#102A4C`), Cool Sky Blue (`#5BA4E5`), and Warm Task Orange (`#F5824A`).
   - Embedded official **SA graduation cap & emblem logo**.

3. **5 Fully Connected Screen Views (Single Page Application):**
   - **Unified Authentication:** Single centered frosted glass card with Login / Register toggle, student profile loader, and demo explorer.
   - **Academic Dashboard:** Live semester pulse, 4 KPI cards (GPA, courses, deadlines, completion rate), GPA performance trend chart (Chart.js), task status breakdown donut, and course roster.
   - **Course Management:** Add registered courses, view credit hours, syllabus progress bars, and manage curriculum cards.
   - **Tasks & Deadlines:** Quick-add bar, priority choice pills, filter tabs (`All`, `Due This Week`, `High Priority`, `Completed`), and interactive checkboxes.
   - **Weighted GPA Calculator:** Official vs. Projected segmented toggle, live cumulative metric, and interactive grade weight table with instant recalculation.

---

## 🚀 Getting Started

### 1. Requirements & Installation

Dependencies are listed in [`requirements.txt`](requirements.txt):
```bash
pip install -r requirements.txt
```

### 2. Run Locally

Start the development server with live reload:
```bash
uvicorn app:app --reload --port 8000
```

Open your browser at:
- **Web Application:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive Swagger API Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc Documentation:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### 3. Run Automated Backend Tests

Verify all 5 Python modules and API handlers:
```bash
python test_suite.py
```

---

## 📡 RESTful API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/auth/profile` | Fetches active student profile from `data.json` |
| `POST` | `/api/auth/login` | Authenticates student and returns profile |
| `POST` | `/api/auth/register` | Registers new student profile |
| `GET` | `/api/dashboard` | Aggregated analytics, KPIs, trend points, and task breakdown |
| `GET` | `/api/courses` | Lists all registered university courses with search |
| `POST` | `/api/courses` | Adds a new course (validates unique code & positive credits) |
| `PUT` | `/api/courses/{code}` | Updates an existing course |
| `DELETE`| `/api/courses/{code}` | Deletes a course and triggers GPA recalculation |
| `GET` | `/api/tasks` | Lists tasks with **Smart Auto-Sort** (nearest deadline first) |
| `POST` | `/api/tasks` | Creates a new academic task |
| `POST` | `/api/tasks/{id}/toggle` | Toggles completed state and re-sorts deadlines |
| `DELETE`| `/api/tasks/{id}` | Deletes a task |
| `GET` | `/api/gpa` | Retrieves weighted cumulative and semester GPA |
| `POST` | `/api/gpa/toggle-results-mode`| Toggles Official Transcript vs Projected Estimator |
| `POST` | `/api/gpa/course-grade` | Updates course grade and recalculates weighted GPA |
| `GET` | `/api/storage/export` | Downloads raw `data.json` |
| `POST` | `/api/storage/sample-data` | Restores rich Polytechnic CS demo dataset |
| `POST` | `/api/storage/reset` | Resets `data.json` to pristine blank schema |
