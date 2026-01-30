# PostgresDriver

Синхронный драйвер для работы с PostgreSQL на основе psycopg2. 
Предоставляет удобный интерфейс для выполнения CRUD операций с 
использованием connection pooling.

## Возможности

- ✅ Подключение к PostgreSQL с использованием connection pooling
- ✅ CRUD операции (Create, Read, Update, Delete)
- ✅ Поддержка транзакций
- ✅ Выполнение произвольных SQL запросов
- ✅ Автоматическая загрузка параметров из переменных окружения
- ✅ Защита от SQL-инъекций через параметризованные запросы
- ✅ Поддержка контекстного менеджера
- ✅ Возврат результатов в виде словарей

## Требования

- Python 3.7+
- PostgreSQL 9.6+
- psycopg2-binary

## Установка

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=postgres
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
```

### 3. Запуск PostgreSQL через Docker

```bash
# Запуск контейнера
make up

# Проверка статуса
make ps

# Просмотр логов
make logs
```

## Запуск проекта

### Полный цикл запуска

1. **Запуск PostgreSQL контейнера:**
   ```bash
   make up
   ```

2. **Проверка подключения:**
   ```bash
   make psql
   ```

3. **Запуск основного скрипта:**
   ```bash
   python main.py
   ```

4. **Запуск примера использования:**
   ```bash
   python example_usage.py
   ```

### Структура проекта

```
postgresql/
├── postgres_driver.py    # Основной драйвер для работы с PostgreSQL
├── main.py               # Демонстрационный скрипт с полным циклом CRUD
├── example_usage.py      # Примеры использования драйвера
├── requirements.txt      # Зависимости Python
├── docker-compose.yml    # Конфигурация PostgreSQL контейнера
├── Makefile              # Команды для управления контейнером
└── README.md            # Документация
```

## Быстрый старт

### Базовое использование

```python
from postgres_driver import PostgresDriver

# Инициализация драйвера
driver = PostgresDriver()

# Подключение к базе данных
driver.connect()

# CREATE - Создание записи
user = driver.create(
    table='users',
    data={
        'name': 'Иван Иванов',
        'email': 'ivan@example.com',
        'age': 30
    },
    returning='*'
)
print(user)

# READ - Чтение записей
users = driver.read(table='users')
for user in users:
    print(user)

# UPDATE - Обновление записи
driver.update(
    table='users',
    data={'age': 31},
    filters={'email': 'ivan@example.com'}
)

# DELETE - Удаление записи
driver.delete(
    table='users',
    filters={'email': 'ivan@example.com'}
)

# Закрытие соединений
driver.close()
```

### Использование контекстного менеджера

```python
from postgres_driver import PostgresDriver

with PostgresDriver() as driver:
    # Автоматическое подключение и закрытие
    users = driver.read(table='users')
    print(users)
```

## API Документация

### Инициализация

```python
PostgresDriver(
    host=None,          # Хост (по умолчанию из POSTGRES_HOST)
    port=None,          # Порт (по умолчанию из POSTGRES_PORT)
    database=None,      # База данных (по умолчанию из POSTGRES_DB)
    user=None,          # Пользователь (по умолчанию из POSTGRES_USER)
    password=None,      # Пароль (по умолчанию из POSTGRES_PASSWORD)
    minconn=1,          # Минимум соединений в пуле
    maxconn=10          # Максимум соединений в пуле
)
```

### Методы

#### `connect()`

Создание пула соединений с базой данных.

```python
driver = PostgresDriver()
driver.connect()
```

#### `close()`

Закрытие пула соединений.

```python
driver.close()
```

#### `create(table, data, returning=None)`

Создание новой записи в таблице.

**Параметры:**
- `table` (str): Имя таблицы
- `data` (dict): Словарь с данными для вставки
- `returning` (str, optional): Поле для возврата (например, 'id' или '*')

**Возвращает:**
- `dict` или `None`: Созданная запись, если указан `returning`

**Пример:**
```python
# Создание с возвратом всех полей
user = driver.create(
    table='users',
    data={
        'name': 'Иван',
        'email': 'ivan@example.com',
        'age': 30
    },
    returning='*'
)

