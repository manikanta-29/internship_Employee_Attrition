"""
02 - Exploratory Data Analysis (EDA)
=====================================
Employee Attrition Analysis Project — covers brief Step 4.

Run from project root:  python src/eda.py
(requires data/cleaned_attrition_data.csv — run data_cleaning.py first)

Outputs:
  - visuals/01_attrition_class_balance.png
  - visuals/02_age_distribution_by_attrition.png
  - visuals/03_monthlyincome_by_attrition.png
  - visuals/04_tenure_years_by_attrition.png
  - visuals/05_distance_from_home_by_attrition.png
  - visuals/06_correlation_heatmap.png
  - reports/numeric_summary.csv
  - reports/eda_report.md
"""

import os
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

from utils import (
    load_clean_data, savefig, REPORTS_DIR, ATTRITION_PALETTE, ORDINAL_COLUMNS,
)


def target_balance_chart(df):
    fig, ax = plt.subplots(figsize=(5, 4))
    counts = df["Attrition"].value_counts().reindex(["No", "Yes"])
    ax.bar(counts.index, counts.values, color=[ATTRITION_PALETTE[c] for c in counts.index])
    ax.set_ylim(0, counts.max() * 1.22)  # headroom so labels never touch the title
    for i, v in enumerate(counts.values):
        ax.text(i, v + counts.max() * 0.03, f"{v}\n({v/len(df)*100:.1f}%)", ha="center", fontsize=10)
    ax.set_title("Attrition Class Balance", pad=14)
    ax.set_ylabel("Employees")
    savefig(fig, "01_attrition_class_balance.png")


def age_distribution_chart(df):
    fig, ax = plt.subplots(figsize=(6, 4))
    for label, color in ATTRITION_PALETTE.items():
        sns.kdeplot(df.loc[df["Attrition"] == label, "Age"], ax=ax, label=label,
                    color=color, fill=True, alpha=0.3)
    ax.set_title("Age Distribution by Attrition")
    ax.set_xlabel("Age")
    ax.legend(title="Attrition")
    savefig(fig, "02_age_distribution_by_attrition.png")


def income_box_chart(df):
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.boxplot(data=df, x="Attrition", y="MonthlyIncome", order=["No", "Yes"],
                palette=ATTRITION_PALETTE, ax=ax, hue="Attrition", legend=False)
    ax.set_title("Monthly Income by Attrition")
    savefig(fig, "03_monthlyincome_by_attrition.png")


def tenure_box_chart(df):
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.boxplot(data=df, x="Attrition", y="YearsAtCompany", order=["No", "Yes"],
                palette=ATTRITION_PALETTE, ax=ax, hue="Attrition", legend=False)
    ax.set_title("Years at Company by Attrition")
    savefig(fig, "04_tenure_years_by_attrition.png")


def distance_box_chart(df):
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.boxplot(data=df, x="Attrition", y="DistanceFromHome", order=["No", "Yes"],
                palette=ATTRITION_PALETTE, ax=ax, hue="Attrition", legend=False)
    ax.set_title("Distance From Home by Attrition")
    savefig(fig, "05_distance_from_home_by_attrition.png")


def correlation_heatmap(df):
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    numeric_cols = [c for c in numeric_cols if c != "EmployeeNumber"]
    corr = df[numeric_cols].corr()
    fig, ax = plt.subplots(figsize=(13, 11))
    sns.heatmap(corr, cmap="coolwarm", center=0, annot=False, ax=ax, linewidths=0.3)
    ax.set_title("Correlation Heatmap — Numeric & Ordinal Features")
    savefig(fig, "06_correlation_heatmap.png")
    return corr


def top_correlations_with(corr: pd.DataFrame, ordinal_target="JobLevel", n=8):
    """Small helper used in the report to surface the strongest relationships."""
    s = corr["MonthlyIncome"].drop("MonthlyIncome").abs().sort_values(ascending=False)
    return s.head(n)


