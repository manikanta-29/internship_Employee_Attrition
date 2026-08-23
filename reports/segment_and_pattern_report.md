# Segment & Pattern Analysis Report

## Step 6 — Attrition by employee segment

**Department**

| Department             |   Attrition % |
|:-----------------------|--------------:|
| Sales                  |          20.6 |
| Human Resources        |          19   |
| Research & Development |          13.8 |

![Attrition by department](../visuals/07_attrition_by_department.png)

**Job Role** (sorted highest to lowest risk)

![Attrition by job role](../visuals/08_attrition_by_jobrole.png)

Highest-risk role: **Sales Representative** at 39.8%. Lowest-risk role: **Research Director** at 2.5%.

**Marital Status**

![Attrition by marital status](../visuals/12_attrition_by_maritalstatus.png)

Singles leave at 25.5%, noticeably above married (12.5%) and divorced (10.1%) employees.

**Business Travel**

![Attrition by business travel](../visuals/13_attrition_by_businesstravel.png)

**Age Group**

![Attrition by age group](../visuals/14_attrition_by_agegroup.png)

Youngest band (18-24) shows the highest attrition risk at 39.2%, dropping steadily with age.

## Step 7 — Targeted patterns

**Overtime** — the single strongest lever in the dataset:

![Attrition by overtime](../visuals/09_attrition_by_overtime.png)

**Work-Life Balance** (1=Bad ... 4=Best):

![Attrition by work-life balance](../visuals/10_attrition_by_worklifebalance.png)

Employees rating their work-life balance 'Bad' (1) leave at 31.2%, roughly double the rate of any better-rated group.

**Job Satisfaction** (1=Low ... 4=Very High):

![Attrition by job satisfaction](../visuals/11_attrition_by_jobsatisfaction.png)

**Salary (Monthly Income band)**:

![Attrition by income band](../visuals/15_attrition_by_income_band.png)

Attrition falls almost monotonically as income rises — 28.6% in the lowest band down to 8.9% in the highest.

## Factor importance — what most predicts attrition

A Random Forest classifier (class-balanced, 400 trees, hold-out ROC-AUC = 0.77) was fit purely to rank feature importance — not for production prediction, since 1,470 rows is a small sample for that purpose.

![Feature importance](../visuals/16_feature_importance.png)

Top 10 factors:

1. OverTime: 0.085
2. MonthlyIncome: 0.069
3. Age: 0.063
4. TotalWorkingYears: 0.063
5. JobRole: 0.051
6. YearsAtCompany: 0.050
7. YearsWithCurrManager: 0.046
8. DailyRate: 0.046
9. DistanceFromHome: 0.037
10. StockOptionLevel: 0.037