# Создание с возвратом только id
user_id = driver.create(
    table='users',
    data={'name': 'Мария', 'email': 'maria@example.com'},
    returning='id'
)
```

#### `read(table, filters=None, columns=None, limit=None, offset=None, order_by=None)`

Чтение записей из таблицы.

**Параметры:**
- `table` (str): Имя таблицы
- `filters` (dict, optional): Условия фильтрации
- `columns` (list, optional): Список колонок для выборки
- `limit` (int, optional): Ограничение количества записей
- `offset` (int, optional): Смещение для пагинации
- `order_by` (str, optional): Поле для сортировки

**Возвращает:**
- `list[dict]`: Список записей

**Пример:**
```python
# Чтение всех записей
all_users = driver.read(table='users')

# Чтение с фильтром
adults = driver.read(
    table='users',
    filters={'age': 30}
)

# Чтение с пагинацией и сортировкой
users = driver.read(
    table='users',
    limit=10,
    offset=0,
    order_by='created_at DESC'
)

# Чтение определенных колонок
names = driver.read(
    table='users',
    columns=['id', 'name', 'email']
)
```

#### `read_one(table, filters=None, columns=None)`

Чтение одной записи из таблицы.

**Параметры:**
- `table` (str): Имя таблицы
- `filters` (dict, optional): Условия фильтрации
- `columns` (list, optional): Список колонок для выборки

**Возвращает:**
- `dict` или `None`: Запись или None, если не найдена

**Пример:**
```python
user = driver.read_one(
    table='users',
    filters={'email': 'ivan@example.com'}
)
if user:
    print(user['name'])
```

#### `update(table, data, filters, returning=None)`

Обновление записей в таблице.

**Параметры:**
- `table` (str): Имя таблицы
- `data` (dict): Данные для обновления
- `filters` (dict): Условия фильтрации (обязательно)
- `returning` (str, optional): Поле для возврата обновленных записей

**Возвращает:**
- `list[dict]` или `None`: Обновленные записи, если указан `returning`

**Пример:**
```python
# Обновление одной записи
updated = driver.update(
    table='users',
    data={'age': 31, 'name': 'Иван Петров'},
    filters={'id': 1},
    returning='*'
)

# Обновление нескольких записей
driver.update(
    table='users',
    data={'status': 'active'},
    filters={'status': 'pending'}
)
```

#### `delete(table, filters, returning=None)`

Удаление записей из таблицы.

**Параметры:**
- `table` (str): Имя таблицы
- `filters` (dict): Условия фильтрации (обязательно)
- `returning` (str, optional): Поле для возврата удаленных записей

**Возвращает:**
- `list[dict]` или `None`: Удаленные записи, если указан `returning`

**Пример:**
```python
# Удаление одной записи
deleted = driver.delete(
    table='users',
    filters={'id': 1},
    returning='*'
)

# Удаление нескольких записей
driver.delete(
    table='users',
    filters={'status': 'inactive'}
)
```

#### `count(table, filters=None)`

Подсчет количества записей в таблице.

**Параметры:**
- `table` (str): Имя таблицы
- `filters` (dict, optional): Условия фильтрации

**Возвращает:**
- `int`: Количество записей

**Пример:**
```python
# Общее количество
total = driver.count(table='users')

# Количество с фильтром
active_users = driver.count(
    table='users',
    filters={'status': 'active'}
)
```

#### `execute_query(query, params=None, fetch=False, fetch_one=False)`

Выполнение произвольного SQL запроса.

**Параметры:**
- `query` (str): SQL запрос
- `params` (tuple, optional): Параметры для запроса
- `fetch` (bool): Получить все результаты
- `fetch_one` (bool): Получить только первый результат

**Возвращает:**
- `list[dict]`, `dict` или `None`: Результаты запроса

**Пример:**
```python
# Создание таблицы
driver.execute_query("""
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL
    )
""")

# Выборка с параметрами
results = driver.execute_query(
    "SELECT * FROM users WHERE age > %s",
    params=(18,),
    fetch=True
)

