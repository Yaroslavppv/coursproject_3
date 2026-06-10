import os
from abc import ABC, abstractmethod

import psycopg2
from dotenv import load_dotenv

load_dotenv()


class BaseDBManager(ABC):

    @abstractmethod
    def __init__(self):
        pass

    @abstractmethod
    def get_companies_and_vacancies_count(self):
        pass

    @abstractmethod
    def get_all_vacancies(self):
        pass

    @abstractmethod
    def get_avg_salary(self):
        pass

    @abstractmethod
    def get_vacancies_with_higher_salary(self):
        pass

    @abstractmethod
    def get_vacancies_with_keyword(self, keyword):
        pass


class DBManager(BaseDBManager):
    def __init__(self, db_name):
        self.conn = psycopg2.connect(
            host=os.getenv("DATABASE_HOST"),
            user=os.getenv("DATABASE_USER"),
            password=os.getenv("DATABASE_PASSWORD"),
            database=db_name,
        )

        self.conn.set_client_encoding("UTF8")

    def get_companies_and_vacancies_count(self):
        """
        Получает список всех компаний и количество вакансий у каждой компании.
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT employers.name, COUNT(vacantion.id_vacantion)
                FROM employers
                LEFT JOIN vacantion USING(employer_id)
                GROUP BY employers.name
                ORDER BY COUNT DESC;
            """)
            return cur.fetchall()

    def get_all_vacancies(self):
        """
        Получает список всех вакансий с указанием названия компании,
        названия вакансии, зарплаты и ссылки на вакансию.
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT employers.name,
                       vacantion.name_vacantion,
                       vacantion.salary_from,
                       vacantion.salary_to,
                       vacantion.salary_currency,
                       vacantion.alternate_url
                FROM vacantion
                JOIN employers USING(employer_id);
            """)
            return cur.fetchall()

    def get_avg_salary(self):
        """Получает среднюю зарплату по вакансиям."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT ROUND(AVG(salary_from))
                FROM vacantion
                WHERE salary_from IS NOT NULL;
            """)
            result = cur.fetchone()
            return result[0] if result else 0

    def get_vacancies_with_higher_salary(self):
        """Получает список всех вакансий, у которых зарплата выше средней."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT employers.name,
                       vacantion.name_vacantion,
                       vacantion.salary_from,
                       vacantion.alternate_url
                FROM vacantion
                JOIN employers USING(employer_id)
                WHERE vacantion.salary_from > (SELECT AVG(salary_from) FROM vacantion)
                ORDER BY vacantion.salary_from DESC;
            """)
            return cur.fetchall()

    def get_vacancies_with_keyword(self, keyword):
        """
        Получает список всех вакансий, в названии которых содержатся
        переданные в метод слова.
        """
        with self.conn.cursor() as cur:
            query = """
                SELECT employers.name, name_vacantion, salary_from, vacantion.alternate_url
                FROM vacantion
                JOIN employers USING(employer_id)
                WHERE name_vacantion ILIKE %s;
            """
            cur.execute(query, (f"%{keyword}%",))
            return cur.fetchall()

    def close(self):
        if self.conn:
            self.conn.close()
