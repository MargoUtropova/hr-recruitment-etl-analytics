# чтение параметров из .env через environs
import os
from environs import Env

env = Env()
env.read_env(os.path.join(os.path.expanduser("~/hr_project"), ".env"))

BASE_DIR = env.str("PROJECT_DIR", default=os.path.expanduser("~/hr_project"))

RAW_CSV_PATH = os.path.join(BASE_DIR, env.str("RAW_CSV_REL_PATH", default="data/raw/ats_events_raw.csv"))
CLEAN_CSV_PATH = os.path.join(BASE_DIR, env.str("CLEAN_CSV_REL_PATH", default="data/ats_events_clean.csv"))
MART_SQL_PATH = os.path.join(BASE_DIR, env.str("MART_SQL_REL_PATH", default="SQL_scripts/build_mart.sql"))

CH_CONFIG = {
    "host": env.str("CH_HOST", default="localhost"),
    "port": env.int("CH_PORT", default=8123),
    "username": env.str("CH_USER", default="default"),
    "password": env.str("CH_PASSWORD", default=""),
    "database": env.str("CH_DATABASE", default="hr_analytics"),
}
