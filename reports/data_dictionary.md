# Data Dictionary — Employee Attrition Dataset

Source file: `WA_Fn-UseC_-HR-Employee-Attrition.csv` | Rows: 1470 | Columns: 35

| Column | Type | Dtype | Range / Values | Description |
|---|---|---|---|---|
| Age | Numerical (continuous) | int64 | 18 – 60 | Employee's age in years |
| Attrition | Target | str | No, Yes | TARGET — whether the employee left the company |
| BusinessTravel | Categorical | str | Non-Travel, Travel_Frequently, Travel_Rarely | How often the employee travels for business |
| DailyRate | Numerical (continuous) | int64 | 102 – 1499 | Daily pay rate (company-internal unit) |
| Department | Categorical | str | Human Resources, Research & Development, Sales | Department the employee belongs to |
| DistanceFromHome | Numerical (continuous) | int64 | 1 – 29 | Distance from home to office |
| Education | Ordinal (numeric-coded) | int64 | 1, 2, 3, 4, 5 | Education level, ordinal 1-5 (1=Below College ... 5=Doctor) |
| EducationField | Categorical | str | Human Resources, Life Sciences, Marketing, Medical, Other, Technical Degree | Field of study |
| EmployeeCount | Numerical (continuous) | int64 | 1 | Row-count helper, constant = 1 for every record |
| EmployeeNumber | Numerical (continuous) | int64 | 1 – 2068 | Unique employee ID (not a predictive feature) |
| EnvironmentSatisfaction | Ordinal (numeric-coded) | int64 | 1, 2, 3, 4 | Satisfaction with work environment, ordinal 1-4 |
| Gender | Categorical | str | Female, Male | Employee gender |
| HourlyRate | Numerical (continuous) | int64 | 30 – 100 | Hourly pay rate (company-internal unit) |
| JobInvolvement | Ordinal (numeric-coded) | int64 | 1, 2, 3, 4 | Level of job involvement, ordinal 1-4 |
| JobLevel | Ordinal (numeric-coded) | int64 | 1, 2, 3, 4, 5 | Job seniority level, ordinal 1-5 |
| JobRole | Categorical | str | Healthcare Representative, Human Resources, Laboratory Technician, Manager, Manufacturing Director, Research Director, Research Scientist, Sales Executive, Sales Representative | Specific job title |
| JobSatisfaction | Ordinal (numeric-coded) | int64 | 1, 2, 3, 4 | Satisfaction with the job itself, ordinal 1-4 |
| MaritalStatus | Categorical | str | Divorced, Married, Single | Marital status |
| MonthlyIncome | Numerical (continuous) | int64 | 1009 – 19999 | Monthly salary |
| MonthlyRate | Numerical (continuous) | int64 | 2094 – 26999 | Monthly rate (company-internal unit, distinct from income) |
| NumCompaniesWorked | Numerical (continuous) | int64 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 | Number of companies worked at prior to this one |
| Over18 | Categorical | str | Y | Legal adult flag, constant = 'Y' for every record |
| OverTime | Categorical | str | No, Yes | Whether the employee regularly works overtime |
| PercentSalaryHike | Numerical (continuous) | int64 | 11 – 25 | Percent salary increase at last raise |
| PerformanceRating | Ordinal (numeric-coded) | int64 | 3, 4 | Performance rating, ordinal (3=Excellent, 4=Outstanding) |
| RelationshipSatisfaction | Ordinal (numeric-coded) | int64 | 1, 2, 3, 4 | Satisfaction with workplace relationships, ordinal 1-4 |
| StandardHours | Numerical (continuous) | int64 | 80 | Standard weekly hours, constant = 80 for every record |
| StockOptionLevel | Ordinal (numeric-coded) | int64 | 0, 1, 2, 3 | Stock option level, ordinal 0-3 |
| TotalWorkingYears | Numerical (continuous) | int64 | 0 – 40 | Total years of professional work experience |
| TrainingTimesLastYear | Numerical (continuous) | int64 | 0, 1, 2, 3, 4, 5, 6 | Number of trainings attended in the last year |
| WorkLifeBalance | Ordinal (numeric-coded) | int64 | 1, 2, 3, 4 | Work-life balance rating, ordinal 1-4 |
| YearsAtCompany | Numerical (continuous) | int64 | 0 – 40 | Tenure at the current company |
| YearsInCurrentRole | Numerical (continuous) | int64 | 0 – 18 | Years spent in current role |
| YearsSinceLastPromotion | Numerical (continuous) | int64 | 0 – 15 | Years since the last promotion |
| YearsWithCurrManager | Numerical (continuous) | int64 | 0 – 17 | Years spent with current manager |

## Column groups
- **Categorical (9):** Attrition, BusinessTravel, Department, EducationField, Gender, JobRole, MaritalStatus, Over18, OverTime
- **Ordinal, numeric-coded (9):** Education, EnvironmentSatisfaction, JobInvolvement, JobLevel, JobSatisfaction, PerformanceRating, RelationshipSatisfaction, StockOptionLevel, WorkLifeBalance
- **Numerical, continuous (17):** Age, DailyRate, DistanceFromHome, HourlyRate, MonthlyIncome, MonthlyRate, NumCompaniesWorked, PercentSalaryHike, TotalWorkingYears, TrainingTimesLastYear, YearsAtCompany, YearsInCurrentRole, YearsSinceLastPromotion, YearsWithCurrManager
- **Constant / non-informative, drop candidates (3):** EmployeeCount, Over18, StandardHours
- **ID column, exclude from modeling (1):** EmployeeNumber