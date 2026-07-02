# 📬 Mailing Service

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.x-092E20?style=flat&logo=django&logoColor=white)
![APScheduler](https://img.shields.io/badge/APScheduler-3.x-orange?style=flat)
![Poetry](https://img.shields.io/badge/Poetry-60A5FA?style=flat&logo=poetry&logoColor=white)

> Веб-приложение на Django для управления email-рассылками. Поддерживает ручную и автоматическую отправку писем, кэширование, разграничение прав и логирование попыток.

---

## 🚀 Возможности

- Полный **CRUD** для получателей, сообщений и рассылок
- **Ручная отправка** через кнопку в интерфейсе или management-команду
- **Автоматическая отправка** по расписанию через **APScheduler**
- **Логирование** каждой попытки отправки — статус, ответ сервера, время
- **Регистрация и аутентификация** с восстановлением пароля по email
- **Разграничение прав**: пользователь видит только свои рассылки, менеджер управляет всеми
- **Кэширование** главной страницы (15 минут)
- Статистика: количество рассылок, активных, уникальных получателей

---

## 🧠 Бизнес-логика

### Роли пользователей

| Роль | Возможности |
|---|---|
| Пользователь | CRUD своих получателей, сообщений и рассылок |
| Менеджер | Просмотр всех рассылок, блокировка пользователей, отключение рассылок |
| Администратор | Полный доступ через Django Admin |

### Статусы рассылки

- `created` — создана, ещё не запущена
- `started` — активна, отправляется по расписанию
- `completed` — завершена

### Логирование попыток

Каждая попытка отправки сохраняется в БД и в файл `logs/mailings.log` с указанием времени, статуса и ответа почтового сервера.

---

## 🛠 Стек технологий

| Категория | Технологии |
|---|---|
| Backend | Python 3.12, Django 4.x |
| Планировщик | APScheduler (django-apscheduler) |
| База данных | SQLite (dev) / PostgreSQL (prod) |
| Управление зависимостями | Poetry |
| Кэширование | Django Cache Framework |
| Шаблоны | Django Templates |

---

## 📁 Структура проекта

```
mailing-service/
├── config/                 # Настройки Django
│   ├── settings.py
│   └── urls.py
├── mailings/               # Приложение "Рассылки"
│   ├── models.py           # Client, Message, Mailing, MailingAttempt
│   ├── views.py            # CRUD + отправка + статистика
│   ├── management/
│   │   └── commands/
│   │       ├── send_mailings.py  # management-команда
│   │       └── setup_groups.py  # создание групп прав
│   └── scheduler.py        # APScheduler конфиг
├── users/                  # Кастомная модель пользователя
├── templates/              # HTML-шаблоны
├── static/                 # Статика
├── logs/                   # Логи отправок
├── pyproject.toml
└── .env.example
```

---

## ⚡ Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone https://github.com/VitalyMatyha/mailing-service.git
cd mailing-service
```

### 2. Установить зависимости

```bash
# Через Poetry
poetry install

# Или через pip
pip install django django-apscheduler
```

### 3. Применить миграции

```bash
python manage.py migrate
```

### 4. Создать группы прав

```bash
python manage.py setup_groups
```

### 5. Создать суперпользователя

```bash
python manage.py createsuperuser
```

### 6. Запустить сервер

```bash
python manage.py runserver
```

Приложение доступно по адресу: **http://127.0.0.1:8000/**

---

## 📧 Настройка email

По умолчанию письма выводятся в консоль. Для реальной отправки добавь в `.env`:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your@email.com
EMAIL_HOST_PASSWORD=your_password
```

---

## 🔧 Management-команды

```bash
# Отправить все подходящие рассылки
python manage.py send_mailings

# Отправить конкретную рассылку по ID
python manage.py send_mailings --id=1

# Создать группы прав (Менеджер)
python manage.py setup_groups
```

---

## 🗄 Основные модели

### Mailing

| Поле | Описание |
|---|---|
| `start_datetime` | Дата и время начала рассылки |
| `end_datetime` | Дата и время окончания |
| `status` | `created` / `started` / `completed` |
| `message` | Сообщение (ForeignKey) |
| `clients` | Получатели (ManyToMany) |

### MailingAttempt

| Поле | Описание |
|---|---|
| `mailing` | Рассылка (ForeignKey) |
| `attempt_datetime` | Время попытки |
| `status` | `success` / `failed` |
| `server_response` | Ответ почтового сервера |

---

## 👤 Автор

**Виталий Матюха** — [GitHub](https://github.com/VitalyMatyha) · [Telegram](https://t.me/vitalymj)
