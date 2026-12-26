# функции очистки данных (Pandas) и загрузки в БД

import pandas as pd
import clickhouse_connect
from config.settings import RAW_CSV_PATH, CLEAN_CSV_PATH, MART_SQL_PATH, CH_CONFIG


def extract_and_clean_data():
    """Читает сырую выгрузку ATS, исправляет форматы дат, регистр и пробелы."""
    df = pd.read_csv(RAW_CSV_PATH, dtype=str)

    text_cols = [
        "event_id", "candidate_id", "vacancy_id", "department",
        "role_name", "recruiter", "source", "stage_name",
        "stage_status", "reject_reason"
    ]
    for col in text_cols:
        df[col] = df[col].fillna("").str.strip()

    source_map = {
        "hh.ru": "hh.ru",
        "linkedin": "LinkedIn",
        "telegram-каналы": "Telegram-каналы",
        "реферальная программа": "Реферальная программа",
        "карьерный сайт": "Карьерный сайт",
        "хабр карьера": "Хабр Карьера",
    }
    df["source"] = df["source"].str.lower().map(source_map).fillna(df["source"])

    df["event_timestamp"] = pd.to_datetime(
        df["event_timestamp"], format="mixed", dayfirst=True
    )
    df["updated_at"] = pd.to_datetime(df["updated_at"])
    df["vacancy_open_date"] = pd.to_datetime(df["vacancy_open_date"]).dt.date

    df["sla_target_days"] = df["sla_target_days"].astype(int)
    df["salary_offer_rub"] = pd.to_numeric(df["salary_offer_rub"], errors="coerce")

    df = df.dropna(subset=["event_id", "candidate_id", "vacancy_id", "event_timestamp"])

    df.to_csv(CLEAN_CSV_PATH, index=False)
    print(f"Очищено и подготовлено {len(df)} строк.")


def load_raw_to_clickhouse():
    """Загружает очищенные события в таблицу ReplacingMergeTree в ClickHouse."""
    df = pd.read_csv(CLEAN_CSV_PATH)
    df["vacancy_open_date"] = pd.to_datetime(df["vacancy_open_date"]).dt.date
    df["event_timestamp"] = pd.to_datetime(df["event_timestamp"])
    df["updated_at"] = pd.to_datetime(df["updated_at"])
    df["reject_reason"] = df["reject_reason"].fillna("")
    df["salary_offer_rub"] = df["salary_offer_rub"].where(pd.notnull(df["salary_offer_rub"]), None)

    client = clickhouse_connect.get_client(**CH_CONFIG)
    client.insert_df("ats_events_raw", df)
    print(f"Загружено {len(df)} строк в hr_analytics.ats_events_raw.")


def build_recruitment_mart():
    """Пересчитывает витрину и выполняет автоматическую проверку согласованности данных."""
    with open(MART_SQL_PATH, "r", encoding="utf-8") as f:
        sql_script = f.read()

    client = clickhouse_connect.get_client(**CH_CONFIG)
    for statement in sql_script.split(";"):
        if statement.strip():
            client.command(statement)

    # Data Quality Check: сверяем уникальные пары (вакансия + кандидат) в сыром слое и витрине
    raw_pairs = client.command(
        "SELECT count(DISTINCT (vacancy_id, candidate_id)) FROM hr_analytics.ats_events_raw FINAL"
    )
    mart_rows = client.command("SELECT count() FROM hr_analytics.mart_recruitment_funnel")

    if raw_pairs != mart_rows:
        raise ValueError(f"Ошибка сверки витрины: в raw {raw_pairs} кандидатов, в витрине {mart_rows}")

    print(f"Проверка пройдена! Витрина mart_recruitment_funnel готова ({mart_rows} уникальных кандидатов).")
