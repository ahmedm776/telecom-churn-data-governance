"""Cohort logic for the churn dashboard (pure functions, no Dash imports).

Why this exists: the original dashboard's only filter was the churn outcome itself,
so the "Churn rate (filtered)" card was 0% or 100% whenever Active or Churned was
selected - circular. Cohorts here are defined by customer ATTRIBUTES only (income
group, credit rating, tenure band). The churn-status filter then only narrows what
is displayed; the cohort churn rate is always computed on the cohort before it.
"""
import math

import pandas as pd

TENURE_BANDS = [("6-12 months", 0, 12), ("13-24 months", 13, 24), ("25+ months", 25, 10_000)]
TENURE_LABELS = [b[0] for b in TENURE_BANDS]


def tenure_band(months):
    for label, lo, hi in TENURE_BANDS:
        if lo <= months <= hi:
            return label
    return None


def wilson_interval(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def select_cohort(df, income=None, credit=None, tenure=None):
    """Rows matching the attribute filters. None / 'ALL' means no restriction."""
    out = df
    if income not in (None, "ALL"):
        out = out[out["IncomeGroup"] == int(income)]
    if credit not in (None, "ALL"):
        out = out[out["CreditRating"] == int(credit)]
    if tenure not in (None, "ALL"):
        if tenure not in TENURE_LABELS:
            raise ValueError(f"unknown tenure band: {tenure}")
        out = out[out["MonthsInService"].map(tenure_band) == tenure]
    return out


def apply_churn_status(cohort, status):
    """Display filter on the outcome (ALL / 0 / 1). Never used for the cohort rate."""
    if status in (None, "ALL"):
        return cohort
    return cohort[cohort["Churn"] == int(status)]


def cohort_summary(df, cohort):
    """Cohort churn rate vs the whole validated set, with a descriptive 95% Wilson interval."""
    n = len(cohort); k = int(cohort["Churn"].sum()) if n else 0
    overall = float(df["Churn"].mean())
    lo, hi = wilson_interval(k, n)
    return {"n": n, "churned": k,
            "rate": (k / n) if n else None, "ci_low": lo if n else None, "ci_high": hi if n else None,
            "overall_rate": overall, "diff_pp": ((k / n - overall) * 100) if n else None}


def format_summary(s):
    if s["n"] == 0:
        return "No customers in this cohort.", "-"
    note = (f"{s['rate'] * 100:.2f}% of {s['n']:,} cohort customers churned "
            f"(95% interval {s['ci_low'] * 100:.1f}-{s['ci_high'] * 100:.1f}%, descriptive for this sample); "
            f"overall {s['overall_rate'] * 100:.2f}%, difference {s['diff_pp']:+.1f} percentage points.")
    if s["n"] < 100:
        note += " Small cohort: wide interval."
    return note, f"{s['rate'] * 100:.2f}%"
