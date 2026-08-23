# EDA Report

## 1. Dataset shape
1470 employees, 32 columns after cleaning.

## 2. Target variable
Attrition is imbalanced: **1233 stayed** vs **237 left**
(16.1% attrition rate). Keep this in mind for any
modeling step — accuracy alone would be a misleading metric; precision/recall or a
balanced-class model is more appropriate.

![Attrition class balance](../visuals/01_attrition_class_balance.png)

## 3. Numeric feature summary
See `reports/numeric_summary.csv` for the full table (mean, std, quartiles for every
continuous field). Headline ranges:
- Age: 18–60 (mean 36.9)
- MonthlyIncome: 1009–19999 (mean 6503)
- TotalWorkingYears: 0–40 (mean 11.3)
- YearsAtCompany: 0–40 (mean 7.0)

## 4. Categorical feature summary
- **Attrition**: No (1233), Yes (237)
- **BusinessTravel**: Travel_Rarely (1043), Travel_Frequently (277), Non-Travel (150)
- **Department**: Research & Development (961), Sales (446), Human Resources (63)
- **EducationField**: Life Sciences (606), Medical (464), Marketing (159), Technical Degree (132), Other (82), Human Resources (27)
- **Gender**: Male (882), Female (588)
- **JobRole**: Sales Executive (326), Research Scientist (292), Laboratory Technician (259), Manufacturing Director (145), Healthcare Representative (131), Manager (102), Sales Representative (83), Research Director (80), Human Resources (52)
- **MaritalStatus**: Married (673), Single (470), Divorced (327)
- **OverTime**: No (1054), Yes (416)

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
- JobLevel: 0.95
- TotalWorkingYears: 0.77
- YearsAtCompany: 0.51
- Age: 0.50
- YearsInCurrentRole: 0.36
- YearsSinceLastPromotion: 0.34
- YearsWithCurrManager: 0.34
- NumCompaniesWorked: 0.15

`JobLevel` and `TotalWorkingYears` are the dominant income drivers (as expected —
this is compensation structure, not an attrition signal by itself). The
`YearsAtCompany` / `YearsInCurrentRole` / `YearsWithCurrManager` group is highly
inter-correlated, which is expected (they all grow together with tenure) — worth
remembering if any of these feed a predictive model, since collinearity there can
distort coefficient-based interpretations.
