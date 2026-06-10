import json
import os

import psycopg2
from dotenv import load_dotenv
from psycopg2 import extensions

load_dotenv()


def create_database(db_name):
    """Создает базу данных"""
    conn = psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
        database="postgres",
    )

    conn.set_isolation_level(extensions.ISOLATION_LEVEL_AUTOCOMMIT)

    cur = conn.cursor()

    try:
        cur.execute(f"CREATE DATABASE {db_name};")
        print(f"База данных '{db_name}' успешно создана!")
    except psycopg2.errors.DuplicateDatabase:
        print(f"База данных '{db_name}' уже существует.")
    finally:
        cur.close()
        conn.close()


def create_table_in_DB(database):
    """Создает таблицы в базе данных"""
    conn = psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
        database=database,
    )
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS employers (
            employer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            alternate_url TEXT,
            trusted BOOLEAN
        );
    """)

    cur.execute("""
            CREATE TABLE IF NOT EXISTS vacantion (
                id_vacantion INTEGER PRIMARY KEY,
                name_vacantion TEXT,
                employer_id INTEGER REFERENCES employers(employer_id),
                area_name TEXT,
                salary_from INTEGER,
                salary_to INTEGER,
                salary_currency VARCHAR(10),
                salary_gross BOOLEAN,
                published_at TIMESTAMP,
                created_at TIMESTAMP,
                archived BOOLEAN,
                requirement TEXT,
                responsibility TEXT,
                alternate_url TEXT,
                experience_id TEXT,
                employment_name TEXT,
                schedule_id TEXT,
                type_name TEXT
            );
        """)

    conn.commit()
    cur.close()
    conn.close()
    print("Таблица 'vacantion' готова!")


def load_vacancies_to_db(json_file, database):
    """Заполняет базу данных из JSON"""
    conn = psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
        database=database,
    )
    cur = conn.cursor()

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        vacancies_list = data.get("items", [])

    for v in vacancies_list:
        emp = v.get("employer", {})

        cur.execute(
            """
               INSERT INTO employers (employer_id, name, alternate_url, trusted)
               VALUES (%s, %s, %s, %s)
               ON CONFLICT (employer_id) DO NOTHING;
           """,
            (emp.get("id"), emp.get("name"), emp.get("alternate_url"), emp.get("trusted")),
        )

        cur.execute(
            """
               INSERT INTO vacantion (
                   id_vacantion, name_vacantion, employer_id, area_name,
                   salary_from, salary_to, salary_currency, salary_gross,
                   published_at, created_at, archived, requirement,
                   responsibility, alternate_url, experience_id,
                   employment_name, schedule_id, type_name
               ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
               ON CONFLICT (id_vacantion) DO NOTHING;
           """,
            (
                v.get("id"),
                v.get("name"),
                emp.get("id"),
                v.get("area", {}).get("name"),
                v.get("salary", {}).get("from") if v.get("salary") else None,
                v.get("salary", {}).get("to") if v.get("salary") else None,
                v.get("salary", {}).get("currency") if v.get("salary") else None,
                v.get("salary", {}).get("gross") if v.get("salary") else None,
                v.get("published_at"),
                v.get("created_at"),
                v.get("archived"),
                v.get("snippet", {}).get("requirement"),
                v.get("snippet", {}).get("responsibility"),
                v.get("alternate_url"),
                v.get("experience", {}).get("id"),
                v.get("employment", {}).get("name"),
                v.get("schedule", {}).get("id"),
                v.get("type", {}).get("name"),
            ),
        )

    conn.commit()
    cur.close()
    conn.close()
    print(f"Успешно загружено {len(vacancies_list)} вакансий.")


if __name__ == "__main__":
    create_database("hh_vacantion")
    create_table_in_DB("hh_vacantion")
    load_vacancies_to_db("../data/hh_vacancies.json", "hh_vacantion")
