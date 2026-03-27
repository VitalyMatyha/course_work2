"""
Сервисы для отправки рассылок.
"""
import logging
from django.core.mail import send_mail
from django.conf import settings

from .models import Mailing, MailingAttempt, Recipient

logger = logging.getLogger('mailings')


def send_mailing(mailing: Mailing) -> dict:
    """
    Отправка рассылки всем получателям.
    Возвращает словарь с результатами: success_count, failed_count, attempts.
    """
    if mailing.is_disabled:
        logger.warning(f'Рассылка #{mailing.pk} отключена менеджером')
        return {'success_count': 0, 'failed_count': 0, 'attempts': []}

    recipients = mailing.recipients.all()
    if not recipients.exists():
        logger.warning(f'Рассылка #{mailing.pk} не имеет получателей')
        return {'success_count': 0, 'failed_count': 0, 'attempts': []}

    message = mailing.message
    subject = message.subject
    body = message.body
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@localhost')

    success_count = 0
    failed_count = 0
    attempts_created = []

    for recipient in recipients:
        try:
            send_mail(
                subject=subject,
                message=body,
                from_email=from_email,
                recipient_list=[recipient.email],
                fail_silently=False,
            )
            attempt = MailingAttempt.objects.create(
                mailing=mailing,
                recipient=recipient,
                status=MailingAttempt.STATUS_SUCCESS,
                server_response='OK',
            )
            attempts_created.append(attempt)
            success_count += 1
            logger.info(f'Письмо успешно отправлено: {recipient.email}')

        except Exception as e:
            error_msg = str(e)
            attempt = MailingAttempt.objects.create(
                mailing=mailing,
                recipient=recipient,
                status=MailingAttempt.STATUS_FAILED,
                server_response=error_msg,
            )
            attempts_created.append(attempt)
            failed_count += 1
            logger.error(f'Ошибка отправки на {recipient.email}: {error_msg}')

    # Обновляем статус рассылки
    if success_count > 0 or failed_count > 0:
        mailing.status = Mailing.STATUS_STARTED
        mailing.save(update_fields=['status'])

    return {
        'success_count': success_count,
        'failed_count': failed_count,
        'attempts': attempts_created,
    }
