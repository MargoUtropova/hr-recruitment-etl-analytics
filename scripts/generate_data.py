# Генератор "грязных", сырых данных из ATS

import csv
import os
import random
from datetime import datetime, timedelta

random.seed(42)

os.makedirs("data/raw", exist_ok=True)

RECRUITERS = ["Анна Смирнова", "Иван Петров", "Елена Соколова", "Дмитрий Волков", "Мария Морозова"]
DEPARTMENTS = ["IT / Разработка", "Продукт и Аналитика", "Продажи B2B", "Маркетинг", "HR и Бэк-офис"]
ROLES = {
    "IT / Разработка": ["Backend Python Developer", "Data Engineer", "Frontend React Developer", "QA Automation"],
    "Продукт и Аналитика": ["Product Analyst", "Product Manager", "Data Scientist", "BI Analyst"],
    "Продажи B2B": ["Account Executive", "Sales Manager", "Key Account Manager"],
    "Маркетинг": ["Performance Marketer", "SMM Manager", "Product Marketing Manager"],
    "HR и Бэк-офис": ["HR Operations Analyst", "IT Recruiter", "Financial Controller"]
}
SOURCES = ["hh.ru", "LinkedIn", "Telegram-каналы", "Реферальная программа", "Карьерный сайт", "Хабр Карьера"]
STAGES = ["Новый отклик", "Скрининг рекрутера", "Техническое интервью", "Финал с нанимающим", "Оффер", "Выход на работу"]
REJECT_REASONS = [
    "Не прошел техническое интервью",
    "Отказ кандидата: зарплата ниже ожиданий",
    "Отказ кандидата: принял контр-оффер",
    "Не подходит по опыту / стеку",
    "Пропал со связи (Ghosting)",
    "Вакансия заморожена"
]


def format_dirty_date(dt):
    fmt = random.choice(["%Y-%m-%d %H:%M:%S", "%d.%m.%Y %H:%M", "%Y/%m/%d", "%d-%m-%Y %H:%M:%S"])
    return dt.strftime(fmt)


def generate_hr_events(n_vacancies=120, n_candidates=1100):
    start_base = datetime(2026, 1, 10)
    vacancies = []

    for v_id in range(1, n_vacancies + 1):
        dept = random.choice(DEPARTMENTS)
        role = random.choice(ROLES[dept])
        recruiter = random.choice(RECRUITERS)
        open_date = start_base + timedelta(days=random.randint(0, 280))
        sla_days = 45 if dept in ["IT / Разработка", "Продукт и Аналитика"] else 30
        vacancies.append({
            "vacancy_id": f"VAC-{v_id:04d}",
            "department": dept,
            "role_name": role,
            "recruiter": recruiter,
            "open_date": open_date,
            "sla_target_days": sla_days
        })

    events = []
    event_counter = 1

    for c_id in range(1, n_candidates + 1):
        vac = random.choice(vacancies)
        cand_id = f"CAND-{c_id:05d}"
        source = random.choices(SOURCES, weights=[35, 15, 20, 12, 10, 8])[0]

        # Имитация "грязи": случайный регистр и лишние пробелы
        if random.random() < 0.08:
            dirty_source = f" {source.upper()} "
        elif random.random() < 0.10:
            dirty_source = source.lower()
        else:
            dirty_source = source

        dirty_recruiter = f"  {vac['recruiter']} " if random.random() < 0.07 else vac["recruiter"]

        current_dt = vac["open_date"] + timedelta(days=random.randint(1, 7), hours=random.randint(9, 18))
        max_stage_idx = random.choices([0, 1, 2, 3, 4, 5], weights=[25, 25, 20, 14, 9, 7])[0]

        for s_idx in range(max_stage_idx + 1):
            stage = STAGES[s_idx]
            is_last = (s_idx == max_stage_idx)

            if is_last and s_idx < 5:
                status = "Отказ" if random.random() < 0.85 else "В работе"
                reject_reason = random.choices(REJECT_REASONS,weights=[34, 28, 16, 11, 7, 4])[0] if status == "Отказ" else ""
            elif s_idx == 5:
                status = "Нанят"
                reject_reason = ""
            else:
                status = "Пройден"
                reject_reason = ""

            salary_offer = random.choice(["150000", "220000", "300000", "380000", ""]) if s_idx >= 4 else ""
            updated_dt = current_dt + timedelta(minutes=random.randint(5, 120))

            events.append({
                "event_id": f"EVT-{event_counter:06d}",
                "candidate_id": cand_id,
                "vacancy_id": vac["vacancy_id"],
                "department": vac["department"],
                "role_name": vac["role_name"],
                "recruiter": dirty_recruiter,
                "source": dirty_source,
                "stage_name": stage,
                "stage_status": status,
                "reject_reason": reject_reason,
                "salary_offer_rub": salary_offer,
                "vacancy_open_date": vac["open_date"].strftime("%Y-%m-%d"),
                "sla_target_days": vac["sla_target_days"],
                "event_timestamp": format_dirty_date(current_dt),
                "updated_at": updated_dt.strftime("%Y-%m-%d %H:%M:%S")
            })
            event_counter += 1
            current_dt += timedelta(days=random.randint(1, 5), hours=random.randint(1, 6))

    # Искусственно добавляем 4% дублей с более поздним updated_at
    n_dups = int(len(events) * 0.04)
    duplicates = []
    for row in random.sample(events, n_dups):
        dup = row.copy()
        orig_upd = datetime.strptime(dup["updated_at"], "%Y-%m-%d %H:%M:%S")
        dup["updated_at"] = (orig_upd + timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")
        if random.random() < 0.5:
            dup["stage_status"] = "Пройден"
        duplicates.append(dup)

    all_events = events + duplicates
    random.shuffle(all_events)

    output_path = "data/raw/ats_events_raw.csv"
    fieldnames = list(all_events[0].keys())

    with open(output_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_events)

    print(f"Готово! Сгенерировано {len(all_events)} строк (включая {n_dups} дублей).")
    print(f"Файл сохранен: {output_path}")


if __name__ == "__main__":
    generate_hr_events()
