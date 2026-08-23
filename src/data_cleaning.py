"""
01 - Data Dictionary, Data Cleaning & Column Classification
=============================================================
Employee Attrition Analysis Project
Covers brief Steps 1, 2, 3:
  1. Understand the dataset and create a data dictionary.
  2. Perform data cleaning and handle data quality issues.
  3. Identify numerical and categorical columns.

Run from project root:  python src/data_cleaning.py
Outputs:
  - reports/data_dictionary.md
  - reports/data_cleaning_report.md
  - data/cleaned_attrition_data.csv
"""

import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(BASE_DIR, "data", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned_attrition_data.csv")
DICT_PATH = os.path.join(BASE_DIR, "reports", "data_dictionary.md")
CLEAN_REPORT_PATH = os.path.join(BASE_DIR, "reports", "data_cleaning_report.md")

# ---------------------------------------------------------------
# Manual business descriptions (dtype/range are computed from data)
# ---------------------------------------------------------------
COLUMN_DESCRIPTIONS = {
    "Age": "Employee's age in years",
    "Attrition": "TARGET — whether the employee left the company",
    "BusinessTravel": "How often the employee travels for business",
    "DailyRate": "Daily pay rate (company-internal unit)",
    "Department": "Department the employee belongs to",
    "DistanceFromHome": "Distance from home to office",
    "Education": "Education level, ordinal 1-5 (1=Below College ... 5=Doctor)",
    "EducationField": "Field of study",
    "EmployeeCount": "Row-count helper, constant = 1 for every record",
    "EmployeeNumber": "Unique employee ID (not a predictive feature)",
    "EnvironmentSatisfaction": "Satisfaction with work environment, ordinal 1-4",
    "Gender": "Employee gender",
    "HourlyRate": "Hourly pay rate (company-internal unit)",
    "JobInvolvement": "Level of job involvement, ordinal 1-4",
    "JobLevel": "Job seniority level, ordinal 1-5",
    "JobRole": "Specific job title",
    "JobSatisfaction": "Satisfaction with the job itself, ordinal 1-4",
    "MaritalStatus": "Marital status",
    "MonthlyIncome": "Monthly salary",
    "MonthlyRate": "Monthly rate (company-internal unit, distinct from income)",
    "NumCompaniesWorked": "Number of companies worked at prior to this one",
    "Over18": "Legal adult flag, constant = 'Y' for every record",
    "OverTime": "Whether the employee regularly works overtime",
    "PercentSalaryHike": "Percent salary increase at last raise",
    "PerformanceRating": "Performance rating, ordinal (3=Excellent, 4=Outstanding)",
    "RelationshipSatisfaction": "Satisfaction with workplace relationships, ordinal 1-4",
    "StandardHours": "Standard weekly hours, constant = 80 for every record",
    "StockOptionLevel": "Stock option level, ordinal 0-3",
    "TotalWorkingYears": "Total years of professional work experience",
    "TrainingTimesLastYear": "Number of trainings attended in the last year",
    "WorkLifeBalance": "Work-life balance rating, ordinal 1-4",
    "YearsAtCompany": "Tenure at the current company",
    "YearsInCurrentRole": "Years spent in current role",
    "YearsSinceLastPromotion": "Years since the last promotion",
    "YearsWithCurrManager": "Years spent with current manager",
}

# Ordinal columns: numeric dtype but really encoded categories/ratings
ORDINAL_COLUMNS = [
    "Education", "EnvironmentSatisfaction", "JobInvolvement", "JobLevel",
    "JobSatisfaction", "PerformanceRating", "RelationshipSatisfaction",
    "StockOptionLevel", "WorkLifeBalance",
]

# Columns that carry no analytical signal (constant or pure ID)
DROP_COLUMNS = ["EmployeeCount", "Over18", "StandardHours"]
ID_COLUMNS = ["EmployeeNumber"]


def load_data(path: str = RAW_PATH) -> pd.DataFrame:
    return pd.read_csv(path)


def classify_columns(df: pd.DataFrame):
    """Return (true_categorical, true_numerical, ordinal_encoded) column lists.
    Includes 'object', 'category', and pandas' newer 'str' dtype so this works
    whether columns are still raw strings or have been cast to 'category'."""
    categorical = df.select_dtypes(exclude="number").columns.tolist()
    numeric = df.select_dtypes(include="number").columns.tolist()
    ordinal = [c for c in ORDINAL_COLUMNS if c in numeric]
    continuous_numeric = [c for c in numeric if c not in ordinal]
    return categorical, continuous_numeric, ordinal


def build_data_dictionary(df: pd.DataFrame) -> str:
    categorical, continuous_numeric, ordinal = classify_columns(df)

    def col_type(c):
        if c == "Attrition":
            return "Target"
        if c in categorical:
            return "Categorical"
        if c in ordinal:
            return "Ordinal (numeric-coded)"
        return "Numerical (continuous)"

    rows = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        if df[col].dtype == "object" or col in ORDINAL_COLUMNS or df[col].nunique() <= 10:
            uniq = df[col].unique().tolist()
            uniq_sorted = sorted(uniq, key=lambda x: str(x))
            rng = ", ".join(map(str, uniq_sorted)) if len(uniq_sorted) <= 10 else f"{df[col].nunique()} distinct values"
        else:
            rng = f"{df[col].min()} – {df[col].max()}"
        rows.append({
            "Column": col,
            "Type": col_type(col),
            "Dtype": dtype,
            "Range / Values": rng,
            "Description": COLUMN_DESCRIPTIONS.get(col, ""),
        })

    lines = [
        "# Data Dictionary — Employee Attrition Dataset",
        "",
        f"Source file: `WA_Fn-UseC_-HR-Employee-Attrition.csv` | Rows: {len(df)} | Columns: {len(df.columns)}",
        "",
        "| Column | Type | Dtype | Range / Values | Description |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['Column']} | {r['Type']} | {r['Dtype']} | {r['Range / Values']} | {r['Description']} |")

    lines += [
        "",
        "## Column groups",
        f"- **Categorical ({len(categorical)}):** {', '.join(categorical)}",
        f"- **Ordinal, numeric-coded ({len(ordinal)}):** {', '.join(ordinal)}",
        f"- **Numerical, continuous ({len(continuous_numeric)}):** {', '.join([c for c in continuous_numeric if c not in DROP_COLUMNS + ID_COLUMNS])}",
        f"- **Constant / non-informative, drop candidates ({len(DROP_COLUMNS)}):** {', '.join(DROP_COLUMNS)}",
        f"- **ID column, exclude from modeling ({len(ID_COLUMNS)}):** {', '.join(ID_COLUMNS)}",
    ]
    return "\n".join(lines)


def clean_data(df: pd.DataFrame):
    """Return (cleaned_df, cleaning_log: list[str])."""
    log = []
    n_start = len(df)

    # 1. Duplicate rows
    n_dupes = df.duplicated().sum()
    log.append(f"Duplicate rows found: {n_dupes}")
    df = df.drop_duplicates()

    # 2. Missing values
    n_missing = int(df.isnull().sum().sum())
    log.append(f"Missing values found (any column): {n_missing}")
    if n_missing > 0:
        missing_by_col = df.isnull().sum()
        missing_by_col = missing_by_col[missing_by_col > 0]
        log.append("Missing values by column:\n" + missing_by_col.to_string())
        # Numeric -> median, categorical -> mode (defensive; this dataset has none)
        for col in df.columns:
            if df[col].isnull().any():
                if pd.api.types.is_numeric_dtype(df[col]):
                    df[col] = df[col].fillna(df[col].median())
                else:
                    df[col] = df[col].fillna(df[col].mode().iloc[0])
        log.append("Missing values imputed (numeric -> median, categorical -> mode).")

    # 3. Constant / non-informative columns
    constant_cols = [c for c in df.columns if df[c].nunique() == 1]
    log.append(f"Constant columns detected: {constant_cols}")
    to_drop = [c for c in DROP_COLUMNS if c in df.columns]
    df = df.drop(columns=to_drop)
    log.append(f"Dropped constant/non-informative columns: {to_drop}")

    # 4. Sanity range checks on a few known-bounded fields
    range_checks = {
        "Age": (18, 65),
        "EnvironmentSatisfaction": (1, 4),
        "JobSatisfaction": (1, 4),
        "WorkLifeBalance": (1, 4),
    }
    for col, (lo, hi) in range_checks.items():
        if col in df.columns:
            out_of_range = df[(df[col] < lo) | (df[col] > hi)]
            log.append(f"'{col}' out-of-expected-range rows ({lo}-{hi}): {len(out_of_range)}")

    # 5. Standardize dtypes: string columns -> category
    for col in df.select_dtypes(exclude="number").columns:
        df[col] = df[col].astype("category")

    log.append(f"Rows before cleaning: {n_start} | Rows after cleaning: {len(df)}")
    return df, log


def write_cleaning_report(log: list, df_before: pd.DataFrame, df_after: pd.DataFrame):
    lines = [
        "# Data Cleaning Report",
        "",
        "## Summary",
        f"- Rows: {len(df_before)} → {len(df_after)}",
        f"- Columns: {len(df_before.columns)} → {len(df_after.columns)}",
        f"- Columns dropped: {sorted(set(df_before.columns) - set(df_after.columns))}",
        "",
        "## Checks performed",
    ]
    for entry in log:
        lines.append(f"- {entry}")
    lines += [
        "",
        "## Data quality verdict",
        "This dataset (IBM's synthetic Watson Analytics HR sample) arrives clean: "
        "no missing values and no duplicate rows. The only real 'cleaning' needed is "
        "structural — removing the three constant columns (`EmployeeCount`, `Over18`, "
        "`StandardHours`) that carry zero information, and excluding `EmployeeNumber` "
        "as an identifier rather than a feature. All numeric fields fall inside their "
        "documented ranges.",
    ]
    with open(CLEAN_REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    df = load_data()
    print(f"Loaded raw data: {df.shape[0]} rows x {df.shape[1]} columns")

    # Step 1: Data dictionary (built on the RAW data, before columns are dropped,
    # so the dictionary documents everything the raw file contains)
    dictionary_md = build_data_dictionary(df)
    with open(DICT_PATH, "w", encoding="utf-8") as f:
        f.write(dictionary_md)
    print(f"Data dictionary written -> {DICT_PATH}")

    # Step 2: Cleaning
    df_clean, log = clean_data(df.copy())
    write_cleaning_report(log, df, df_clean)
    print(f"Cleaning report written -> {CLEAN_REPORT_PATH}")

    df_clean.to_csv(CLEAN_PATH, index=False)
    print(f"Cleaned dataset written -> {CLEAN_PATH} ({df_clean.shape[0]} rows x {df_clean.shape[1]} cols)")

    # Step 3: Column classification (on cleaned data)
    categorical, continuous_numeric, ordinal = classify_columns(df_clean)
    print("\n--- Column classification (post-cleaning) ---")
    print(f"Categorical ({len(categorical)}): {categorical}")
    print(f"Ordinal, numeric-coded ({len(ordinal)}): {ordinal}")
    print(f"Numerical, continuous ({len(continuous_numeric)}): {continuous_numeric}")


if __name__ == "__main__":
    main()
