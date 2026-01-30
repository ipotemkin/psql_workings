"""
PostgresDriver - синхронный драйвер для работы с PostgreSQL
Использует psycopg2 для выполнения CRUD операций.
"""
import os
import psycopg2
from psycopg2 import pool, sql
from psycopg2.extras import RealDictCursor
from typing import Optional, Dict, List, Any, Tuple
from contextlib import contextmanager


class PostgresDriver:
    """
    Драйвер для выполнения CRUD операций с PostgreSQL.
    
    Поддерживает:
    - Подключение к базе данных
    - Connection pooling
    - Create, Read, Update, Delete операции
    - Транзакции
    - Выполнение произвольных SQL запросов
    """
    
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        database: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
        minconn: int = 1,
        maxconn: int = 10
    ):
        """
        Инициализация драйвера.
        
        Args:
            host: Хост PostgreSQL (по умолчанию из env)
            port: Порт PostgreSQL (по умолчанию из env)
            database: Имя базы данных (по умолчанию из env)
            user: Пользователь (по умолчанию из env)
            password: Пароль (по умолчанию из env)
            minconn: Минимальное количество соединений в пуле
            maxconn: Максимальное количество соединений в пуле
        """
        self.host = host or os.getenv('POSTGRES_HOST', 'localhost')
        self.port = port or int(os.getenv('POSTGRES_PORT', '5432'))
        self.database = database or os.getenv('POSTGRES_DB', 'postgres')
        self.user = user or os.getenv('POSTGRES_USER', 'postgres')
        self.password = password or os.getenv('POSTGRES_PASSWORD', 'postgres')
        
        self.connection_pool: Optional[pool.ThreadedConnectionPool] = None
        self.minconn = minconn
        self.maxconn = maxconn
        
    def connect(self) -> None:
        """Создание пула соединений."""
        try:
            self.connection_pool = pool.ThreadedConnectionPool(
                self.minconn,
                self.maxconn,
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
        except Exception as e:
            raise ConnectionError(
                f"Не удалось создать пул соединений: {e}"
            )
    
    def close(self) -> None:
        """Закрытие пула соединений."""
        if self.connection_pool:
            self.connection_pool.closeall()
            self.connection_pool = None
    
    @contextmanager
    def get_connection(self):
        """
        Контекстный менеджер для получения соединения из пула.
        
        Usage:
            with driver.get_connection() as conn:
                # работа с соединением
        """
        if not self.connection_pool:
            self.connect()
        
        conn = self.connection_pool.getconn()
        try:
            yield conn
        finally:
            self.connection_pool.putconn(conn)
    
    def execute_query(
        self,
        query: str,
        params: Optional[Tuple] = None,
        fetch: bool = False,
        fetch_one: bool = False
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Выполнение SQL запроса.
        
        Args:
            query: SQL запрос
            params: Параметры для запроса
            fetch: Получить все результаты
            fetch_one: Получить только первый результат
        
        Returns:
            Список словарей с результатами или None
        """
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                
                if fetch_one:
                    result = cur.fetchone()
                    return dict(result) if result else None
                elif fetch:
                    results = cur.fetchall()
                    return [dict(row) for row in results]
                else:
                    conn.commit()
                    return None
    
    def create(
        self,
        table: str,
        data: Dict[str, Any],
        returning: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Создание записи в таблице.
        
        Args:
            table: Имя таблицы
            data: Словарь с данными для вставки
            returning: Поле для возврата (например, 'id')
        
        Returns:
            Созданная запись или None
        """
        if not data:
            raise ValueError("Данные для вставки не могут быть пустыми")
        
        columns = list(data.keys())
        values = list(data.values())
        placeholders = ', '.join(['%s'] * len(values))
        
        query = f"""
            INSERT INTO {table} ({', '.join(columns)})
            VALUES ({placeholders})
        """
        
        if returning:
            query += f" RETURNING {returning}"
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, values)
                conn.commit()
                
                if returning:
                    result = cur.fetchone()
                    return dict(result) if result else None
                return None
    
    def read(
        self,
        table: str,
        filters: Optional[Dict[str, Any]] = None,
        columns: Optional[List[str]] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        order_by: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Чтение записей из таблицы.
        
        Args:
            table: Имя таблицы
            filters: Словарь с условиями фильтрации
            columns: Список колонок для выборки (None = все)
            limit: Ограничение количества записей
            offset: Смещение для пагинации
            order_by: Поле для сортировки
        
        Returns:
            Список словарей с результатами
        """
        select_cols = ', '.join(columns) if columns else '*'
        query = f"SELECT {select_cols} FROM {table}"
        params = []
        
        if filters:
            conditions = []
            for key, value in filters.items():
                conditions.append(f"{key} = %s")
                params.append(value)
            query += " WHERE " + " AND ".join(conditions)
        
        if order_by:
            query += f" ORDER BY {order_by}"
        
        if limit:
            query += f" LIMIT {limit}"
            if offset:
                query += f" OFFSET {offset}"
        
        return self.execute_query(query, tuple(params) if params else None,
                                  fetch=True) or []
    
    def read_one(
        self,
        table: str,
        filters: Optional[Dict[str, Any]] = None,
        columns: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Чтение одной записи из таблицы.
        
        Args:
            table: Имя таблицы
            filters: Словарь с условиями фильтрации
            columns: Список колонок для выборки
        
        Returns:
            Словарь с результатом или None
        """
        select_cols = ', '.join(columns) if columns else '*'
        query = f"SELECT {select_cols} FROM {table}"
        params = []
        
        if filters:
            conditions = []
            for key, value in filters.items():
                conditions.append(f"{key} = %s")
                params.append(value)
            query += " WHERE " + " AND ".join(conditions)
        
        query += " LIMIT 1"
        
        return self.execute_query(
            query,
            tuple(params) if params else None,
            fetch_one=True
        )
    
    def update(
        self,
        table: str,
        data: Dict[str, Any],
        filters: Dict[str, Any],
        returning: Optional[str] = None
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Обновление записей в таблице.
        
        Args:
            table: Имя таблицы
            data: Словарь с данными для обновления
            filters: Словарь с условиями фильтрации
            returning: Поле для возврата обновленных записей
        
        Returns:
            Список обновленных записей или None
        """
        if not data:
            raise ValueError("Данные для обновления не могут быть пустыми")
        if not filters:
            raise ValueError(
                "Фильтры обязательны для предотвращения обновления всех "
                "записей"
            )
        
        set_clause = ', '.join([f"{key} = %s" for key in data.keys()])
        where_clause = ' AND '.join(
            [f"{key} = %s" for key in filters.keys()]
        )
        
        query = f"""
            UPDATE {table}
            SET {set_clause}
            WHERE {where_clause}
        """
        
        params = list(data.values()) + list(filters.values())
        
        if returning:
            query += f" RETURNING {returning}"
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                conn.commit()
                
                if returning:
                    results = cur.fetchall()
                    return [dict(row) for row in results]
                return None
    
    def delete(
        self,
        table: str,
        filters: Dict[str, Any],
        returning: Optional[str] = None
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Удаление записей из таблицы.
        
        Args:
            table: Имя таблицы
            filters: Словарь с условиями фильтрации
            returning: Поле для возврата удаленных записей
        
        Returns:
            Список удаленных записей или None
        """
        if not filters:
            raise ValueError(
                "Фильтры обязательны для предотвращения удаления всех "
                "записей"
            )
        
        where_clause = ' AND '.join(
            [f"{key} = %s" for key in filters.keys()]
        )
        
        query = f"DELETE FROM {table} WHERE {where_clause}"
        params = list(filters.values())
        
        if returning:
            query += f" RETURNING {returning}"
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                conn.commit()
                
                if returning:
                    results = cur.fetchall()
                    return [dict(row) for row in results]
                return None
    
    def count(
        self,
        table: str,
        filters: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Подсчет количества записей в таблице.
        
        Args:
            table: Имя таблицы
            filters: Словарь с условиями фильтрации
        
        Returns:
            Количество записей
        """
        query = f"SELECT COUNT(*) as count FROM {table}"
        params = []
        
        if filters:
            conditions = []
            for key, value in filters.items():
                conditions.append(f"{key} = %s")
                params.append(value)
            query += " WHERE " + " AND ".join(conditions)
        
        result = self.execute_query(
            query,
            tuple(params) if params else None,
            fetch_one=True
        )
        
        return result['count'] if result else 0
    
    def __enter__(self):
        """Поддержка контекстного менеджера."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Закрытие соединений при выходе из контекста."""
        self.close()
