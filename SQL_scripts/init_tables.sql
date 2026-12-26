-- DDL: создание БД, raw-таблицы,витрины


CREATE DATABASE IF NOT EXISTS hr_analytics;

-- 1. Сырой очищенный слой (ReplacingMergeTree убирает дубли по event_id, оставляя свежий updated_at)
CREATE TABLE IF NOT EXISTS hr_analytics.ats_events_raw
(
    event_id String,
    candidate_id String,
    vacancy_id String,
    department String,
    role_name String,
    recruiter String,
    source String,
    stage_name String,
    stage_status String,
    reject_reason String,
    salary_offer_rub Nullable(Int64),
    vacancy_open_date Date,
    sla_target_days UInt16,
    event_timestamp DateTime,
    updated_at DateTime
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (vacancy_id, candidate_id, event_id);

-- 2. Итоговая витрина для Tableau (агрегированная воронка и SLA по вакансиям и кандидатам)
CREATE TABLE IF NOT EXISTS hr_analytics.mart_recruitment_funnel
(
    vacancy_id String,
    department String,
    role_name String,
    recruiter String,
    source String,
    vacancy_open_date Date,
    sla_target_days UInt16,
    candidate_id String,
    max_stage String,
    final_status String,
    reject_reason String,
    first_event_dt DateTime,
    last_event_dt DateTime,
    days_in_funnel UInt16,
    is_sla_breached UInt8
)
ENGINE = MergeTree()
ORDER BY (department, recruiter, vacancy_open_date, candidate_id);
