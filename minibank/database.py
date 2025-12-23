"""
Инициализация базы данных MiniBank
Создает таблицы users и comments
"""

import sqlite3


def init_database():
    """Создать таблицы и добавить тестовых пользователей"""

    connection = sqlite3.connect('minibank.db')
    cursor = connection.cursor()

    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT,
            balance INTEGER DEFAULT 1000,
            is_admin INTEGER DEFAULT 0
        )
    ''')

    # Таблица комментариев
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Добавить тестовых пользователей (если еще нет)
    try:
        cursor.execute('''
            INSERT INTO users (username, password, email, balance, is_admin)
            VALUES 
            ('alice', 'password123', 'alice@minibank.local', 1000, 0),
            ('bob', 'qwerty', 'bob@minibank.local', 500, 0),
            ('admin', 'admin2024', 'admin@minibank.local', 10000, 1)
        ''')

        # Добавить приветственный комментарий
        cursor.execute('''
            INSERT INTO comments (author, text)
            VALUES ('Система', 'Добро пожаловать в MiniBank! Оставьте свой комментарий.')
        ''')

        connection.commit()
        print("✅ База данных инициализирована")
        print("📝 Созданы тестовые аккаунты:")
        print("   alice / password123 (баланс: 1000)")
        print("   bob / qwerty (баланс: 500)")
        print("   admin / admin2024 (баланс: 10000, администратор)")

    except sqlite3.IntegrityError:
        print("⚠️  База данных уже существует")

    connection.close()


if __name__ == '__main__':
    init_database()