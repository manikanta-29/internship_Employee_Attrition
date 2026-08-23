"""
04 - Segment Analysis, Targeted Patterns & Factor Importance
================================================================
Employee Attrition Analysis Project — covers brief Steps 6 & 7:
  6. Analyze attrition across different employee segments.
  7. Identify patterns related to salary, overtime, job satisfaction,
     and work-life balance.
Also trains a lightweight classifier to rank the factors most
predictive of attrition, in support of the project objective
("identify factors affecting employee turnover").

Run from project root:  python src/segment_pattern_analysis.py
Outputs:
  - visuals/07..15 segment/pattern charts
  - visuals/16_feature_importance.png
  - reports/segment_and_pattern_report.md
"""

import os
import json
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, classification_report

from utils import load_clean_data, savefig, attrition_rate_by, REPORTS_DIR, ATTRITION_PALETTE

SEGMENT_COLS = ["Department", "JobRole", "MaritalStatus", "BusinessTravel", "Gender", "Education"]


def rate_bar_chart(df, col, filename, title, rotate=0):
    rate = attrition_rate_by(df, col)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(rate.index.astype(str), rate.values, color="#C44E52")
    ax.axhline(rate.mean(), color="grey", ls="--", lw=1,
               label=f"segment avg {rate.mean():.1f}%")
    overall = (df["Attrition"] == "Yes").mean() * 100
    ax.axhline(overall, color="black", ls=":", lw=1.2, label=f"overall {overall:.1f}%")
    for b, v in zip(bars, rate.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v}%", ha="center", fontsize=9)
    ax.set_ylabel("Attrition rate (%)")
    ax.set_title(title)
    ax.set_ylim(0, max(rate.values) * 1.25)
    plt.xticks(rotation=rotate, ha="right" if rotate else "center")
    ax.legend(fontsize=8)
    savefig(fig, filename)
    return rate


def worklife_and_satisfaction_charts(df):
    wlb = rate_bar_chart(df, "WorkLifeBalance", "10_attrition_by_worklifebalance.png",
                          "Attrition Rate by Work-Life Balance (1=Bad, 4=Best)")
    jobsat = rate_bar_chart(df, "JobSatisfaction", "11_attrition_by_jobsatisfaction.png",
                             "Attrition Rate by Job Satisfaction (1=Low, 4=Very High)")
    return wlb, jobsat


def income_band_chart(df):
    bands = pd.cut(df["MonthlyIncome"], bins=[0, 3000, 6000, 10000, 20000],
                    labels=["<3000", "3000-6000", "6000-10000", "10000+"])
    tmp = df.copy()
    tmp["IncomeBand"] = bands
    rate = rate_bar_chart(tmp, "IncomeBand", "15_attrition_by_income_band.png",
                           "Attrition Rate by Monthly Income Band")
    return rate


def age_band_chart(df):
    bands = pd.cut(df["Age"], bins=[17, 24, 34, 44, 54, 61],
                    labels=["18-24", "25-34", "35-44", "45-54", "55+"])
    tmp = df.copy()
    tmp["AgeBand"] = bands
    rate = rate_bar_chart(tmp, "AgeBand", "14_attrition_by_agegroup.png",
                           "Attrition Rate by Age Group")
    return rate


def train_feature_importance(df):
    """RandomForest on the cleaned data to rank factors associated with attrition.
    Purpose is interpretability (which features matter), not production prediction."""
    model_df = df.drop(columns=["EmployeeNumber"]).copy()
    y = (model_df["Attrition"] == "Yes").astype(int)
    X = model_df.drop(columns=["Attrition"])

    cat_cols = X.select_dtypes(exclude="number").columns.tolist()
    X_encoded = pd.get_dummies(X, columns=cat_cols, drop_first=False)

    X_train, X_test, y_train, y_test = train_test_split(
        X_encoded, y, test_size=0.25, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=400, max_depth=8, class_weight="balanced",
        random_state=42, n_jobs=-1
    )
    clf.fit(X_train, y_train)

    proba = clf.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, proba)
    report = classification_report(y_test, clf.predict(X_test), target_names=["Stayed", "Left"])

    # Roll one-hot dummy importances back up to their original column
    importances = pd.Series(clf.feature_importances_, index=X_encoded.columns)
    rolled = {}
    for col in X.columns:
        matches = [c for c in importances.index if c == col or c.startswith(col + "_")]
        rolled[col] = importances[matches].sum()
    rolled = pd.Series(rolled).sort_values(ascending=False)

    top15 = rolled.head(15)
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.barh(top15.index[::-1], top15.values[::-1], color="#4C72B0")
    ax.set_title("Top Factors Associated with Attrition\n(Random Forest feature importance)")
    ax.set_xlabel("Relative importance")
    savefig(fig, "16_feature_importance.png")

    return top15, auc, report


