-- ==============================================================
-- DROPOUT RISK ANALYSIS — SQL Script
-- Database: dropout_risk_db
-- ==============================================================

-- ─── CREATE DATABASE ──────────────────────────────────────────
CREATE DATABASE IF NOT EXISTS dropout_risk_db;
USE dropout_risk_db;

-- ─── CREATE TABLE ─────────────────────────────────────────────
DROP TABLE IF EXISTS student_performance;

CREATE TABLE student_performance (
    student_id              VARCHAR(10)     PRIMARY KEY,
    age                     TINYINT         NOT NULL,
    gender                  ENUM('Male', 'Female', 'Other') NOT NULL,
    ethnicity               VARCHAR(20)     NOT NULL,
    region                  ENUM('Urban', 'Suburban', 'Rural') NOT NULL,
    school_type             ENUM('Public', 'Private', 'Charter') NOT NULL,
    grade_level             TINYINT         NOT NULL,

    -- Academic Performance
    attendance_rate         DECIMAL(5,1)    NOT NULL,
    gpa                     DECIMAL(3,2)    NOT NULL,
    test_score              DECIMAL(5,1)    NOT NULL,
    failed_subjects         TINYINT         DEFAULT 0,
    extracurricular_activities TINYINT      DEFAULT 0,
    study_hours_per_week    DECIMAL(4,1)    DEFAULT 0,
    library_visits_per_month TINYINT        DEFAULT 0,
    online_course_completions TINYINT       DEFAULT 0,

    -- Socioeconomic Factors
    family_income           ENUM('Low', 'Medium', 'High') NOT NULL,
    parents_education       ENUM('None', 'High School', 'Bachelor', 'Master', 'PhD') NOT NULL,
    single_parent           TINYINT(1)      DEFAULT 0,
    siblings_count          TINYINT         DEFAULT 0,
    works_part_time         TINYINT(1)      DEFAULT 0,
    work_hours_per_week     TINYINT         DEFAULT 0,
    distance_to_school_km   DECIMAL(5,1)    NOT NULL,
    internet_access         TINYINT(1)      DEFAULT 1,
    has_computer            TINYINT(1)      DEFAULT 1,

    -- Behavioral & Environmental Factors
    bullying_incidents      TINYINT         DEFAULT 0,
    mental_health_issues    TINYINT(1)      DEFAULT 0,
    substance_use           TINYINT(1)      DEFAULT 0,
    disciplinary_actions    TINYINT         DEFAULT 0,
    teacher_student_ratio   TINYINT         NOT NULL,
    counselor_visits        TINYINT         DEFAULT 0,

    -- Target Variable
    dropout                 TINYINT(1)      NOT NULL DEFAULT 0,

    -- Metadata
    created_at              TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,

    -- Indexes for analytics
    INDEX idx_dropout        (dropout),
    INDEX idx_grade          (grade_level),
    INDEX idx_region         (region),
    INDEX idx_income         (family_income),
    INDEX idx_gpa            (gpa),
    INDEX idx_attendance     (attendance_rate)
);

-- ==============================================================
-- ANALYTICAL QUERIES
-- ==============================================================

-- Q1: Overall Dropout Rate
SELECT
    COUNT(*)                                        AS total_students,
    SUM(dropout)                                    AS total_dropouts,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct
FROM student_performance;


-- Q2: Dropout Rate by Gender
SELECT
    gender,
    COUNT(*)                                        AS total,
    SUM(dropout)                                    AS dropouts,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct
FROM student_performance
GROUP BY gender
ORDER BY dropout_rate_pct DESC;


-- Q3: Dropout Rate by Family Income & Region
SELECT
    family_income,
    region,
    COUNT(*)                                        AS total,
    SUM(dropout)                                    AS dropouts,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct,
    ROUND(AVG(gpa), 2)                              AS avg_gpa,
    ROUND(AVG(attendance_rate), 1)                  AS avg_attendance_pct
FROM student_performance
GROUP BY family_income, region
ORDER BY family_income, dropout_rate_pct DESC;


-- Q4: GPA Band Analysis
SELECT
    CASE
        WHEN gpa < 1.5 THEN 'Critical (< 1.5)'
        WHEN gpa < 2.5 THEN 'At-Risk (1.5 – 2.5)'
        WHEN gpa < 3.5 THEN 'Average (2.5 – 3.5)'
        ELSE                 'Good (3.5 – 4.0)'
    END                                             AS gpa_band,
    COUNT(*)                                        AS students,
    SUM(dropout)                                    AS dropouts,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct,
    ROUND(AVG(attendance_rate), 1)                  AS avg_attendance_pct,
    ROUND(AVG(test_score), 1)                       AS avg_test_score
