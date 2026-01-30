"""
Пример использования PostgresDriver для выполнения CRUD операций.
"""
import os
from dotenv import load_dotenv
from postgres_driver import PostgresDriver

# Загрузка переменных окружения из .env файла
load_dotenv()


def main():
    # Инициализация драйвера
    # Параметры можно передать явно или использовать переменные окружения
    driver = PostgresDriver()
    
    try:
        # Подключение к базе данных
        driver.connect()
        
        # Пример: Создание таблицы (если еще не существует)
        driver.execute_query("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                age INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # CREATE - Создание записи
        print("=== CREATE ===")
        new_user = driver.create(
            table='users',
            data={
                'name': 'Иван Иванов',
                'email': 'ivan@example.com',
                'age': 30
            },
            returning='*'
        )
        print(f"Создан пользователь: {new_user}")
        
        # CREATE - Создание еще одной записи
        new_user2 = driver.create(
            table='users',
            data={
                'name': 'Мария Петрова',
                'email': 'maria@example.com',
                'age': 25
            },
            returning='*'
        )
        print(f"Создан пользователь: {new_user2}")
        
        # READ - Чтение всех записей
        print("\n=== READ (все записи) ===")
        all_users = driver.read(table='users')
        for user in all_users:
            print(user)
        
        # READ - Чтение с фильтром
        print("\n=== READ (с фильтром) ===")
        user = driver.read_one(
            table='users',
            filters={'email': 'ivan@example.com'}
        )
        print(f"Найден пользователь: {user}")
        
        # READ - Чтение с ограничениями
        print("\n=== READ (с limit и order_by) ===")
        users = driver.read(
            table='users',
            limit=1,
            order_by='age DESC'
        )
        print(f"Самый старший пользователь: {users[0] if users else None}")
        
        # UPDATE - Обновление записи
        print("\n=== UPDATE ===")
        updated = driver.update(
            table='users',
            data={'age': 31},
            filters={'email': 'ivan@example.com'},
            returning='*'
        )
        print(f"Обновлен пользователь: {updated[0] if updated else None}")
        
        # COUNT - Подсчет записей
        print("\n=== COUNT ===")
        total = driver.count(table='users')
        print(f"Всего пользователей: {total}")
        
        adults = driver.count(
            table='users',
            filters={'age': 30}  # Пример фильтра
        )
        print(f"Пользователей с возрастом 30: {adults}")
        
        # DELETE - Удаление записи
        print("\n=== DELETE ===")
        deleted = driver.delete(
            table='users',
            filters={'email': 'maria@example.com'},
            returning='*'
        )
        print(f"Удален пользователь: {deleted[0] if deleted else None}")
        
        # Проверка после удаления
        remaining = driver.read(table='users')
        print(f"\nОставшиеся пользователи: {len(remaining)}")
        
    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        # Закрытие соединений
        driver.close()


if __name__ == '__main__':
    main()
