from src.db_manager import DBManager
from src.utils import create_database, create_table_in_DB, load_vacancies_to_db


def user_interaction():
    db = DBManager("hh_vacantion")

    while True:
        print("\n--- Меню управления вакансиями ---")
        print("1. Список всех компаний и количество вакансий")
        print("2. Список всех вакансий")
        print("3. Средняя зарплата по вакансиям")
        print("4. Вакансии с зарплатой выше средней")
        print("5. Поиск вакансий по ключевому слову")
        print("0. Выход")

        choice = input("\nВыберите действие (введите цифру): ")

        if choice == "1":
            companies = db.get_companies_and_vacancies_count()
            print("\nРезультат:")
            for company, count in companies:
                print(f"Компания: {company} | Количество вакансий: {count}")

        elif choice == "2":
            vacancies = db.get_all_vacancies()
            print("\nВсе вакансии:")
            for company, title, s_from, s_to, curr, url in vacancies:
                print(f"{company}: {title} (Зарплата: {s_from}-{s_to} {curr}) | Ссылка: {url}")

        elif choice == "3":
            avg_salary = db.get_avg_salary()
            print(f"\nСредняя зарплата по всем вакансиям: {avg_salary} руб.")

        elif choice == "4":
            high_vacs = db.get_vacancies_with_higher_salary()
            print("\nВакансии с оплатой выше среднего:")
            for company, title, salary, url in high_vacs:
                print(f"{company}: {title} (Зарплата: {salary}) | Ссылка: {url}")

        elif choice == "5":
            keyword = input("Введите слово для поиска (например, python): ")
            word_vacs = db.get_vacancies_with_keyword(keyword)
            print(f"\nРезультаты поиска по слову '{keyword}':")
            for company, title, salary, url in word_vacs:
                print(f"{company}: {title} (Зарплата: {salary}) | Ссылка: {url}")

        elif choice == "0":
            print("Завершение работы.")
            db.close()
            break
        else:
            print("Ошибка: введите цифру из предложенного списка.")


if __name__ == "__main__":
    create_database("hh_vacantion")
    create_table_in_DB("hh_vacantion")
    load_vacancies_to_db("data/hh_vacancies.json", "hh_vacantion")
    user_interaction()