FROM student_performance
GROUP BY gpa_band
ORDER BY MIN(gpa);


-- Q5: High-Risk Student Profile (composite risk)
SELECT
    student_id, age, gender, grade_level, gpa,
    attendance_rate, failed_subjects, mental_health_issues,
    bullying_incidents, family_income, dropout,
    (
        CASE WHEN attendance_rate < 60   THEN 30 ELSE 0 END +
        CASE WHEN gpa < 1.5              THEN 25 ELSE 0 END +
        CASE WHEN failed_subjects >= 3   THEN 20 ELSE 0 END +
        CASE WHEN mental_health_issues=1 THEN 15 ELSE 0 END +
        CASE WHEN bullying_incidents > 1 THEN 10 ELSE 0 END +
        CASE WHEN substance_use = 1      THEN 10 ELSE 0 END
    )                                               AS risk_score
FROM student_performance
ORDER BY risk_score DESC
LIMIT 20;


-- Q6: Impact of Part-Time Work on Academic Performance
SELECT
    works_part_time,
    CASE works_part_time WHEN 1 THEN 'Yes' ELSE 'No' END AS works,
    COUNT(*)                                        AS students,
    ROUND(AVG(gpa), 3)                              AS avg_gpa,
    ROUND(AVG(attendance_rate), 2)                  AS avg_attendance_pct,
    ROUND(AVG(test_score), 2)                       AS avg_test_score,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct
FROM student_performance
GROUP BY works_part_time;


-- Q7: Mental Health & Bullying Impact
SELECT
    mental_health_issues,
    bullying_incidents,
    COUNT(*)                                        AS students,
    ROUND(AVG(gpa), 3)                              AS avg_gpa,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct
FROM student_performance
GROUP BY mental_health_issues, bullying_incidents
ORDER BY mental_health_issues DESC, bullying_incidents DESC;


-- Q8: School Type Performance Comparison
SELECT
    school_type,
    COUNT(*)                                        AS total_students,
    ROUND(AVG(gpa), 3)                              AS avg_gpa,
    ROUND(AVG(attendance_rate), 2)                  AS avg_attendance_pct,
    ROUND(AVG(test_score), 2)                       AS avg_test_score,
    ROUND(AVG(teacher_student_ratio), 1)            AS avg_teacher_ratio,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct
FROM student_performance
GROUP BY school_type
ORDER BY dropout_rate_pct;


-- Q9: Monthly Dropout Trend (Simulated with Grade Level as proxy)
SELECT
    grade_level,
    COUNT(*)                                        AS students,
    SUM(dropout)                                    AS dropouts,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct,
    ROUND(AVG(gpa), 3)                              AS avg_gpa
FROM student_performance
GROUP BY grade_level
ORDER BY grade_level;


-- Q10: Students Needing Immediate Intervention
CREATE OR REPLACE VIEW high_risk_students AS
SELECT
    student_id,
    age,
    gender,
    grade_level,
    gpa,
    attendance_rate,
    failed_subjects,
    mental_health_issues,
    family_income,
    dropout,
    'IMMEDIATE INTERVENTION REQUIRED'              AS flag
FROM student_performance
WHERE
    attendance_rate < 60
    AND gpa < 2.0
    AND failed_subjects >= 2
    AND (mental_health_issues = 1 OR bullying_incidents > 0)
ORDER BY gpa ASC, attendance_rate ASC;

-- Preview the view
SELECT * FROM high_risk_students LIMIT 10;


-- Q11: Aggregate Summary for PowerBI Dashboard
SELECT
    region,
    school_type,
    family_income,
    gender,
    grade_level,
    COUNT(*)                                        AS student_count,
    ROUND(AVG(gpa), 3)                              AS avg_gpa,
    ROUND(AVG(attendance_rate), 2)                  AS avg_attendance,
    ROUND(AVG(test_score), 2)                       AS avg_test_score,
    SUM(mental_health_issues)                       AS mental_health_count,
    SUM(bullying_incidents)                         AS total_bullying,
    SUM(dropout)                                    AS dropout_count,
    ROUND(SUM(dropout) * 100.0 / COUNT(*), 2)       AS dropout_rate_pct
FROM student_performance
GROUP BY region, school_type, family_income, gender, grade_level
ORDER BY dropout_rate_pct DESC;
