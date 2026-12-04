# Telecom Churn Data Governance and Cohort Dashboard

By Ahmed Khalifa. Data profiling, cleaning, schema validation with quarantine,
and a Dash dashboard for non-circular cohort churn analysis. Original implementation
by Ahmed; later portfolio fixes, cohort logic and checks used AI-assistant help.

## Public demo

The default dashboard runs on **90 invented synthetic rows**. No real customer
records, validated private subset or rejected customer rows are redistributed.

```bash
pip install -r requirements-dashboard.txt
python app_dark_kpi.py
# http://127.0.0.1:8050
python -m pytest test_public.py -q
```

Use `CHURN_DATA_PATH=/path/to/authorized_validated.csv` for your own compatible
validated data. The public demo has not passed the original data schema and is
labeled synthetic, never presented as real validation evidence.

## Governance pipeline

`governance_pipeline.ipynb` is source-only, with no raw rows or saved outputs.
Run it in Colab to fetch `jpacse/datasets-for-churn-telecom` through Kagglehub,
subject to the source dataset's terms:
https://www.kaggle.com/datasets/jpacse/datasets-for-churn-telecom
It samples 15,000 rows from cell2celltrain.csv, imputes missing values, caps IQR
extremes and label-encodes categories before applying a Pandera schema. Value-failing
rows are quarantined, not clipped merely to pass validation. These cleaning choices
are methodological assumptions, not proof the remaining values are correct.

Historical private evaluation: 15,000 sampled -> 14,973 validated + 27 quarantined.
This is historical evidence on that input, not a new run or metric for the synthetic
demo. The original output CSVs remain private.

## Cohort logic and limits

Income, credit rating and tenure define a cohort. Churn-status filtering changes
visible rows but does not redefine the cohort churn rate. Wilson intervals are
descriptive, not population-valid guarantees. Two income/credit charts intentionally
show the whole loaded dataset and are labeled separately. This is not a predictive
churn model or a causal claim. Public tests cover synthetic logic and endpoints;
they do not claim a fresh full notebook execution.
