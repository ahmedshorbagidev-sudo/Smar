import storage
import courses
import tasks
import gpa
import app

def run_tests():
    print("=== 1. Testing storage.py ===")
    data = storage.load_sample_data()
    assert 'student_profile' in data
    assert 'courses' in data
    assert 'tasks' in data
    assert 'gpa_settings' in data
    print("storage.py loaded successfully. Profile:", data['student_profile']['full_name'])

    print("=== 2. Testing courses.py ===")
    c_list = courses.get_all_courses()
    assert len(c_list) >= 6
    print(f"Total courses: {len(c_list)}")
    # Test duplicate course
    try:
        courses.add_course({'course_code': 'CS204', 'course_name': 'Duplicate Test', 'credit_hours': 3})
        assert False, "Should have failed on duplicate"
    except ValueError as e:
        print("Duplicate prevention verified:", e)

    print("=== 3. Testing tasks.py & Smart Auto-Sort ===")
    t_list = tasks.get_all_tasks()
    print(f"Total tasks: {len(t_list)}")
    # Check sorted ascending by due_date for uncompleted
    uncompleted = [t for t in t_list if not t.get('completed')]
    for i in range(len(uncompleted) - 1):
        d1 = tasks.parse_datetime_safely(uncompleted[i]['due_date'])
        d2 = tasks.parse_datetime_safely(uncompleted[i+1]['due_date'])
        assert d1 <= d2, f"Tasks not sorted properly: {d1} > {d2}"
    print("Smart Auto-Sort verified: nearest deadlines first!")
    print("Sample countdown badge:", uncompleted[0]['countdown'])

    print("=== 4. Testing gpa.py ===")
    gpa_res = gpa.calculate_and_save_gpa(results_released=True)
    cgpa = gpa_res['cumulative_gpa']
    standing = gpa_res['academic_standing']
    print(f"Calculated GPA: {cgpa} / 4.00, Standing: {standing}")
    assert cgpa > 0
    assert gpa_res['total_credit_hours'] == 18

    print("=== 5. Testing FastAPI API Endpoints Directly ===")
    dash_res = app.get_dashboard_summary()
    assert dash_res['success'] is True
    print("app.get_dashboard_summary():", dash_res['kpis'])

    courses_res = app.list_courses()
    assert courses_res['success'] is True
    print(f"app.list_courses(): {len(courses_res['courses'])} courses found")

    tasks_res = app.list_tasks(filter_by="all")
    assert tasks_res['success'] is True
    print(f"app.list_tasks(): {len(tasks_res['tasks'])} tasks found")

    gpa_api_res = app.get_gpa_data()
    assert gpa_api_res['success'] is True
    print("app.get_gpa_data(): Cumulative GPA =", gpa_api_res['gpa']['cumulative_gpa'])

    profile_res = app.get_student_profile()
    assert profile_res['success'] is True
    print("app.get_student_profile():", profile_res['profile']['full_name'])

    print("\n>>> ALL 5 MODULAR PYTHON BACKEND FILES VERIFIED & 100% PASSING! <<<")

if __name__ == '__main__':
    run_tests()
