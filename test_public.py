import pandas as pd
import cohort as C

def test_demo():
 d=pd.read_csv('synthetic_demo.csv'); assert len(d)==90
 assert d.CustomerID.is_unique

def test_non_circular_rate():
 d=pd.read_csv('synthetic_demo.csv'); co=C.select_cohort(d,credit=0)
 s=C.cohort_summary(d,co)
 assert 0<s['rate']<1
 assert C.apply_churn_status(co,1).Churn.mean()==1
 assert C.cohort_summary(d,co)==s

def test_partition():
 d=pd.read_csv('synthetic_demo.csv')
 assert sum(len(C.select_cohort(d,tenure=t)) for t in C.TENURE_LABELS)==len(d)

def test_app():
 import app_dark_kpi as A
 assert A.app.server.test_client().get('/').status_code==200
 assert A.app.server.test_client().get('/_dash-layout').status_code==200
