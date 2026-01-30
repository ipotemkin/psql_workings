"""
Скрипт для работы с пользователями и заказами.
Создает таблицы, добавляет данные и выполняет агрегирующий запрос.
"""
import os
import psycopg2
from dotenv import load_dotenv
from postgres_driver import PostgresDriver

# Загрузка переменных окружения из .env файла
load_dotenv()


def main():
    """Основная функция скрипта."""
    driver = PostgresDriver()
    
    try:
        # Подключение к базе данных
        driver.connect()
        
        # 1. Создание таблиц
        print("=== Создание таблиц ===")
        driver.execute_query("""
            CREATE TABLE IF NOT EXISTS users (
                id   SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                age  INT CHECK (age >= 0)
            )
        """)
        print("Таблица users создана")
        
        driver.execute_query("""
            CREATE TABLE IF NOT EXISTS orders (
                id         SERIAL PRIMARY KEY,
                user_id    INT NOT NULL REFERENCES users(id) 
                           ON DELETE CASCADE,
                amount     NUMERIC(10,2) NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        print("Таблица orders создана\n")
        
        # 2. Добавление пользователей и заказов с использованием
        #    транзакций и параметризованных запросов
        print("=== Добавление данных ===")
        
        with driver.get_connection() as conn:
            try:
                with conn.cursor() as cur:
                    # Добавление 3 пользователей
                    users_data = [
                        ('Иван Иванов', 30),
                        ('Мария Петрова', 25),
                        ('Петр Сидоров', 35)
                    ]
                    
                    user_ids = []
                    for name, age in users_data:
                        cur.execute(
                            "INSERT INTO users (name, age) VALUES (%s, %s) "
                            "RETURNING id",
                            (name, age)
                        )
                        user_id = cur.fetchone()[0]
                        user_ids.append(user_id)
                        print(f"Добавлен пользователь: {name} (id={user_id})")
                    
                    # Добавление 2 заказов у разных пользователей
                    orders_data = [
                        (user_ids[0], 1250.00),  # Заказ для первого
                        (user_ids[1], 850.50)    # Заказ для второго
                    ]
                    
                    for user_id, amount in orders_data:
                        cur.execute(
                            "INSERT INTO orders (user_id, amount) "
                            "VALUES (%s, %s) RETURNING id",
                            (user_id, amount)
                        )
                        order_id = cur.fetchone()[0]
                        print(
                            f"Добавлен заказ: user_id={user_id}, "
                            f"amount={amount} (id={order_id})"
                        )
                    
                    # Подтверждение транзакции
                    conn.commit()
                    print("Транзакция успешно завершена\n")
                    
            except psycopg2.Error as e:
                # Откат транзакции при ошибке
                conn.rollback()
                raise e
        
        # 3. Агрегирующий запрос: сумма заказов по каждому пользователю
        print("=== Агрегирующий запрос ===")
        query = """
            SELECT 
                u.name,
                COALESCE(SUM(o.amount), 0) as total_amount
            FROM users u
            LEFT JOIN orders o ON u.id = o.user_id
            GROUP BY u.id, u.name
            ORDER BY total_amount DESC
        """
        
        results = driver.execute_query(query, fetch=True)
        
        # 4. Вывод результата в читабельном виде
        print("\n=== Сумма заказов по пользователям ===")
        if results:
            for row in results:
                name = row['name']
                total = float(row['total_amount'])
                print(f"{name} — {total:.2f}")
        else:
            print("Нет данных")
        
    except psycopg2.Error as e:
        print(f"\nОшибка PostgreSQL: {e}")
        print(f"Код ошибки: {e.pgcode}")
        print(f"Сообщение: {e.pgerror}")
    except Exception as e:
        print(f"\nНеожиданная ошибка: {e}")
    finally:
        # 5. Удаление таблиц и закрытие соединения
        print("\n=== Удаление таблиц ===")
        try:
            # Удаляем сначала orders, потом users (из-за внешнего ключа)
            driver.execute_query("DROP TABLE IF EXISTS orders CASCADE")
            print("Таблица orders удалена")
            driver.execute_query("DROP TABLE IF EXISTS users CASCADE")
            print("Таблица users удалена")
        except Exception as e:
            print(f"Ошибка при удалении таблиц: {e}")
        
        print("\n=== Закрытие соединения ===")
        driver.close()
        print("Соединение закрыто")


if __name__ == '__main__':
    main()
