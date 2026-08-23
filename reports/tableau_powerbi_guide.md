# Rebuilding This Dashboard in Tableau or Power BI

`dashboard.html` is a working interactive dashboard you can open right now, and its charts
match what's described below — but it's HTML/JS, not a native `.twbx` (Tableau) or `.pbix`
(Power BI) file, which can only be created from inside that actual software. Point either
tool at `data/cleaned_attrition_data.csv` (1,470 rows, 32 columns, no missing values) and
follow this guide to reproduce the same views natively.

## 1. Connect the data source

- **Tableau:** Connect → Text File → `data/cleaned_attrition_data.csv`
- **Power BI:** Get Data → Text/CSV → `data/cleaned_attrition_data.csv`

`EmployeeNumber` is a unique ID — set it to **Dimension** and do not aggregate it.

## 2. Field roles

| Field type | Columns |
|---|---|
| **Dimensions** (categorical) | Attrition, Department, JobRole, Gender, MaritalStatus, EducationField, BusinessTravel, OverTime |
| **Dimensions** (ordinal — treat as discrete, not continuous) | Education, EnvironmentSatisfaction, JobInvolvement, JobLevel, JobSatisfaction, PerformanceRating, RelationshipSatisfaction, StockOptionLevel, WorkLifeBalance |
| **Measures** (continuous) | Age, DailyRate, DistanceFromHome, HourlyRate, MonthlyIncome, MonthlyRate, NumCompaniesWorked, PercentSalaryHike, TotalWorkingYears, TrainingTimesLastYear, YearsAtCompany, YearsInCurrentRole, YearsSinceLastPromotion, YearsWithCurrManager |

## 3. Calculated fields to create

**Attrition Flag** (needed for rate math — SUM-able version of the Yes/No text field)
- Tableau: `IF [Attrition] = "Yes" THEN 1 ELSE 0 END`
- Power BI (DAX column): `AttritionFlag = IF('cleaned_attrition_data'[Attrition] = "Yes", 1, 0)`

**Attrition Rate** (used in every bar chart as the actual plotted measure)
- Tableau: `SUM([Attrition Flag]) / COUNT([EmployeeNumber])` — format as a percentage
- Power BI (DAX measure): `Attrition Rate = DIVIDE(SUM('cleaned_attrition_data'[AttritionFlag]), COUNTROWS('cleaned_attrition_data'))`

**Age Band** (5 groups, matches `visuals/14_attrition_by_agegroup.png`)
- Tableau: create Bins on `Age` with a size of 10, then manually relabel, **or** use a calc:
  `IF [Age]<=24 THEN "18-24" ELSEIF [Age]<=34 THEN "25-34" ELSEIF [Age]<=44 THEN "35-44" ELSEIF [Age]<=54 THEN "45-54" ELSE "55+" END`
- Power BI: New Column with nested `SWITCH(TRUE(), ...)` using the same breakpoints

**Income Band** (matches `visuals/15_attrition_by_income_band.png`)
- Breakpoints: `<3000`, `3000–6000`, `6000–10000`, `10000+`

## 4. Views to build (mirrors every chart in `dashboard.html` / `visuals/`)

| View | Chart type | Rows / Columns |
|---|---|---|
| Attrition rate by Job Role | Horizontal bar, sorted descending | Rows: JobRole · Columns: Attrition Rate |
| Attrition rate by Department | Bar | Columns: Department · Rows: Attrition Rate |
| Attrition rate by Overtime | Bar (2 bars) | Columns: OverTime · Rows: Attrition Rate |
| Attrition rate by Work-Life Balance | Bar (4 bars) | Columns: WorkLifeBalance (discrete) · Rows: Attrition Rate |
| Attrition rate by Job Satisfaction | Bar (4 bars) | Columns: JobSatisfaction (discrete) · Rows: Attrition Rate |
| Monthly Income, stayed vs left | Box plot | Columns: Attrition · Rows: MonthlyIncome |
| Age distribution, stayed vs left | Histogram (overlaid or dual-axis) | Rows: Age (binned) · Columns: CNTD(EmployeeNumber), split/colored by Attrition |
| Correlation heatmap | Highlight table / matrix | All continuous measures × each other, color = correlation coefficient |

**Filter:** add `Department` as a dashboard-level filter (or a Tableau "Filter Action" /
Power BI slicer) applied to every view — this reproduces the department dropdown in
`dashboard.html`.

**Color:** use two fixed colors for `Attrition` everywhere — amber/orange for "Yes",
teal/blue for "No" — so every chart in the dashboard reads consistently at a glance.

## 5. Factor importance panel

The "Top factors associated with attrition" chart in `dashboard.html` comes from a
Random Forest model (`src/segment_pattern_analysis.py`, hold-out ROC-AUC 0.777), not
from Tableau/Power BI's native aggregation. Neither tool trains ML models by default —
options: (a) import `reports/factor_importance.json` as its own small data source and
chart it as a static horizontal bar, or (b) use Power BI's **Key Influencers** visual,
which runs a similar analysis natively and can replace this panel entirely.
