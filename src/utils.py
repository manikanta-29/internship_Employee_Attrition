"""
Shared paths, constants, and small helpers used across the pipeline scripts.
"""

import os
import matplotlib
matplotlib.use("Agg")  # no display in this environment
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
VISUALS_DIR = os.path.join(BASE_DIR, "visuals")

CLEAN_PATH = os.path.join(DATA_DIR, "cleaned_attrition_data.csv")

# Consistent color coding for the target variable across every chart
ATTRITION_PALETTE = {"No": "#4C72B0", "Yes": "#C44E52"}

ORDINAL_COLUMNS = [
    "Education", "EnvironmentSatisfaction", "JobInvolvement", "JobLevel",
    "JobSatisfaction", "PerformanceRating", "RelationshipSatisfaction",
    "StockOptionLevel", "WorkLifeBalance",
]

sns.set_theme(style="whitegrid", font_scale=0.95)


def load_clean_data() -> pd.DataFrame:
    if not os.path.exists(CLEAN_PATH):
        raise FileNotFoundError(
            f"{CLEAN_PATH} not found — run src/data_cleaning.py first."
        )
    return pd.read_csv(CLEAN_PATH)


def savefig(fig, filename: str):
    """Save a figure into visuals/ with consistent settings and close it."""
    path = os.path.join(VISUALS_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  chart -> {path}")
    return path


def attrition_rate_by(df: pd.DataFrame, col: str) -> pd.Series:
    """% attrition (Yes) within each value of `col`, sorted descending."""
    rate = (
        pd.crosstab(df[col], df["Attrition"], normalize="index")["Yes"] * 100
    ).round(1).sort_values(ascending=False)
    return rate
