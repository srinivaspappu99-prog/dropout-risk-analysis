"""
==============================================================
  DROPOUT RISK ANALYSIS
  Python ↔ SQL Connection Script
  
  This script demonstrates:
  1. Connecting Python to MySQL
  2. Creating the database & table
  3. Bulk-loading the CSV dataset into MySQL
  4. Running SQL queries from Python
  5. Pulling SQL results back into Pandas
==============================================================

  REQUIREMENTS:
    pip install mysql-connector-python pandas sqlalchemy pymysql

  SETUP:
    1. Install MySQL Server (or use XAMPP / Docker)
    2. Update DB_CONFIG below with your credentials
    3. Run: python python_sql_connection.py
==============================================================
"""

import pandas as pd
import numpy as np
import warnings
import os

warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────────────────────────
# SECTION 1 — DATABASE CONFIGURATION
# ─────────────────────────────────────────────────────────────────

DB_CONFIG = {
    "host":     "localhost",      # Your MySQL host (e.g., "127.0.0.1")
    "port":     3306,             # Default MySQL port
    "user":     "root",           # Your MySQL username
    "password": "your_password",  # ← Replace with your actual password
    "database": "dropout_risk_db"
}

DATASET_PATH = "student_performance.csv"   # Path to your CSV file
CHUNK_SIZE   = 5000                        # Rows per insert batch


# ─────────────────────────────────────────────────────────────────
# SECTION 2 — HELPER: CONNECTION FACTORY
# ─────────────────────────────────────────────────────────────────

def get_connection(database=None):
    """
    Returns a mysql-connector-python connection.
    Pass database=None to connect without selecting a DB (used during setup).
    """
    import mysql.connector
    cfg = DB_CONFIG.copy()
    if database is None:
        cfg.pop("database")
    else:
        cfg["database"] = database
    return mysql.connector.connect(**cfg)


def get_sqlalchemy_engine():
    """
    Returns a SQLAlchemy engine (used by pandas read_sql / to_sql).
    Requires: pip install sqlalchemy pymysql
    """
    from sqlalchemy import create_engine
    url = (
        f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
        f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )
    return create_engine(url)


# ─────────────────────────────────────────────────────────────────
# SECTION 3 — CREATE DATABASE & TABLE
# ─────────────────────────────────────────────────────────────────

def setup_database():
    """
    Creates the database and student_performance table if they don't exist.
    """
    print("\n[1] Setting up database...")
    conn = get_connection(database=None)
    cursor = conn.cursor()

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']};")
    cursor.execute(f"USE {DB_CONFIG['database']};")
    print(f"    Database '{DB_CONFIG['database']}' ready.")

    create_table_sql = """
    CREATE TABLE IF NOT EXISTS student_performance (
        student_id                  VARCHAR(10)     PRIMARY KEY,
        age                         TINYINT         NOT NULL,
        gender                      VARCHAR(10)     NOT NULL,
        ethnicity                   VARCHAR(20)     NOT NULL,
        region                      VARCHAR(15)     NOT NULL,
        school_type                 VARCHAR(15)     NOT NULL,
        grade_level                 TINYINT         NOT NULL,
        attendance_rate             DECIMAL(5,1)    NOT NULL,
        gpa                         DECIMAL(3,2)    NOT NULL,
        test_score                  DECIMAL(5,1)    NOT NULL,
        failed_subjects             TINYINT         DEFAULT 0,
        extracurricular_activities  TINYINT         DEFAULT 0,
        study_hours_per_week        DECIMAL(4,1)    DEFAULT 0,
        library_visits_per_month    TINYINT         DEFAULT 0,
        online_course_completions   TINYINT         DEFAULT 0,
        family_income               VARCHAR(10)     NOT NULL,
        parents_education           VARCHAR(20)     NOT NULL,
        single_parent               TINYINT(1)      DEFAULT 0,
        siblings_count              TINYINT         DEFAULT 0,
        works_part_time             TINYINT(1)      DEFAULT 0,
        work_hours_per_week         TINYINT         DEFAULT 0,
        distance_to_school_km       DECIMAL(5,1)    NOT NULL,
        internet_access             TINYINT(1)      DEFAULT 1,
        has_computer                TINYINT(1)      DEFAULT 1,
        bullying_incidents          TINYINT         DEFAULT 0,
        mental_health_issues        TINYINT(1)      DEFAULT 0,
        substance_use               TINYINT(1)      DEFAULT 0,
        disciplinary_actions        TINYINT         DEFAULT 0,
        teacher_student_ratio       TINYINT         NOT NULL,
        counselor_visits            TINYINT         DEFAULT 0,
        dropout                     TINYINT(1)      NOT NULL DEFAULT 0
    );
    """
    cursor.execute(create_table_sql)
    conn.commit()
    print("    Table 'student_performance' created / verified.")
    cursor.close()
    conn.close()


# ─────────────────────────────────────────────────────────────────
# SECTION 4 — LOAD CSV DATA INTO MYSQL (PYTHON → SQL)
# ─────────────────────────────────────────────────────────────────

