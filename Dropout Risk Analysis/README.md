# 🎓 Dropout Risk Analysis

A comprehensive data analytics project that predicts and analyzes student dropout risk using machine learning, SQL, and data visualization.

---

## 📁 Project Structure

```
dropout_risk_analysis/
│
├── analysis.py                  # Main analysis: NumPy, Pandas, Matplotlib, Seaborn, ML
├── generate_data.py             # Generates the synthetic dataset
├── python_sql_connection.py     # Python ↔ MySQL connection script
│
├── student_performance.csv      # Dataset (10,000 students × 22 features)
├── student_performance.sql      # SQL schema + analytical queries
│
├── powerbi_guide.md             # Power BI dashboard guide
│
├── fig1_distributions.png
├── fig2_correlation_heatmap.png
├── fig3_categorical_analysis.png
├── fig4_scatter_study_score.png
├── fig5_linear_regression.png
└── fig6_logistic_regression.png
```

---

## 🗂️ Dataset Overview

* **Rows:** 10,000
* **Columns:** 22
* **Target:** `dropout` (0 = retained, 1 = dropped out)
* **Dropout Rate:** ~43%

### Feature Categories

* **Demographics:** gender, ethnicity, region, school_type, grade_level
* **Academic:** attendance_rate, gpa, test_score, failed_subjects, study_hours_per_week
* **Socioeconomic:** family_income, parents_education, single_parent, work_hours_per_week
* **Behavioral:** mental_health_issues, bullying_incidents, substance_use, disciplinary_actions
* **Engagement:** library_visits_per_month, counselor_visits
* **Resources:** internet_access

---

## ⚠️ Note on Dataset

This dataset is synthetically generated using structured relationships between variables (e.g., attendance → GPA, GPA → dropout risk).
It is designed to simulate realistic patterns while keeping results interpretable.

---

## ⚙️ Technologies Used

* NumPy
* Pandas
* Matplotlib
* Seaborn
* Scikit-learn
* MySQL
* SQLAlchemy
* Power BI

---

## 🚀 Getting Started

### 1. Install Requirements

```bash
pip install numpy pandas matplotlib seaborn scikit-learn
pip install mysql-connector-python sqlalchemy pymysql openpyxl
```

---

### 2. Generate Dataset

```bash
python generate_data.py
```

Creates `student_performance.csv` with 10,000 rows.

---

### 3. Run Analysis

```bash
python analysis.py
```

Performs:

* Data cleaning
* Statistical analysis (NumPy + Pandas)
* Visualization (6 plots saved automatically)
* Machine Learning:

  * Linear Regression (GPA prediction)
  * Logistic Regression (Dropout prediction)

---

### 4. MySQL Setup

```bash
mysql -u root -p < student_performance.sql
```

OR

```bash
python python_sql_connection.py
```

---

### 5. Power BI

Follow steps in `powerbi_guide.md`

---

## 📊 Key Insights

* Low GPA strongly increases dropout risk
* Attendance positively impacts performance
* Failed subjects significantly affect outcomes
* High work hours reduce academic performance
* Behavioral factors influence dropout probability

---

## 📈 Model Performance

### Linear Regression

* R² ≈ 0.89
* RMSE ≈ 0.29

### Logistic Regression

* AUC ≈ 0.70
* Accuracy ≈ 65%

---

## 🗄️ SQL Highlights

* Structured database schema
* Analytical queries for:

  * Dropout trends
  * Demographic breakdowns
  * GPA segmentation
* Ready for dashboard integration

---

## 🔌 Python ↔ SQL

* Data insertion
* Query execution
* ML predictions stored in database

---

## 📋 Requirements

* Python ≥ 3.8
* MySQL ≥ 8.0

---

## 📄 License

MIT License
