"""
Модели приложения рассылок.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

User = get_user_model()


class Recipient(models.Model):
    """Получатель рассылки (клиент)."""
    email = models.EmailField(unique=True, verbose_name='Email')
    full_name = models.CharField(max_length=255, verbose_name='Ф. И. О.')
    comment = models.TextField(blank=True, verbose_name='Комментарий')
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, null=True, blank=True,
        verbose_name='Владелец', related_name='recipients'
    )

    class Meta:
        verbose_name = 'Получатель'
        verbose_name_plural = 'Получатели'

    def __str__(self):
        return f'{self.full_name} ({self.email})'


class Message(models.Model):
    """Сообщение для рассылки."""
    subject = models.CharField(max_length=255, verbose_name='Тема письма')
    body = models.TextField(verbose_name='Тело письма')
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, null=True, blank=True,
        verbose_name='Владелец', related_name='messages'
    )

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'

    def __str__(self):
        return self.subject


class Mailing(models.Model):
    """Рассылка."""
    STATUS_CREATED = 'Создана'
    STATUS_STARTED = 'Запущена'
    STATUS_FINISHED = 'Завершена'
    STATUS_CHOICES = [
        (STATUS_CREATED, 'Создана'),
        (STATUS_STARTED, 'Запущена'),
        (STATUS_FINISHED, 'Завершена'),
    ]

    start_time = models.DateTimeField(verbose_name='Дата и время первой отправки')
    end_time = models.DateTimeField(verbose_name='Дата и время окончания отправки')
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES,
        default=STATUS_CREATED, verbose_name='Статус'
    )
    message = models.ForeignKey(
        Message, on_delete=models.CASCADE,
        verbose_name='Сообщение', related_name='mailings'
    )
    recipients = models.ManyToManyField(
        Recipient, blank=True,
        verbose_name='Получатели', related_name='mailings'
    )
    is_disabled = models.BooleanField(
        default=False, verbose_name='Отключена менеджером'
    )
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, null=True, blank=True,
        verbose_name='Владелец', related_name='mailings'
    )

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'

    def clean(self):
        """Валидация дат рассылки по ТЗ."""
        now = timezone.now()
        if self.start_time and self.start_time < now:
            raise ValidationError({'start_time': 'start_time не может быть в прошлом.'})

        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError({'end_time': 'end_time должен быть позже start_time.'})

    def get_computed_status(self, now=None) -> str:
        """Вычисляет статус рассылки по текущему времени."""
        now = now or timezone.now()
        if now < self.start_time:
            return self.STATUS_CREATED
        if self.start_time <= now <= self.end_time:
            return self.STATUS_STARTED
        return self.STATUS_FINISHED

    def update_status(self) -> str:
        """
        Пересчитывает статус и сохраняет его, если он изменился.
        Это позволяет статусу меняться автоматически без участия пользователя.
        """
        new_status = self.get_computed_status()
        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=["status"])
        return self.status

    def __str__(self):
        return f'Рассылка #{self.pk} ({self.message.subject})'


class MailingAttempt(models.Model):
    """Попытка рассылки."""
    STATUS_SUCCESS = 'Успешно'
    STATUS_FAILED = 'Не успешно'
    STATUS_CHOICES = [
        (STATUS_SUCCESS, 'Успешно'),
        (STATUS_FAILED, 'Не успешно'),
    ]

    attempt_time = models.DateTimeField(
        auto_now_add=True, verbose_name='Дата и время попытки'
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES,
        verbose_name='Статус'
    )
    server_response = models.TextField(
        blank=True, verbose_name='Ответ почтового сервера'
    )
    mailing = models.ForeignKey(
        Mailing, on_delete=models.CASCADE,
        verbose_name='Рассылка', related_name='attempts'
    )
    recipient = models.ForeignKey(
        Recipient, on_delete=models.CASCADE, null=True, blank=True,
        verbose_name='Получатель', related_name='attempts'
    )

    class Meta:
        verbose_name = 'Попытка рассылки'
        verbose_name_plural = 'Попытки рассылок'

    def __str__(self):
        return f'Попытка #{self.pk} - {self.status} ({self.attempt_time})'
