# Power BI Guide — Dropout Risk Analysis Dashboard

## Overview

This guide walks you through building a complete **Dropout Risk Analysis Dashboard** in Power BI using the `student_performance.csv` dataset (50,000 students).

---

## Step 1: Import the Dataset

1. Open **Power BI Desktop**
2. Click **Home → Get Data → Text/CSV**
3. Browse and select `student_performance.csv`
4. In the preview dialog, click **Transform Data**

---

## Step 2: Clean & Transform (Power Query Editor)

In Power Query Editor, apply these transformations:

### Set Correct Data Types
| Column | Data Type |
|---|---|
| `student_id` | Text |
| `gpa` | Decimal Number |
| `attendance_rate` | Decimal Number |
| `test_score` | Decimal Number |
| `dropout` | Whole Number |
| `grade_level` | Whole Number |
| `age` | Whole Number |

### Add Custom Columns (Add Column → Custom Column)

**GPA Band:**
```
= if [gpa] < 1.5 then "Critical (<1.5)"
  else if [gpa] < 2.5 then "At-Risk (1.5–2.5)"
  else if [gpa] < 3.5 then "Average (2.5–3.5)"
  else "Good (3.5–4.0)"
```

**Attendance Band:**
```
= if [attendance_rate] < 60 then "Critical (<60%)"
  else if [attendance_rate] < 75 then "Low (60–75%)"
  else if [attendance_rate] < 90 then "Moderate (75–90%)"
  else "High (90%+)"
```

**Risk Level:**
```
= if [dropout] = 1 then "Dropped Out"
  else if [gpa] < 1.5 and [attendance_rate] < 60 then "High Risk"
  else if [gpa] < 2.5 or [attendance_rate] < 75 then "Moderate Risk"
  else "Low Risk"
```

Click **Close & Apply** when done.

---

## Step 3: Create DAX Measures

In the **Data** pane, right-click the table → **New Measure**:

```dax
Total Students = COUNT(student_performance[student_id])

Total Dropouts = SUM(student_performance[dropout])

Dropout Rate % = 
DIVIDE(
    SUM(student_performance[dropout]),
    COUNT(student_performance[student_id]),
    0
) * 100

Average GPA = AVERAGE(student_performance[gpa])

Average Attendance = AVERAGE(student_performance[attendance_rate])

Average Test Score = AVERAGE(student_performance[test_score])

High Risk Count = 
CALCULATE(
    COUNT(student_performance[student_id]),
    student_performance[gpa] < 2.0,
    student_performance[attendance_rate] < 70
)

Mental Health Dropout Rate % = 
CALCULATE(
    DIVIDE(SUM(student_performance[dropout]),
           COUNT(student_performance[student_id]), 0) * 100,
    student_performance[mental_health_issues] = 1
)
```

---

## Step 4: Build the Dashboard

### Page 1 — Executive Summary

| Visual | Fields | Notes |
|---|---|---|
| KPI Card | `Total Students` | Title: "Total Students" |
| KPI Card | `Total Dropouts` | Title: "Total Dropouts" |
| KPI Card | `Dropout Rate %` | Format: 2 decimal places |
| KPI Card | `Average GPA` | Format: 2 decimal places |
| Donut Chart | Legend: `dropout`, Values: `Total Students` | Rename values: 0=Retained, 1=Dropout |
| Bar Chart | Axis: `region`, Values: `Dropout Rate %` | Sort descending |
| Bar Chart | Axis: `family_income`, Values: `Dropout Rate %` | Sort by income level |

**Slicers to add:**
- `region` (Dropdown)
- `school_type` (Dropdown)
- `grade_level` (Slider)
- `gender` (List)

---

### Page 2 — Academic Performance

| Visual | Fields | Notes |
|---|---|---|
| Clustered Bar | Axis: `gpa_band`, Values: `Dropout Rate %` | Color by risk |
| Clustered Bar | Axis: `attendance_band`, Values: `Dropout Rate %` | Sort by attendance |
| Scatter Chart | X: `gpa`, Y: `attendance_rate`, Details: `student_id`, Legend: `dropout` | Sample 5000 rows |
| Line Chart | X: `failed_subjects`, Y: `Dropout Rate %` | Shows trend |
| Matrix Table | Rows: `grade_level`, Columns: `school_type`, Values: `Dropout Rate %` | Conditional formatting |

