# Сервис управления рассылками

Курсовая работа — веб-приложение на Django для управления рассылками сообщений клиентам.

## Установка

```bash
# Установка зависимостей (Poetry)
poetry install

# Или через pip
pip install django django-apscheduler

# Миграции
python manage.py migrate

# Создание суперпользователя
python manage.py createsuperuser

# Создание группы "Менеджер"
python manage.py setup_groups
```

## Запуск

```bash
python manage.py runserver
```

Откройте http://127.0.0.1:8000/

## Функциональность

### Часть 1
- **Получатели**: CRUD (email, Ф.И.О., комментарий)
- **Сообщения**: CRUD (тема, тело письма)
- **Рассылки**: CRUD (даты, статус, сообщение, получатели)
- **Отправка вручную**: кнопка «Отправить сейчас» и команда `python manage.py send_mailings`
- **Попытки рассылки**: логирование каждой отправки (успех/ошибка, ответ сервера)
- **Главная**: количество рассылок, активных рассылок, уникальных получателей

### Часть 2
- **Регистрация и вход** с восстановлением пароля
- **Статистика**: успешные/неуспешные попытки, отправленные сообщения
- **Права доступа**: пользователь — только свои данные; менеджер — просмотр всех, блокировка пользователей, отключение рассылок
- **Кеширование**: главная страница (15 мин)

### Дополнительно
- **Автоматическая отправка**: `pip install django-apscheduler`, раскомментировать в `settings.py` и `scheduler.py`
- **Логирование**: `logs/mailings.log`

## Команды

```bash
# Отправить все подходящие рассылки
python manage.py send_mailings

# Отправить рассылку по ID
python manage.py send_mailings --id=1
```

## Email

По умолчанию письма выводятся в консоль. Для реальной отправки настройте в `settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.example.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'user'
EMAIL_HOST_PASSWORD = 'password'
```