def main():
    df = load_clean_data()
    print(f"Loaded cleaned data: {df.shape[0]} rows x {df.shape[1]} columns")

    print("\n--- Step 6: Segment breakdown ---")
    segment_rates = {}
    rate_bar_chart(df, "Department", "07_attrition_by_department.png",
                   "Attrition Rate by Department")
    segment_rates["JobRole"] = rate_bar_chart(df, "JobRole", "08_attrition_by_jobrole.png",
                                               "Attrition Rate by Job Role", rotate=30)
    segment_rates["MaritalStatus"] = rate_bar_chart(df, "MaritalStatus", "12_attrition_by_maritalstatus.png",
                                                      "Attrition Rate by Marital Status")
    segment_rates["BusinessTravel"] = rate_bar_chart(df, "BusinessTravel", "13_attrition_by_businesstravel.png",
                                                        "Attrition Rate by Business Travel", rotate=20)
    segment_rates["AgeBand"] = age_band_chart(df)

    print("\n--- Step 7: Targeted patterns (salary, overtime, satisfaction, work-life) ---")
    rate_bar_chart(df, "OverTime", "09_attrition_by_overtime.png", "Attrition Rate by OverTime")
    wlb_rate, jobsat_rate = worklife_and_satisfaction_charts(df)
    income_rate = income_band_chart(df)

    print("\n--- Factor importance (RandomForest) ---")
    top_factors, auc, class_report = train_feature_importance(df)
    print(top_factors)
    print(f"\nHold-out ROC-AUC: {auc:.3f}")
    print(class_report)

    # ---- Assemble report ----
    dept_rate = attrition_rate_by(df, "Department")
    lines = [
        "# Segment & Pattern Analysis Report",
        "",
        "## Step 6 — Attrition by employee segment",
        "",
        "**Department**",
        "",
        dept_rate.to_frame("Attrition %").to_markdown(),
        "",
        "![Attrition by department](../visuals/07_attrition_by_department.png)",
        "",
        "**Job Role** (sorted highest to lowest risk)",
        "",
        "![Attrition by job role](../visuals/08_attrition_by_jobrole.png)",
        "",
        f"Highest-risk role: **{segment_rates['JobRole'].idxmax()}** at {segment_rates['JobRole'].max()}%. "
        f"Lowest-risk role: **{segment_rates['JobRole'].idxmin()}** at {segment_rates['JobRole'].min()}%.",
        "",
        "**Marital Status**",
        "",
        "![Attrition by marital status](../visuals/12_attrition_by_maritalstatus.png)",
        "",
        f"Singles leave at {segment_rates['MaritalStatus'].get('Single', 'n/a')}%, "
        f"noticeably above married ({segment_rates['MaritalStatus'].get('Married', 'n/a')}%) "
        f"and divorced ({segment_rates['MaritalStatus'].get('Divorced', 'n/a')}%) employees.",
        "",
        "**Business Travel**",
        "",
        "![Attrition by business travel](../visuals/13_attrition_by_businesstravel.png)",
        "",
        "**Age Group**",
        "",
        "![Attrition by age group](../visuals/14_attrition_by_agegroup.png)",
        "",
        f"Youngest band (18-24) shows the highest attrition risk at "
        f"{segment_rates['AgeBand'].get('18-24', 'n/a')}%, dropping steadily with age.",
        "",
        "## Step 7 — Targeted patterns",
        "",
        "**Overtime** — the single strongest lever in the dataset:",
        "",
        "![Attrition by overtime](../visuals/09_attrition_by_overtime.png)",
        "",
        "**Work-Life Balance** (1=Bad ... 4=Best):",
        "",
        "![Attrition by work-life balance](../visuals/10_attrition_by_worklifebalance.png)",
        "",
        f"Employees rating their work-life balance 'Bad' (1) leave at {wlb_rate.get(1, 'n/a')}%, "
        f"roughly double the rate of any better-rated group.",
        "",
        "**Job Satisfaction** (1=Low ... 4=Very High):",
        "",
        "![Attrition by job satisfaction](../visuals/11_attrition_by_jobsatisfaction.png)",
        "",
        "**Salary (Monthly Income band)**:",
        "",
        "![Attrition by income band](../visuals/15_attrition_by_income_band.png)",
        "",
        f"Attrition falls almost monotonically as income rises — "
        f"{income_rate.iloc[0]}% in the lowest band down to {income_rate.iloc[-1]}% in the highest.",
        "",
        "## Factor importance — what most predicts attrition",
        "",
        "A Random Forest classifier (class-balanced, 400 trees, hold-out ROC-AUC "
        f"= {auc:.2f}) was fit purely to rank feature importance — not for production "
        "prediction, since 1,470 rows is a small sample for that purpose.",
        "",
        "![Feature importance](../visuals/16_feature_importance.png)",
        "",
        "Top 10 factors:",
        "",
        "\n".join(f"{i+1}. {name}: {val:.3f}" for i, (name, val) in enumerate(top_factors.head(10).items())),
    ]
    report_path = os.path.join(REPORTS_DIR, "segment_and_pattern_report.md")
    with open(report_path, "w") as f:
        f.write("\n".join(lines))
    print(f"\nSegment & pattern report -> {report_path}")

    # Machine-readable export for the dashboard build step
    export = {
        "top_factors": {k: round(v, 4) for k, v in top_factors.items()},
        "roc_auc": round(auc, 3),
    }
    export_path = os.path.join(REPORTS_DIR, "factor_importance.json")
    with open(export_path, "w") as f:
        json.dump(export, f, indent=2)
    print(f"Factor importance json -> {export_path}")


if __name__ == "__main__":
    main()