**Conditional Formatting (Bar Charts):**
- Red: Dropout Rate > 20%
- Orange: 10–20%
- Green: < 10%

---

### Page 3 — Socioeconomic Factors

| Visual | Fields | Notes |
|---|---|---|
| Stacked Bar | Axis: `parents_education`, Values: `Dropout Rate %` | Sorted by education level |
| Clustered Bar | Axis: `family_income`, Values: `Average GPA`, `Dropout Rate %` | Dual Y-axis |
| Bar Chart | Axis: `works_part_time`, Values: `Dropout Rate %`, `Average GPA` | |
| Treemap | Group: `region`, Subgroup: `family_income`, Size: `Total Students` | |
| KPI | `High Risk Count` | With trend indicator |

---

### Page 4 — Behavioral & Environmental Risk

| Visual | Fields | Notes |
|---|---|---|
| Stacked Bar | Axis: `mental_health_issues`, Values: `Dropout Rate %` | |
| Bar Chart | Axis: `bullying_incidents`, Values: `Dropout Rate %` | |
| Scatter | X: `disciplinary_actions`, Y: `dropout`, Details: `student_id` | |
| Gauge | Value: `Mental Health Dropout Rate %`, Max: 40 | |
| Table | `student_id`, `gpa`, `attendance_rate`, `risk_level` | Filtered: High Risk |

---

### Page 5 — Geographic & School Analysis

| Visual | Fields | Notes |
|---|---|---|
| Map / Shape Map | Location: `region`, Color: `Dropout Rate %` | |
| Clustered Bar | Axis: `school_type`, Values: `Dropout Rate %`, `Average GPA` | |
| Bar Chart | Axis: `teacher_student_ratio` (binned), Values: `Dropout Rate %` | |
| Card | `Average Attendance` | |
| Card | `Average Test Score` | |

---

## Step 5: Formatting Tips

### Theme Colors
| Purpose | Hex |
|---|---|
| Dropout / High Risk | `#E74C3C` |
| Retained / Safe | `#2ECC71` |
| Moderate Risk | `#F39C12` |
| Primary Blue | `#2980B9` |
| Background | `#F8F9FA` |
| Dark Text | `#2C3E50` |

### Page Background
- Go to **Format Page → Canvas background**
- Set color: `#F8F9FA`, Transparency: 0%

### Visual Borders
- Enable **Border** on all visuals
- Color: `#DEE2E6`, Rounded corners: 4px

---

## Step 6: Publish & Share

1. Click **File → Publish → Publish to Power BI**
2. Select your workspace
3. In Power BI Service:
   - Click **Share** to share the dashboard
   - Schedule **Data Refresh** if using a live SQL connection
   - Pin visuals to a **Dashboard** for an executive view

---

## Connecting Power BI Directly to MySQL

Instead of CSV, connect directly to your MySQL database:

1. **Home → Get Data → MySQL Database**
2. Server: `localhost`
3. Database: `dropout_risk_db`
4. Enter credentials
5. Select the `student_performance` table (or use a custom query)

**Custom SQL Query option:**
```sql
SELECT * FROM student_performance
WHERE grade_level IN (9, 10, 11, 12)
ORDER BY dropout DESC, gpa ASC;
```

---

## Recommended Dashboard Layout

```
┌─────────────────────────────────────────────────────────┐
│  🎓 Dropout Risk Analysis Dashboard          [Slicers]  │
├──────────┬──────────┬──────────┬──────────┬────────────┤
│ Students │ Dropouts │  Rate %  │  Avg GPA │ Avg Attend │
│  50,000  │  6,170   │  12.34%  │   2.68   │   79.3%    │
├──────────┴──────────┴──────────┴──────────┴────────────┤
│  Dropout by Region (Bar)  │  Dropout by Income (Bar)   │
├───────────────────────────┼────────────────────────────┤
│  GPA Band vs Dropout (Bar)│  Attendance vs GPA (Scatter)│
└───────────────────────────┴────────────────────────────┘
```

---

*Built for the Dropout Risk Analysis project | Tools: Power BI Desktop, MySQL, Python*
