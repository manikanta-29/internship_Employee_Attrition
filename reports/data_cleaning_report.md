# Data Cleaning Report

## Summary
- Rows: 1470 → 1470
- Columns: 35 → 32
- Columns dropped: ['EmployeeCount', 'Over18', 'StandardHours']

## Checks performed
- Duplicate rows found: 0
- Missing values found (any column): 0
- Constant columns detected: ['EmployeeCount', 'Over18', 'StandardHours']
- Dropped constant/non-informative columns: ['EmployeeCount', 'Over18', 'StandardHours']
- 'Age' out-of-expected-range rows (18-65): 0
- 'EnvironmentSatisfaction' out-of-expected-range rows (1-4): 0
- 'JobSatisfaction' out-of-expected-range rows (1-4): 0
- 'WorkLifeBalance' out-of-expected-range rows (1-4): 0
- Rows before cleaning: 1470 | Rows after cleaning: 1470

## Data quality verdict
This dataset (IBM's synthetic Watson Analytics HR sample) arrives clean: no missing values and no duplicate rows. The only real 'cleaning' needed is structural — removing the three constant columns (`EmployeeCount`, `Over18`, `StandardHours`) that carry zero information, and excluding `EmployeeNumber` as an identifier rather than a feature. All numeric fields fall inside their documented ranges.