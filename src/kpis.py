"""
03 - HR KPI Calculations
==========================
Employee Attrition Analysis Project — covers brief Step 5.

Run from project root:  python src/kpis.py
Outputs:
  - reports/kpi_summary.md
  - reports/kpi_summary.json   (machine-readable, feeds the HTML dashboard)
"""

import os
import json
import pandas as pd

from utils import load_clean_data, REPORTS_DIR


def compute_kpis(df: pd.DataFrame) -> dict:
    total = len(df)
    leavers = df[df["Attrition"] == "Yes"]
    stayers = df[df["Attrition"] == "No"]

    early_tenure = df[df["YearsAtCompany"] <= 1]
    high_performers = df[df["PerformanceRating"] == 4]

    kpis = {
        "Total Employees": total,
        "Overall Attrition Rate (%)": round(len(leavers) / total * 100, 2),
        "Average Age (years)": round(df["Age"].mean(), 1),
        "Average Tenure — YearsAtCompany (years)": round(df["YearsAtCompany"].mean(), 1),
        "Average Monthly Income (all)": round(df["MonthlyIncome"].mean(), 0),
        "Average Monthly Income — Stayed": round(stayers["MonthlyIncome"].mean(), 0),
        "Average Monthly Income — Left": round(leavers["MonthlyIncome"].mean(), 0),
        "Income Gap, Left vs Stayed (%)": round(
            (1 - leavers["MonthlyIncome"].mean() / stayers["MonthlyIncome"].mean()) * 100, 1
        ),
        "Overtime Rate — All Employees (%)": round((df["OverTime"] == "Yes").mean() * 100, 1),
        "Attrition Rate — OverTime Employees (%)": round(
            (df.loc[df["OverTime"] == "Yes", "Attrition"] == "Yes").mean() * 100, 1
        ),
        "Attrition Rate — Non-OverTime Employees (%)": round(
            (df.loc[df["OverTime"] == "No", "Attrition"] == "Yes").mean() * 100, 1
        ),
        "Average Job Satisfaction (1-4)": round(df["JobSatisfaction"].mean(), 2),
        "Average Work-Life Balance (1-4)": round(df["WorkLifeBalance"].mean(), 2),
        "Average Environment Satisfaction (1-4)": round(df["EnvironmentSatisfaction"].mean(), 2),
        "Average Years Since Last Promotion": round(df["YearsSinceLastPromotion"].mean(), 1),
        "Average Trainings Last Year": round(df["TrainingTimesLastYear"].mean(), 1),
        "Gender Split (M:F)": f"{(df['Gender']=='Male').sum()}:{(df['Gender']=='Female').sum()}",
        "Early-Tenure Headcount (<=1 yr)": len(early_tenure),
        "Early-Tenure Attrition Rate (%)": round(
            (early_tenure["Attrition"] == "Yes").mean() * 100, 1
        ) if len(early_tenure) else None,
        "High-Performer Headcount (Rating=4)": len(high_performers),
        "High-Performer Attrition Rate (%)": round(
            (high_performers["Attrition"] == "Yes").mean() * 100, 1
        ) if len(high_performers) else None,
        "Average Number of Companies Worked": round(df["NumCompaniesWorked"].mean(), 1),
    }
    return kpis


def write_reports(kpis: dict):
    md_path = os.path.join(REPORTS_DIR, "kpi_summary.md")
    json_path = os.path.join(REPORTS_DIR, "kpi_summary.json")

    lines = ["# HR KPI Summary", "", "| KPI | Value |", "|---|---|"]
    for k, v in kpis.items():
        lines.append(f"| {k} | {v} |")
    with open(md_path, "w") as f:
        f.write("\n".join(lines))

    with open(json_path, "w") as f:
        json.dump(kpis, f, indent=2)

    print(f"KPI markdown -> {md_path}")
    print(f"KPI json -> {json_path}")


def main():
    df = load_clean_data()
    kpis = compute_kpis(df)
    for k, v in kpis.items():
        print(f"{k:45s}: {v}")
    write_reports(kpis)


if __name__ == "__main__":
    main()
