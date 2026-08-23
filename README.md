# Employee Attrition Analysis

Full solution to the Employee Attrition Analysis brief — all 11 guideline steps, all 4
deliverables (Data Cleaning Report, EDA Report, Dashboard, Business Insights), built on
IBM's Watson Analytics HR Employee Attrition sample dataset (1,470 employees, 35 raw
columns, 16.12% attrition rate).

## Quick start

```bash
pip install -r requirements.txt
cd src
python data_cleaning.py          # Steps 1-3: data dictionary, cleaning, column typing
python eda.py                    # Step 4: EDA charts + numeric/categorical summaries
python kpis.py                   # Step 5: HR KPIs
python segment_pattern_analysis.py   # Steps 6-7: segments, patterns, factor importance
python build_dashboard.py        # Step 9: interactive dashboard
```

Run in this order — each script after `data_cleaning.py` reads
`data/cleaned_attrition_data.csv`, and `build_dashboard.py` reads the JSON both
`kpis.py` and `segment_pattern_analysis.py` produce. Then open **`dashboard.html`**
directly in any browser (no server needed — it's fully self-contained, works offline).

## Project structure

```
├── requirements.txt
├── dashboard.html                    <- Step 9 deliverable (open this)
├── data/
│   ├── WA_Fn-UseC_-HR-Employee-Attrition.csv   (raw)
│   └── cleaned_attrition_data.csv              (output of data_cleaning.py)
├── src/
│   ├── utils.py                      shared constants/helpers
│   ├── data_cleaning.py              Steps 1-3
│   ├── eda.py                        Step 4
│   ├── kpis.py                       Step 5
│   ├── segment_pattern_analysis.py   Steps 6-7 + factor importance model
│   └── build_dashboard.py            Step 9
├── visuals/                          16 chart PNGs (Step 8), numbered in build order
└── reports/
    ├── data_dictionary.md            Step 1 deliverable
    ├── data_cleaning_report.md       Data Cleaning Report deliverable
    ├── eda_report.md                 EDA Report deliverable (Step 4)
    ├── kpi_summary.md / .json        Step 5
    ├── segment_and_pattern_report.md Steps 6-7, Step 10 insights
    ├── numeric_summary.csv           describe() table
    ├── factor_importance.json        feeds the dashboard's factors panel
    └── tableau_powerbi_guide.md      rebuild the dashboard natively (Step 9 alt.)
```

## Headline numbers

| | |
|---|---|
| Headcount | 1,470 |
| Attrition rate | **16.12%** (237 left) |
| Strongest single factor | **Overtime** — 30.5% attrition vs 10.4% without |
| Highest-risk role | Sales Representative — 39.8% |
| Income gap, left vs stayed | −29.9% |
| Model check (not for production, for ranking factors) | Random Forest, hold-out ROC-AUC **0.777** |

## Step 10 — key insights

1. **Overtime dominates every other factor.** Employees working overtime leave at 3x the
   rate of those who don't (30.5% vs 10.4%) — the single strongest lever in the data.
2. **Early tenure is the danger zone.** Employees with ≤1 year at the company leave at
   34.9%, more than double the company average.
3. **Compensation and leaving are linked, not just correlated with seniority.** Leavers
   earn 29.9% less on average than stayers, even after accounting for the fact that
   younger/junior employees naturally earn less.
4. **Job role risk varies enormously** — from 39.8% (Sales Representative) down to 2.5%
   (Research Director) — attrition is not a uniform company-wide problem, it's
   concentrated in specific roles.
5. **Satisfaction and work-life balance move the needle but don't dominate** — they rank
   below overtime, income, and age in the factor-importance model, but the gap between
   "Bad" and "Best" work-life balance is still roughly 2x in attrition rate.

## Step 11 — business recommendations

1. **Audit overtime load in Sales and Laboratory Technician roles first** — these combine
   high overtime exposure with the highest baseline attrition risk; capping or
   compensating overtime here likely has the highest ROI of any single intervention.
2. **Build a structured 90-day and 1-year check-in for new hires** — the 34.9% early-tenure
   attrition rate suggests onboarding/early-engagement gaps, not just a market-rate issue.
3. **Review pay bands for Sales Representatives and Laboratory Technicians specifically**,
   rather than an across-the-board raise — attrition is concentrated in a few roles, so
   compensation fixes should be too.
4. **Treat "Single" marital status and "Travel_Frequently" as watch flags, not causes** —
   they correlate with attrition (25.5% and 24.9% respectively) but likely proxy for
   life-stage and role demands already captured by age/role/overtime; don't build policy
   directly around marital status.
5. **Re-run the Random Forest quarterly** as new attrition data accumulates
   (`src/segment_pattern_analysis.py`) — factor rankings can shift as the workforce and
   any interventions from #1-3 take effect; treat this as a monitoring tool, not a
   one-time analysis.

## Notes on methodology

- This is IBM's synthetic sample dataset, not a live company export — it arrives clean
  (no missing values, no duplicates), so "cleaning" here means removing 3 constant
  columns and correctly typing ordinal-vs-continuous fields, not fixing broken records.
- The Random Forest (`segment_pattern_analysis.py`) is fit to **rank** factors, not to
  predict attrition in production — 1,470 rows is a small sample for that, and the
  precision/recall on the minority "Left" class (0.57 / 0.20) reflects that honestly
  rather than overselling the model.
- `dashboard.html` draws its charts with plain SVG rather than a CDN-loaded charting
  library, so it renders correctly offline and in locked-down network environments —
  see the comment at the top of `src/build_dashboard.py` for why.
