# граф задач и раписание. оркестратор

from datetime import datetime, timedelta
import os
import sys

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator

PROJECT_ROOT = os.path.expanduser("~/hr_project")
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from funcs.etl_tasks import (
    extract_and_clean_data,
    load_raw_to_clickhouse,
    build_recruitment_mart,
)

default_args = {
    "owner": "hr_analytics",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}

with DAG(
    dag_id="hr_recruitment_etl",
    default_args=default_args,
    description="ETL пайплайн HR-воронки и SLA: CSV -> Python Clean -> ClickHouse Mart",
    schedule="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["hr", "clickhouse", "tableau"],
) as dag:

    t1_clean = PythonOperator(
        task_id="extract_and_clean_ats_csv",
        python_callable=extract_and_clean_data,
    )

    t2_load_raw = PythonOperator(
        task_id="load_to_clickhouse_raw",
        python_callable=load_raw_to_clickhouse,
    )

    t3_build_mart = PythonOperator(
        task_id="build_clickhouse_funnel_mart",
        python_callable=build_recruitment_mart,
    )

    t1_clean >> t2_load_raw >> t3_build_mart