def load_data_to_mysql():
    """
    Reads the CSV in chunks and bulk-inserts into MySQL.
    Uses REPLACE INTO to handle re-runs safely.
    """
    print(f"\n[2] Loading data from '{DATASET_PATH}' into MySQL...")

    if not os.path.exists(DATASET_PATH):
        print(f"    ERROR: '{DATASET_PATH}' not found. Run generate_dataset.py first.")
        return

    df = pd.read_csv(DATASET_PATH)
    total_rows = len(df)
    print(f"    CSV loaded: {total_rows:,} rows × {df.shape[1]} columns")

    # Replace NaN with None so MySQL accepts NULL
    df = df.where(pd.notnull(df), None)

    conn = get_connection(database=DB_CONFIG['database'])
    cursor = conn.cursor()

    columns = ', '.join(df.columns)
    placeholders = ', '.join(['%s'] * len(df.columns))
    insert_sql = f"REPLACE INTO student_performance ({columns}) VALUES ({placeholders})"

    inserted = 0
    for start in range(0, total_rows, CHUNK_SIZE):
        chunk = df.iloc[start:start + CHUNK_SIZE]
        data = [tuple(row) for row in chunk.itertuples(index=False, name=None)]
        cursor.executemany(insert_sql, data)
        conn.commit()
        inserted += len(chunk)
        pct = inserted / total_rows * 100
        print(f"    Progress: {inserted:>6,} / {total_rows:,} ({pct:.1f}%)")

    print(f"    ✓ All {total_rows:,} rows inserted successfully.")
    cursor.close()
    conn.close()


# ─────────────────────────────────────────────────────────────────
# SECTION 5 — QUERY MYSQL FROM PYTHON (SQL → PYTHON)
# ─────────────────────────────────────────────────────────────────

def run_queries():
    """
    Demonstrates fetching data from MySQL into Pandas DataFrames.
    Uses both mysql-connector-python and SQLAlchemy.
    """
    print("\n[3] Running analytical queries (SQL → Python)...")
    conn = get_connection(database=DB_CONFIG['database'])
    cursor = conn.cursor()

    # ── Q1: Overall Stats ──────────────────────────────────────
    cursor.execute("""
        SELECT
            COUNT(*)                                   AS total_students,
            SUM(dropout)                               AS total_dropouts,
            ROUND(SUM(dropout) * 100.0 / COUNT(*), 2) AS dropout_rate_pct,
            ROUND(AVG(gpa), 3)                         AS avg_gpa,
            ROUND(AVG(attendance_rate), 2)             AS avg_attendance
        FROM student_performance;
    """)
    row = cursor.fetchone()
    print(f"\n    Overall Stats:")
    print(f"      Total Students : {row[0]:,}")
    print(f"      Total Dropouts : {row[1]:,}")
    print(f"      Dropout Rate   : {row[2]}%")
    print(f"      Average GPA    : {row[3]}")
    print(f"      Avg Attendance : {row[4]}%")

    # ── Q2: Dropout by Gender ──────────────────────────────────
    cursor.execute("""
        SELECT gender,
               COUNT(*) AS students,
               ROUND(SUM(dropout)*100.0/COUNT(*), 2) AS dropout_rate_pct
        FROM student_performance
        GROUP BY gender ORDER BY dropout_rate_pct DESC;
    """)
    rows = cursor.fetchall()
    print(f"\n    Dropout Rate by Gender:")
    for r in rows:
        print(f"      {r[0]:<10} {r[1]:>6,} students  →  {r[2]}%")

    # ── Q3: GPA Band Analysis ──────────────────────────────────
    cursor.execute("""
        SELECT
            CASE WHEN gpa < 1.5 THEN 'Critical'
                 WHEN gpa < 2.5 THEN 'At-Risk'
                 WHEN gpa < 3.5 THEN 'Average'
                 ELSE                'Good'    END AS gpa_band,
            COUNT(*) AS students,
            ROUND(SUM(dropout)*100.0/COUNT(*), 2)  AS dropout_rate_pct,
            ROUND(AVG(attendance_rate), 1)          AS avg_attendance
        FROM student_performance
        GROUP BY gpa_band ORDER BY MIN(gpa);
    """)
    rows = cursor.fetchall()
    print(f"\n    Dropout Rate by GPA Band:")
    for r in rows:
        print(f"      {r[0]:<12}  {r[1]:>6,} students  →  Dropout: {r[2]}%  Attendance: {r[3]}%")

    cursor.close()
    conn.close()


# ─────────────────────────────────────────────────────────────────
# SECTION 6 — PANDAS + SQLALCHEMY (read_sql)
# ─────────────────────────────────────────────────────────────────

