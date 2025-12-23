"""
MiniBank - Учебное приложение с уязвимостями
⚠️ ВНИМАНИЕ: Содержит намеренные уязвимости для обучения!
НЕ ИСПОЛЬЗУЙТЕ в продакшене!
"""

from flask import Flask, render_template, request, redirect, url_for, session, make_response
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'insecure_secret_key_12345'  # ❌ В реальности должен быть случайный


# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================

def get_db():
    """Подключение к базе данных"""
    conn = sqlite3.connect('minibank.db')
    conn.row_factory = sqlite3.Row  # Доступ по именам столбцов
    return conn


def get_current_user():
    """Получить текущего пользователя из сессии"""
    if 'username' in session:
        return session['username']
    return None


def require_login(func):
    """Декоратор: требовать авторизацию"""

    def wrapper(*args, **kwargs):
        if not get_current_user():
            return redirect(url_for('login'))
        return func(*args, **kwargs)

    wrapper.__name__ = func.__name__
    return wrapper


# ==================== ГЛАВНАЯ СТРАНИЦА ====================

@app.route('/')
def index():
    """Главная страница - редирект на логин или гостевую книгу"""
    if get_current_user():
        return redirect(url_for('guestbook'))
    return redirect(url_for('login'))


# ==================== ВХОД В СИСТЕМУ ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Страница входа - УЯЗВИМО К SQL INJECTION"""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        # ❌ УЯЗВИМОСТЬ: SQL Injection
        # Склеивание строк вместо параметризованных запросов
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"

        conn = get_db()
        cursor = conn.cursor()

        try:
            cursor.execute(query)
            user = cursor.fetchone()

            if user:
                # Успешный вход
                session['username'] = user['username']
                session['is_admin'] = user['is_admin']

                # ❌ УЯЗВИМОСТЬ: Cookie без HttpOnly, Secure, SameSite
                response = make_response(redirect(url_for('guestbook')))
                response.set_cookie('session_user', user['username'])

                return response
            else:
                error = "Неверный логин или пароль"
                return render_template('login.html', error=error)

        except sqlite3.Error as e:
            # Показываем ошибку SQL (утечка информации)
            error = f"Ошибка базы данных: {str(e)}"
            return render_template('login.html', error=error)
        finally:
            conn.close()

    return render_template('login.html')


# ==================== ВЫХОД ====================

@app.route('/logout')
def logout():
    """Выход из системы"""
    session.clear()
    response = make_response(redirect(url_for('login')))
    response.set_cookie('session_user', '', expires=0)
    return response


# ==================== ГОСТЕВАЯ КНИГА ====================

@app.route('/guestbook', methods=['GET', 'POST'])
@require_login
def guestbook():
    """Гостевая книга - УЯЗВИМО К XSS"""

    if request.method == 'POST':
        text = request.form.get('text', '')
        username = get_current_user()

        conn = get_db()
        cursor = conn.cursor()

        # ❌ УЯЗВИМОСТЬ: Stored XSS
        # Сохраняем текст без санитизации
        cursor.execute(
            "INSERT INTO comments (author, text) VALUES (?, ?)",
            (username, text)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('guestbook'))

    # Получить все комментарии
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM comments ORDER BY created_at DESC")
    comments = cursor.fetchall()
    conn.close()

    return render_template('guestbook.html', comments=comments)


# ==================== ПОИСК ====================

@app.route('/search')
@require_login
def search():
    """Поиск комментариев - УЯЗВИМО К REFLECTED XSS"""
    query = request.args.get('q', '')

    conn = get_db()
    cursor = conn.cursor()

    # Поиск комментариев
    cursor.execute(
        "SELECT * FROM comments WHERE text LIKE ? ORDER BY created_at DESC",
        (f'%{query}%',)
    )
    comments = cursor.fetchall()
    conn.close()

    # ❌ УЯЗВИМОСТЬ: Reflected XSS
    # query передается в шаблон без экранирования
    return render_template('guestbook.html', comments=comments, search_query=query)


# ==================== ПЕРЕВОД ДЕНЕГ ====================

@app.route('/transfer', methods=['GET', 'POST'])
@require_login
def transfer():
    """Перевод денег - УЯЗВИМО К CSRF"""
    username = get_current_user()

    conn = get_db()
    cursor = conn.cursor()

    # Получить баланс текущего пользователя
    cursor.execute("SELECT balance FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    balance = user['balance'] if user else 0

    message = None

    if request.method == 'POST':
        recipient = request.form.get('recipient', '')
        amount = request.form.get('amount', 0)

        try:
            amount = int(amount)
        except ValueError:
            message = "❌ Неверная сумма"
            conn.close()
            return render_template('transfer.html', balance=balance, message=message)

        # ❌ УЯЗВИМОСТЬ: Нет CSRF-защиты
        # Нет проверки токена

        # Проверки
        if not recipient:
            message = "❌ Укажите получателя"
        elif amount <= 0:
            message = "❌ Сумма должна быть положительной"
        elif amount > balance:
            message = "❌ Недостаточно средств"
        else:
            # Проверить существование получателя
            cursor.execute("SELECT * FROM users WHERE username=?", (recipient,))
            recipient_user = cursor.fetchone()

            if not recipient_user:
                message = f"❌ Пользователь {recipient} не найден"
            elif recipient == username:
                message = "❌ Нельзя переводить самому себе"
            else:
                # Выполнить перевод
                cursor.execute(
                    "UPDATE users SET balance = balance - ? WHERE username=?",
                    (amount, username)
                )
                cursor.execute(
                    "UPDATE users SET balance = balance + ? WHERE username=?",
                    (amount, recipient)
                )
                conn.commit()

                # Обновить баланс
                cursor.execute("SELECT balance FROM users WHERE username=?", (username,))
                user = cursor.fetchone()
                balance = user['balance']

                message = f"✅ Переведено {amount} ₽ пользователю {recipient}"

    conn.close()
    return render_template('transfer.html', balance=balance, message=message)


# ==================== ПРОФИЛЬ ====================

@app.route('/profile')
@require_login
def profile():
    """Профиль пользователя"""
    username = get_current_user()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    conn.close()

    return render_template('profile.html', user=user)


# ==================== ЗАПУСК ПРИЛОЖЕНИЯ ====================

if __name__ == '__main__':
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                    🏦 MiniBank Starting...                    ║
    ║                                                               ║
    ║  ⚠️  ВНИМАНИЕ: Это учебное приложение с уязвимостями!        ║
    ║  НЕ ИСПОЛЬЗУЙТЕ в реальных проектах!                         ║
    ║                                                               ║
    ║  Тестовые аккаунты:                                          ║
    ║  👤 alice / password123 (баланс: 1000 ₽)                    ║
    ║  👤 bob / qwerty (баланс: 500 ₽)                            ║
    ║  👑 admin / admin2024 (баланс: 10000 ₽, администратор)      ║
    ║                                                               ║
    ║  🌐 Приложение запущено на http://localhost:5000             ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)

    # Запуск в режиме разработки
    # debug=True для автоперезагрузки при изменении кода
    app.run(debug=True, host='0.0.0.0', port=5000)