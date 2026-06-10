from decimal import Decimal

import pytest

from src.db_manager import DBManager


@pytest.fixture(scope="module")
def db():
    """1. Сначала создаем подключение к базе"""
    test_db_name = "hh_vacantion"
    db_instance = DBManager(test_db_name)
    yield db_instance
    db_instance.close()


@pytest.fixture(scope="module", autouse=True)
def setup_db(db):
    """2. Затем создаем структуру и данные"""
    with db.conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS employers (
                employer_id INTEGER PRIMARY KEY,
                name TEXT,
                alternate_url TEXT
            );
            CREATE TABLE IF NOT EXISTS vacantion (
                id_vacantion INTEGER PRIMARY KEY,
                name_vacantion TEXT,
                employer_id INTEGER REFERENCES employers(employer_id),
                salary_from INTEGER,
                salary_to INTEGER,
                salary_currency VARCHAR(10),
                alternate_url TEXT
            );
        """)
        cur.execute("INSERT INTO employers (employer_id, name) VALUES (1, 'Test Company') ON CONFLICT DO NOTHING;")
        cur.execute("""
            INSERT INTO vacantion (id_vacantion, name_vacantion, employer_id, salary_from, salary_to,
             salary_currency, alternate_url)
            VALUES (1, 'Python Dev', 1, 100000, 150000, 'RUR', 'http://test.com')
            ON CONFLICT DO NOTHING;
        """)
    db.conn.commit()


def test_get_companies_and_vacancies_count(db):
    """Тест получения количества вакансий компаний"""
    result = db.get_companies_and_vacancies_count()
    assert isinstance(result, list)
    if len(result) > 0:
        assert len(result[0]) == 2


def test_get_all_vacancies(db):
    """Тест получения всех вакансий"""
    result = db.get_all_vacancies()
    assert isinstance(result, list)
    if len(result) > 0:
        assert len(result[0]) == 6


def test_get_avg_salary(db):
    """Тест расчета средней зарплаты"""
    result = db.get_avg_salary()
    assert isinstance(result, (int, float, Decimal))


def test_get_vacancies_with_keyword(db):
    """Тест поиска по ключевому слову"""
    result = db.get_vacancies_with_keyword("python")
    assert isinstance(result, list)


def test_get_vacancies_with_higher_salary(db):
    """Тест получения вакансий с зарплатой выше средней"""
    result = db.get_vacancies_with_higher_salary()
    assert isinstance(result, list)