def pandas_sql_queries():
    """
    Uses SQLAlchemy + pandas.read_sql for seamless DataFrame integration.
    """
    print("\n[4] Pandas + SQLAlchemy query examples...")
    engine = get_sqlalchemy_engine()

    # Fetch high-risk students directly into a DataFrame
    query = """
        SELECT student_id, age, gender, grade_level, gpa,
               attendance_rate, failed_subjects, family_income, dropout
        FROM student_performance
        WHERE attendance_rate < 60
          AND gpa < 2.0
          AND failed_subjects >= 2
        ORDER BY gpa ASC
        LIMIT 50;
    """
    high_risk_df = pd.read_sql(query, engine)
    print(f"\n    High-Risk Students (attendance<60%, GPA<2.0, failed≥2):")
    print(f"      Found: {len(high_risk_df):,} students")
    if not high_risk_df.empty:
        print(high_risk_df[['student_id', 'gender', 'grade_level',
                             'gpa', 'attendance_rate', 'dropout']].head(5).to_string(index=False))

    # Aggregate by Region + Income
    agg_query = """
        SELECT region, family_income, COUNT(*) AS students,
               ROUND(AVG(gpa), 3) AS avg_gpa,
               ROUND(SUM(dropout)*100.0/COUNT(*), 2) AS dropout_pct
        FROM student_performance
        GROUP BY region, family_income
        ORDER BY dropout_pct DESC;
    """
    agg_df = pd.read_sql(agg_query, engine)
    print(f"\n    Dropout by Region × Income:")
    print(agg_df.to_string(index=False))

    engine.dispose()


# ─────────────────────────────────────────────────────────────────
# SECTION 7 — WRITE PYTHON RESULTS BACK TO SQL
# ─────────────────────────────────────────────────────────────────

def write_predictions_to_sql():
    """
    Demonstrates writing Python ML predictions back to MySQL.
    Creates a 'dropout_predictions' table with model outputs.
    """
    print("\n[5] Writing ML predictions back to MySQL...")

    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import LabelEncoder, StandardScaler
    from sklearn.model_selection import train_test_split

    engine = get_sqlalchemy_engine()

    # Load data from MySQL
    df = pd.read_sql("SELECT * FROM student_performance", engine)
    print(f"    Loaded {len(df):,} rows from MySQL for prediction")

    le = LabelEncoder()
    for col in ['gender', 'ethnicity', 'region', 'school_type', 'family_income', 'parents_education']:
        df[col] = le.fit_transform(df[col].astype(str))

    features = ['attendance_rate', 'gpa', 'test_score', 'failed_subjects',
                'work_hours_per_week', 'mental_health_issues', 'bullying_incidents',
                'substance_use', 'family_income', 'single_parent']

    X = df[features].fillna(0)
    y = df['dropout']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(scaler.transform(X_train), y_train)

    df['predicted_dropout']    = model.predict(X_scaled)
    df['dropout_probability']  = model.predict_proba(X_scaled)[:, 1].round(4)
    df['risk_level'] = pd.cut(
        df['dropout_probability'],
        bins=[0, 0.25, 0.50, 0.75, 1.0],
        labels=['Low', 'Medium', 'High', 'Critical']
    )

    # Write predictions table back to MySQL
    pred_df = df[['student_id', 'predicted_dropout',
                  'dropout_probability', 'risk_level']].copy()
    pred_df['risk_level'] = pred_df['risk_level'].astype(str)

    pred_df.to_sql('dropout_predictions', engine,
                   if_exists='replace', index=False, chunksize=5000,
                   dtype={'student_id': 'VARCHAR(10)',
                          'predicted_dropout': 'TINYINT',
                          'dropout_probability': 'FLOAT',
                          'risk_level': 'VARCHAR(10)'})

    print(f"    ✓ Predictions written to 'dropout_predictions' table")
    print(f"\n    Risk Level Distribution:")
    print(pred_df['risk_level'].value_counts().to_string())
    engine.dispose()


# ─────────────────────────────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 62)
    print("  DROPOUT RISK ANALYSIS — Python ↔ MySQL Connection")
    print("=" * 62)
    print(f"\n  Host     : {DB_CONFIG['host']}:{DB_CONFIG['port']}")
    print(f"  Database : {DB_CONFIG['database']}")
    print(f"  User     : {DB_CONFIG['user']}")

    try:
        # Step 1: Create DB & Table
        setup_database()

        # Step 2: Load CSV → MySQL
        load_data_to_mysql()

        # Step 3: Run SQL Queries → Python results
        run_queries()

        # Step 4: pandas.read_sql examples
        pandas_sql_queries()

        # Step 5: Write ML predictions back to MySQL
        write_predictions_to_sql()

        print("\n" + "=" * 62)
        print("  ✓ All steps completed successfully!")
        print("=" * 62)

    except Exception as e:
        print(f"\n  ERROR: {e}")
        print("\n  Troubleshooting Tips:")
        print("  1. Ensure MySQL Server is running")
        print("  2. Update DB_CONFIG with correct credentials")
        print("  3. Install requirements:")
        print("     pip install mysql-connector-python sqlalchemy pymysql")
