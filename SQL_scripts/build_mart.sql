--  DML: Расчет витрины воронки и SLA

TRUNCATE TABLE hr_analytics.mart_recruitment_funnel;

INSERT INTO hr_analytics.mart_recruitment_funnel
WITH deduplicated_events AS (
    SELECT *
    FROM hr_analytics.ats_events_raw FINAL
),
ranked_events AS (
    SELECT
        *,
        row_number() OVER (
            PARTITION BY vacancy_id, candidate_id
            ORDER BY event_timestamp DESC, updated_at DESC
        ) AS rn,
        min(event_timestamp) OVER (PARTITION BY vacancy_id, candidate_id) AS first_event_dt,
        max(event_timestamp) OVER (PARTITION BY vacancy_id, candidate_id) AS last_event_dt
    FROM deduplicated_events
)
SELECT
    vacancy_id,
    department,
    role_name,
    recruiter,
    source,
    vacancy_open_date,
    sla_target_days,
    candidate_id,
    stage_name AS max_stage,
    stage_status AS final_status,
    reject_reason,
    first_event_dt,
    last_event_dt,
    toUInt16(dateDiff('day', toDateTime(vacancy_open_date), last_event_dt)) AS days_in_funnel,
    toUInt8(
        if(
            stage_status = 'Нанят'
            AND dateDiff('day', toDateTime(vacancy_open_date), last_event_dt) > sla_target_days,
            1,
            0
        )
    ) AS is_sla_breached
FROM ranked_events
WHERE rn = 1;
