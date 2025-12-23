# 🏦 MiniBank - Учебное приложение по веб-безопасности

⚠️ **ВНИМАНИЕ:** Это учебное приложение содержит **намеренные уязвимости** для изучения веб-безопасности. **НЕ ИСПОЛЬЗУЙТЕ** в реальных проектах!

## Описание

MiniBank — простое веб-приложение банковского типа для практического изучения уязвимостей:
- SQL Injection
- XSS (Reflected и Stored)
- CSRF
- Clickjacking

## Установка

### Ручная установка

1. Клонировать репозиторий:
```bash
git clone https://github.com/your-username/minibank.git
cd minibank
```

2. Создать виртуальное окружение:
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

3. Установить зависимости:
```bash
pip install -r requirements.txt
```

4. Инициализировать БД:
```bash
python database.py
```

5. Запустить:
```bash
python app.py
```

6. Открыть в браузере: http://localhost:5000

## Тестовые аккаунты

| Логин | Пароль | Баланс | Права |
|-------|--------|--------|-------|
| alice | password123 | 1000 ₽ | Пользователь |
| bob | qwerty | 500 ₽ | Пользователь |
| admin | admin2024 | 10000 ₽ | Администратор |

## Развертывание через ngrok

1. Скачать ngrok: https://ngrok.com/download
2. Зарегистрироваться и получить authtoken
3. Установить токен:
```bash
ngrok config add-authtoken YOUR_TOKEN
```

4. Запустить туннель:
```bash
# Терминал 1
python app.py

# Терминал 2
ngrok http 5000
```

5. Использовать публичный URL из вывода ngrok

## Уязвимости

Приложение содержит следующие уязвимости:
- ❌ SQL Injection в форме входа
- ❌ Stored XSS в гостевой книге
- ❌ Reflected XSS в поиске
- ❌ Нет CSRF-защиты
- ❌ Cookies без HttpOnly, Secure, SameSite
- ❌ Нет CSP заголовков
- ❌ Нет X-Frame-Options

**Не используйте этот код в продакшене!**

## Примеры атак

Примеры находятся в папке `attacks/`:
- `sql_injection.txt` — SQL Injection
- `xss_reflected.txt` — Reflected XSS
- `xss_stored.txt` — Stored XSS
- `csrf_attack.html` — CSRF-атака
- `clickjacking.html` — Clickjacking
