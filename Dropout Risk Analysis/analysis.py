"""
====================================================
  Dropout Risk Analysis
  Full Analysis Script
====================================================
  Tools: NumPy, Pandas, Matplotlib, Seaborn,
         Linear Regression, Logistic Regression
====================================================
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (classification_report, confusion_matrix,
                              roc_auc_score, roc_curve, mean_squared_error, r2_score)
from sklearn.preprocessing import LabelEncoder, StandardScaler
import warnings
warnings.filterwarnings('ignore')

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({'figure.dpi': 150, 'font.family': 'DejaVu Sans'})

# ─── 1. LOAD DATA ───────────────────────────────────────────────────────────
print("=" * 60)
print("  DROPOUT RISK ANALYSIS")
print("=" * 60)

df = pd.read_csv('student_performance.csv')
# Replace empty/invalid values properly
df.replace(['', ' ', 'NA', 'null'], np.nan, inplace=True)

# Convert object columns safely
for col in df.columns:
    if df[col].dtype == 'object':
        df[col] = df[col].fillna('Unknown')
    else:
        df[col] = df[col].fillna(0)

print("Missing values:", df.isnull().sum().sum())

print(f"\n[1] Dataset loaded: {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"    Dropout rate    : {df['dropout'].mean():.2%}")
print(f"    Missing values  : {df.isnull().sum().sum()}")
print("\n[2] Data Types:\n", df.dtypes.value_counts().to_string())
print("\n[3] Statistical Summary:\n", df.describe().round(2).to_string())
print("display 5 entries:\n", df.head())

# ─── 2. NUMPY OPERATIONS ────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  NUMPY ANALYSIS")
print("=" * 60)

numeric_cols = ['attendance_rate', 'gpa', 'test_score', 'study_hours_per_week',
                'failed_subjects', 'work_hours_per_week']
arr = df[numeric_cols].values

print(f"\n  NumPy Array Shape   : {arr.shape}")
print(f"  GPA  -> Mean: {np.mean(arr[:,1]):.3f} | Std: {np.std(arr[:,1]):.3f} | Median: {np.median(arr[:,1]):.3f}")
print(f"  Attendance -> Mean: {np.mean(arr[:,0]):.2f}% | Std: {np.std(arr[:,0]):.2f}%")
print(f"  Test Score -> Mean: {np.mean(arr[:,2]):.2f}  | Std: {np.std(arr[:,2]):.2f}")

# Percentile Analysis
p25, p50, p75 = np.percentile(df['gpa'], [25, 50, 75])
print(f"\n  GPA Percentiles: 25th={p25:.2f}, 50th={p50:.2f}, 75th={p75:.2f}")

# Correlation Matrix via NumPy
corr_matrix = np.corrcoef(arr.T)
print(f"\n  Correlation (Attendance vs GPA): {corr_matrix[0,1]:.3f}")
print(f"  Correlation (Failed Subj vs GPA): {corr_matrix[1,4]:.3f}")

# ─── 3. PANDAS ANALYSIS ─────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  PANDAS ANALYSIS")
print("=" * 60)

# Dropout by Demographics
print("\n  Dropout Rate by Gender:")
print(df.groupby('gender')['dropout'].mean().apply(lambda x: f"{x:.2%}").to_string())

print("\n  Dropout Rate by Family Income:")
print(df.groupby('family_income')['dropout'].mean().apply(lambda x: f"{x:.2%}").to_string())

print("\n  Dropout Rate by Region:")
print(df.groupby('region')['dropout'].mean().apply(lambda x: f"{x:.2%}").to_string())

print("\n  Dropout Rate by Grade Level:")
print(df.groupby('grade_level')['dropout'].mean().apply(lambda x: f"{x:.2%}").to_string())

# Risk Segmentation
df['gpa_band'] = pd.cut(df['gpa'], bins=[0, 1.5, 2.5, 3.5, 4.0],
                         labels=['Critical(<1.5)', 'At-Risk(1.5-2.5)',
                                 'Average(2.5-3.5)', 'Good(3.5-4.0)'])
df['attendance_band'] = pd.cut(df['attendance_rate'], bins=[0, 60, 75, 90, 100],
                                labels=['Critical(<60%)', 'Low(60-75%)',
                                        'Moderate(75-90%)', 'High(90%+)'])

print("\n  Dropout Rate by GPA Band:")
print(df.groupby('gpa_band', observed=True)['dropout'].mean().apply(lambda x: f"{x:.2%}").to_string())

# ─── 4. FIGURE 1 — DISTRIBUTIONS ────────────────────────────────────────────
print("\n[4] Generating Fig 1: Distributions...")
fig, axes = plt.subplots(2, 3, figsize=(16, 9))
fig.suptitle('Dropout Risk Analysis — Feature Distributions', fontsize=16, fontweight='bold', y=1.01)

plot_data = [
    ('attendance_rate', 'Attendance Rate (%)', '#3498DB'),
    ('gpa', 'GPA', '#2ECC71'),
    ('test_score', 'Test Score', '#E74C3C'),
    ('study_hours_per_week', 'Study Hours/Week', '#9B59B6'),
    ('failed_subjects', 'Failed Subjects', '#F39C12'),
    ('work_hours_per_week', 'Work Hours/Week', '#1ABC9C'),
]

for ax, (col, label, color) in zip(axes.flatten(), plot_data):
    dropout_0 = df[df['dropout'] == 0][col]
    dropout_1 = df[df['dropout'] == 1][col]
    ax.hist(dropout_0, bins=30, alpha=0.6, color='#2ECC71', label='Retained', density=True)
    ax.hist(dropout_1, bins=30, alpha=0.6, color='#E74C3C', label='Dropout', density=True)
    ax.set_title(label, fontweight='bold')
    ax.set_xlabel(label)
    ax.set_ylabel('Density')
    ax.legend(fontsize=8)
    ax.grid(axis='y', alpha=0.4)

plt.tight_layout()
plt.savefig('fig1_distributions.png', bbox_inches='tight', dpi=150)
plt.close()
print("    Saved: fig1_distributions.png")

# ─── 5. FIGURE 2 — CORRELATION HEATMAP ─────────────────────────────────────
print("[5] Generating Fig 2: Correlation Heatmap...")
num_df = df[['attendance_rate', 'gpa', 'test_score', 'study_hours_per_week',
             'failed_subjects', 'work_hours_per_week', 'mental_health_issues',
             'bullying_incidents', 'disciplinary_actions', 'dropout']].copy()

fig, ax = plt.subplots(figsize=(12, 9))
corr = num_df.corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt='.2f', cmap='RdYlGn',
            center=0, linewidths=0.5, ax=ax,
            annot_kws={'size': 9})
ax.set_title('Feature Correlation Heatmap', fontsize=15, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig('fig2_correlation_heatmap.png', bbox_inches='tight', dpi=150)
plt.close()
print("    Saved: fig2_correlation_heatmap.png")

# ─── 6. FIGURE 3 — CATEGORICAL ANALYSIS ─────────────────────────────────────
print("[6] Generating Fig 3: Categorical Analysis...")
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle('Dropout Rate by Categorical Features', fontsize=16, fontweight='bold')

cats = [
    ('family_income', 'Family Income', ['Low', 'Medium', 'High']),
    ('region', 'Region', ['Urban', 'Suburban', 'Rural']),
    ('school_type', 'School Type', ['Public', 'Private', 'Charter']),
    ('parents_education', 'Parents Education',
     ['None', 'High School', 'Bachelor', 'Master', 'PhD']),
]
palette = sns.color_palette("Set2")

for ax, (col, label, order) in zip(axes.flatten(), cats):
    data = df.groupby(col)['dropout'].mean().reindex(order) * 100
    bars = ax.bar(data.index, data.values, color=palette[:len(data)], edgecolor='white', linewidth=1.5)
    for bar, val in zip(bars, data.values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                f'{val:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
    ax.set_title(f'Dropout Rate by {label}', fontweight='bold')
    ax.set_ylabel('Dropout Rate (%)')
    ax.set_xlabel(label)
    ax.set_ylim(0, data.max() * 1.2)
    ax.grid(axis='y', alpha=0.4)
    ax.tick_params(axis='x', rotation=15)

plt.tight_layout()
plt.savefig('fig3_categorical_analysis.png', bbox_inches='tight', dpi=150)
plt.close()
print("    Saved: fig3_categorical_analysis.png")

# ─── 7. FIGURE 4 — SCATTER (Study Score) ────────────────────────────────────
print("[7] Generating Fig 4: Scatter Plot...")
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
fig.suptitle('Study Habits vs Academic Performance', fontsize=15, fontweight='bold')

sample = df.sample(3000, random_state=42)
colors = sample['dropout'].map({0: '#2ECC71', 1: '#E74C3C'})

axes[0].scatter(sample['study_hours_per_week'], sample['gpa'],
                c=colors, alpha=0.5, s=15, edgecolors='none')
axes[0].set_xlabel('Study Hours per Week')
axes[0].set_ylabel('GPA')
axes[0].set_title('Study Hours vs GPA')
for label, color in [('Retained', '#2ECC71'), ('Dropout', '#E74C3C')]:
    axes[0].scatter([], [], c=color, label=label, s=40)
axes[0].legend()
axes[0].grid(alpha=0.3)

axes[1].scatter(sample['attendance_rate'], sample['test_score'],
                c=colors, alpha=0.5, s=15, edgecolors='none')
axes[1].set_xlabel('Attendance Rate (%)')
axes[1].set_ylabel('Test Score')
axes[1].set_title('Attendance Rate vs Test Score')
for label, color in [('Retained', '#2ECC71'), ('Dropout', '#E74C3C')]:
    axes[1].scatter([], [], c=color, label=label, s=40)
axes[1].legend()
axes[1].grid(alpha=0.3)

plt.tight_layout()
plt.savefig('fig4_scatter_study_score.png', bbox_inches='tight', dpi=150)
plt.close()
print("    Saved: fig4_scatter_study_score.png")

# ─── 8. LINEAR REGRESSION ───────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  LINEAR REGRESSION — Predicting GPA")
print("=" * 60)

lr_features = ['attendance_rate', 'study_hours_per_week', 'failed_subjects',
               'work_hours_per_week', 'library_visits_per_month', 'counselor_visits']

X_lr = df[lr_features].values
y_lr = df['gpa'].values

X_train_lr, X_test_lr, y_train_lr, y_test_lr = train_test_split(
    X_lr, y_lr, test_size=0.2, random_state=42)

scaler_lr = StandardScaler()
X_train_lr_s = scaler_lr.fit_transform(X_train_lr)
X_test_lr_s = scaler_lr.transform(X_test_lr)

lr_model = LinearRegression()
lr_model.fit(X_train_lr_s, y_train_lr)
y_pred_lr = lr_model.predict(X_test_lr_s)

mse = mean_squared_error(y_test_lr, y_pred_lr)
r2 = r2_score(y_test_lr, y_pred_lr)
print(f"\n  MSE : {mse:.4f}")
print(f"  RMSE: {np.sqrt(mse):.4f}")
print(f"  R²  : {r2:.4f}")
print("\n  Feature Coefficients:")
for feat, coef in zip(lr_features, lr_model.coef_):
    print(f"    {feat:<35} : {coef:+.4f}")

# Figure 5 — Linear Regression Plot
print("[8] Generating Fig 5: Linear Regression...")
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('Linear Regression — GPA Prediction', fontsize=15, fontweight='bold')

sample_idx = np.random.choice(len(y_test_lr), 1000, replace=False)
axes[0].scatter(y_test_lr[sample_idx], y_pred_lr[sample_idx],
                alpha=0.4, s=15, color='#3498DB', edgecolors='none')
axes[0].plot([0, 4], [0, 4], 'r--', linewidth=2, label='Perfect Fit')
axes[0].set_xlabel('Actual GPA')
axes[0].set_ylabel('Predicted GPA')
axes[0].set_title(f'Actual vs Predicted (R² = {r2:.3f})')
axes[0].legend()
axes[0].grid(alpha=0.3)

coef_df = pd.Series(lr_model.coef_, index=lr_features).sort_values()
colors_bar = ['#E74C3C' if c < 0 else '#2ECC71' for c in coef_df.values]
axes[1].barh(coef_df.index, coef_df.values, color=colors_bar, edgecolor='white')
axes[1].axvline(0, color='black', linewidth=0.8)
axes[1].set_title('Feature Coefficients')
axes[1].set_xlabel('Coefficient Value')
axes[1].grid(axis='x', alpha=0.4)

plt.tight_layout()
plt.savefig('fig5_linear_regression.png', bbox_inches='tight', dpi=150)
plt.close()
print("    Saved: fig5_linear_regression.png")

# ─── 9. LOGISTIC REGRESSION ─────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  LOGISTIC REGRESSION — Predicting Dropout")
print("=" * 60)

le = LabelEncoder()
df_enc = df.copy()

for col in ['gender', 'ethnicity', 'region', 'school_type', 'family_income', 'parents_education']:
    df_enc[col] = df_enc[col].astype(str)   # ✅ VERY IMPORTANT
    df_enc[col] = le.fit_transform(df_enc[col])
    
log_features = ['attendance_rate', 'gpa', 'test_score', 'study_hours_per_week',
                'failed_subjects', 'work_hours_per_week', 'mental_health_issues',
                'bullying_incidents', 'substance_use', 'disciplinary_actions',
                'single_parent', 'family_income', 'internet_access']

X_log = df_enc[log_features].values
y_log = df_enc['dropout'].values

X_train, X_test, y_train, y_test = train_test_split(
    X_log, y_log, test_size=0.2, random_state=42, stratify=y_log)

scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

log_model = LogisticRegression(random_state=42, max_iter=1000, class_weight='balanced')
log_model.fit(X_train_s, y_train)

y_pred = log_model.predict(X_test_s)
y_proba = log_model.predict_proba(X_test_s)[:, 1]
auc = roc_auc_score(y_test, y_proba)

print(f"\n  AUC-ROC Score: {auc:.4f}")
print("\n  Classification Report:")
print(classification_report(y_test, y_pred, target_names=['Retained', 'Dropout']))

# Figure 6 — Logistic Regression
print("[9] Generating Fig 6: Logistic Regression...")
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('Logistic Regression — Dropout Prediction', fontsize=15, fontweight='bold')

cm = confusion_matrix(y_test, y_pred)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[0],
            xticklabels=['Retained', 'Dropout'],
            yticklabels=['Retained', 'Dropout'])
axes[0].set_title('Confusion Matrix')
axes[0].set_ylabel('Actual')
axes[0].set_xlabel('Predicted')

fpr, tpr, _ = roc_curve(y_test, y_proba)
axes[1].plot(fpr, tpr, color='#E74C3C', linewidth=2.5,
             label=f'ROC Curve (AUC = {auc:.3f})')
axes[1].plot([0, 1], [0, 1], 'k--', linewidth=1, label='Random Classifier')
axes[1].fill_between(fpr, tpr, alpha=0.15, color='#E74C3C')
axes[1].set_xlabel('False Positive Rate')
axes[1].set_ylabel('True Positive Rate')
axes[1].set_title('ROC Curve')
axes[1].legend(loc='lower right')
axes[1].grid(alpha=0.3)

plt.tight_layout()
plt.savefig('fig6_logistic_regression.png', bbox_inches='tight', dpi=150)
plt.close()
print("    Saved: fig6_logistic_regression.png")

print("\n" + "=" * 60)
print("  ANALYSIS COMPLETE — All 6 figures saved.")
print("=" * 60)
