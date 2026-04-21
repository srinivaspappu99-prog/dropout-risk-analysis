import numpy as np
import pandas as pd

np.random.seed(42)
n = 10000

study_hours = np.random.normal(10, 3, n)
attendance = np.random.uniform(50, 100, n)
failed_subjects = np.random.randint(0, 5, n)
work_hours = np.random.uniform(0, 30, n)

# Create meaningful GPA
gpa = (
    2 +   # <-- ADD THIS LINE
    0.3 * (study_hours / 5) +
    0.3 * (attendance / 100 * 2) -
    0.2 * failed_subjects -
    0.1 * work_hours +
    np.random.normal(0, 0.3, n)
)
gpa = np.clip(gpa, 0, 4)

test_score = (
    20 * gpa +
    0.3 * attendance +
    np.random.normal(0, 5, n)
)

# Extra columns (IMPORTANT)
gender = np.random.choice(['Male', 'Female'], n)
region = np.random.choice(['Urban', 'Suburban', 'Rural'], n)
family_income = np.random.choice(['Low', 'Medium', 'High'], n)
school_type = np.random.choice(['Public', 'Private', 'Charter'], n)
parents_education = np.random.choice(
    ['None', 'High School', 'Bachelor', 'Master', 'PhD'], n)

mental_health = np.random.randint(0, 2, n)
bullying = np.random.randint(0, 5, n)
disciplinary = np.random.randint(0, 3, n)
substance = np.random.randint(0, 2, n)
internet = np.random.randint(0, 2, n)
single_parent = np.random.randint(0, 2, n)

library = np.random.randint(0, 15, n)
counselor = np.random.randint(0, 5, n)
ethnicity = np.random.choice(['Group A', 'Group B', 'Group C'], n)
grade_level = np.random.choice(['Freshman', 'Sophomore', 'Junior', 'Senior'], n)

# Dropout logic
dropout_prob = (
    0.3 * (gpa < 2) +
    0.2 * (attendance < 70) +
    0.2 * (failed_subjects > 2) +
    0.1 * (mental_health == 1)
)

dropout = (np.random.rand(n) < dropout_prob).astype(int)

df = pd.DataFrame({
    'study_hours_per_week': study_hours,
    'attendance_rate': attendance,
    'failed_subjects': failed_subjects,
    'work_hours_per_week': work_hours,
    'gpa': gpa,
    'test_score': test_score,
    'gender': gender,
    'region': region,
    'family_income': family_income,
    'school_type': school_type,
    'parents_education': parents_education,
    'mental_health_issues': mental_health,
    'bullying_incidents': bullying,
    'disciplinary_actions': disciplinary,
    'substance_use': substance,
    'internet_access': internet,
    'single_parent': single_parent,
    'library_visits_per_month': library,
    'counselor_visits': counselor,
    'ethnicity': ethnicity,
    'grade_level': grade_level,
    'dropout': dropout
})

# =========================
# CLEAN DATA BEFORE SAVING
# =========================

df = df.replace('', np.nan)
df = df.replace([np.inf, -np.inf], np.nan)

df['gpa'] = df['gpa'].clip(0, 4)
df['test_score'] = df['test_score'].clip(0, 100)

df = df.fillna(0)

# =========================
# SAVE CLEAN DATA
# =========================

df.to_csv('student_performance.csv', index=False)

print("Clean dataset generated successfully!")