def main():
    df = load_clean_data()
    print(f"Loaded cleaned data: {df.shape[0]} rows x {df.shape[1]} columns")

    target_balance_chart(df)
    age_distribution_chart(df)
    income_box_chart(df)
    tenure_box_chart(df)
    distance_box_chart(df)
    corr = correlation_heatmap(df)

    # Numeric summary table
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    numeric_cols = [c for c in numeric_cols if c != "EmployeeNumber"]
    summary = df[numeric_cols].describe().T.round(1)
    summary_path = os.path.join(REPORTS_DIR, "numeric_summary.csv")
    summary.to_csv(summary_path)
    print(f"Numeric summary -> {summary_path}")

    # Categorical value counts
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()
    cat_lines = []
    for c in cat_cols:
        vc = df[c].value_counts()
        cat_lines.append(f"**{c}**: " + ", ".join(f"{k} ({v})" for k, v in vc.items()))

    top_income_corr = top_correlations_with(corr)

    report = f"""# EDA Report

## 1. Dataset shape
{df.shape[0]} employees, {df.shape[1]} columns after cleaning.

## 2. Target variable
Attrition is imbalanced: **{(df['Attrition']=='No').sum()} stayed** vs **{(df['Attrition']=='Yes').sum()} left**
({(df['Attrition']=='Yes').mean()*100:.1f}% attrition rate). Keep this in mind for any
modeling step — accuracy alone would be a misleading metric; precision/recall or a
balanced-class model is more appropriate.

![Attrition class balance](../visuals/01_attrition_class_balance.png)

## 3. Numeric feature summary
See `reports/numeric_summary.csv` for the full table (mean, std, quartiles for every
continuous field). Headline ranges:
- Age: {df['Age'].min()}–{df['Age'].max()} (mean {df['Age'].mean():.1f})
- MonthlyIncome: {df['MonthlyIncome'].min()}–{df['MonthlyIncome'].max()} (mean {df['MonthlyIncome'].mean():.0f})
- TotalWorkingYears: {df['TotalWorkingYears'].min()}–{df['TotalWorkingYears'].max()} (mean {df['TotalWorkingYears'].mean():.1f})
- YearsAtCompany: {df['YearsAtCompany'].min()}–{df['YearsAtCompany'].max()} (mean {df['YearsAtCompany'].mean():.1f})

## 4. Categorical feature summary
{chr(10).join('- ' + l for l in cat_lines)}

## 5. Distributions split by Attrition

**Age** — leavers skew younger; the density peak for "Yes" sits to the left of "No".

![Age distribution by attrition](../visuals/02_age_distribution_by_attrition.png)

**Monthly Income** — leavers cluster at lower income; median is visibly lower than stayers.

![Monthly income by attrition](../visuals/03_monthlyincome_by_attrition.png)

**Years at Company** — leavers tend to have shorter tenure, with more early-tenure outliers.

![Tenure by attrition](../visuals/04_tenure_years_by_attrition.png)

**Distance From Home** — leavers show a slightly wider spread toward longer commutes.

![Distance from home by attrition](../visuals/05_distance_from_home_by_attrition.png)

## 6. Correlation structure

![Correlation heatmap](../visuals/06_correlation_heatmap.png)

Strongest absolute correlations with `MonthlyIncome`:
{chr(10).join(f'- {idx}: {val:.2f}' for idx, val in top_income_corr.items())}

`JobLevel` and `TotalWorkingYears` are the dominant income drivers (as expected —
this is compensation structure, not an attrition signal by itself). The
`YearsAtCompany` / `YearsInCurrentRole` / `YearsWithCurrManager` group is highly
inter-correlated, which is expected (they all grow together with tenure) — worth
remembering if any of these feed a predictive model, since collinearity there can
distort coefficient-based interpretations.
"""
    report_path = os.path.join(REPORTS_DIR, "eda_report.md")
    with open(report_path, "w") as f:
        f.write(report)
    print(f"EDA report -> {report_path}")


if __name__ == "__main__":
    main()