# Получение одной записи
user = driver.execute_query(
    "SELECT * FROM users WHERE id = %s",
    params=(1,),
    fetch_one=True
)
```

## Примеры использования

### Демонстрационный скрипт (main.py)

Проект включает готовый скрипт `main.py`, который демонстрирует полный 
цикл работы с базой данных:

**Что делает скрипт:**

1. **Создает таблицы** `users` и `orders` с внешними ключами
2. **Добавляет данные** используя транзакции и параметризованные запросы:
   - 3 пользователя
   - 2 заказа для разных пользователей
3. **Выполняет агрегирующий запрос** с LEFT JOIN:
   - Сумма заказов по каждому пользователю
   - Показывает всех пользователей, даже без заказов
   - Сортировка по сумме по убыванию
4. **Выводит результат** в читабельном виде
5. **Обрабатывает ошибки** и гарантированно закрывает соединение
6. **Удаляет таблицы** после выполнения

**Запуск:**
```bash
python main.py
```

**Пример вывода:**
```
=== Создание таблиц ===
Таблица users создана
Таблица orders создана

=== Добавление данных ===
Добавлен пользователь: Иван Иванов (id=1)
Добавлен пользователь: Мария Петрова (id=2)
Добавлен пользователь: Петр Сидоров (id=3)
Добавлен заказ: user_id=1, amount=1250.0 (id=1)
Добавлен заказ: user_id=2, amount=850.5 (id=2)
Транзакция успешно завершена

=== Агрегирующий запрос ===

=== Сумма заказов по пользователям ===
Иван Иванов — 1250.00
Мария Петрова — 850.50
Петр Сидоров — 0.00

=== Удаление таблиц ===
Таблица orders удалена
Таблица users удалена

=== Закрытие соединения ===
Соединение закрыто
```

### Полный пример CRUD операций

```python
from postgres_driver import PostgresDriver

driver = PostgresDriver()
driver.connect()

try:
    # Создание таблицы
    driver.execute_query("""
        CREATE TABLE IF NOT EXISTS products (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            price DECIMAL(10, 2),
            stock INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # CREATE
    product = driver.create(
        table='products',
        data={
            'name': 'Ноутбук',
            'price': 50000.00,
            'stock': 10
        },
        returning='*'
    )
    print(f"Создан продукт: {product}")
    
    # READ
    products = driver.read(
        table='products',
        filters={'stock': 10},
        order_by='price DESC'
    )
    
    # UPDATE
    driver.update(
        table='products',
        data={'price': 45000.00},
        filters={'id': product['id']}
    )
    
    # DELETE
    driver.delete(
        table='products',
        filters={'id': product['id']}
    )
    
finally:
    driver.close()
```

### Работа с транзакциями

```python
from postgres_driver import PostgresDriver

driver = PostgresDriver()
driver.connect()

with driver.get_connection() as conn:
    try:
        with conn.cursor() as cur:
            # Начало транзакции
            cur.execute("INSERT INTO users (name) VALUES (%s)", ('User1',))
            cur.execute("INSERT INTO users (name) VALUES (%s)", ('User2',))
            conn.commit()  # Подтверждение транзакции
    except Exception as e:
        conn.rollback()  # Откат при ошибке
        print(f"Ошибка: {e}")
```

## Управление Docker контейнером

Проект включает Makefile для удобного управления PostgreSQL:

```bash
# Запуск контейнера
make up

# Остановка контейнера
make down

# Перезапуск контейнера
make restart

# Просмотр логов
make logs

# Подключение к базе через psql
make psql

# Статус контейнера
make ps

# Остановка и удаление с volumes
make clean

# Справка по командам
make help
```

## Безопасность

- Все запросы используют параметризованные запросы для защиты от 
  SQL-инъекций
- Фильтры обязательны для операций UPDATE и DELETE, чтобы 
  предотвратить случайное изменение всех записей
- Пароли и чувствительные данные должны храниться в переменных 
  окружения, а не в коде

## Обработка ошибок

```python
from postgres_driver import PostgresDriver
import psycopg2

driver = PostgresDriver()

try:
    driver.connect()
    user = driver.create(
        table='users',
        data={'name': 'Test', 'email': 'test@example.com'}
    )
except psycopg2.OperationalError as e:
    print(f"Ошибка подключения: {e}")
except psycopg2.IntegrityError as e:
    print(f"Ошибка целостности данных: {e}")
except Exception as e:
    print(f"Неожиданная ошибка: {e}")
finally:
    driver.close()
```

## Лицензия

MIT
