import os

import psycopg2
import pytest

from src.utils import create_database, create_table_in_DB, load_vacancies_to_db

TEST_DB = "test_utils_db"


@pytest.fixture(scope="session", autouse=True)
def manage_test_db():
    """Фикстура для создания и удаления тестовой БД целиком"""
    create_database(TEST_DB)
    yield
    conn = psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
        database="postgres",
    )
    conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_AUTOCOMMIT)
    with conn.cursor() as cur:
        cur.execute(f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '{TEST_DB}';")
        cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB};")
    conn.close()


def test_create_database():
    """Проверяем, что функция не падает при повторном создании (обработка DuplicateDatabase)"""
    try:
        create_database(TEST_DB)
    except Exception as e:
        pytest.fail(f"create_database подняла исключение: {e}")


def test_create_table_in_db():
    """Проверяем создание таблиц"""
    create_table_in_DB(TEST_DB)

    conn = psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
        database=TEST_DB,
    )
    with conn.cursor() as cur:
        cur.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'vacantion');")
        assert cur.fetchone()[0] is True
    conn.close()


def test_load_vacancies_to_db():
    """Проверяем загрузку данных из JSON"""
    json_path = "data/hh_vacancies.json"
    if not os.path.exists(json_path):
        json_path = "../data/hh_vacancies.json"

    load_vacancies_to_db(json_path, TEST_DB)

    conn = psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
        database=TEST_DB,
    )
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM vacantion;")
        count = cur.fetchone()[0]
        assert count > 0
    conn.close()
