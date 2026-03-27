"""
Команда для отправки рассылок через командную строку.
Использование:
  python manage.py send_mailings           # отправить все подходящие рассылки
  python manage.py send_mailings --id=1    # отправить рассылку с id=1
"""
from django.core.management.base import BaseCommand
from django.utils import timezone

from mailings.models import Mailing
from mailings.services import send_mailing


class Command(BaseCommand):
    help = 'Отправка рассылок (всех подходящих или по id)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--id',
            type=int,
            help='ID конкретной рассылки для отправки',
        )

    def handle(self, *args, **options):
        mailing_id = options.get('id')
        now = timezone.now()

        if mailing_id:
            try:
                mailing = Mailing.objects.get(pk=mailing_id)
            except Mailing.DoesNotExist:
                self.stderr.write(self.style.ERROR(f'Рассылка с id={mailing_id} не найдена.'))
                return

            if mailing.is_disabled:
                self.stderr.write(
                    self.style.WARNING(
                        f'Рассылка #{mailing_id} отключена менеджером.'
                    )
                )
                return

            if mailing.end_time < now:
                self.stderr.write(self.style.WARNING(
                    f'Время окончания рассылки #{mailing_id} уже прошло.'
                ))
                return
            if now < mailing.start_time:
                self.stderr.write(self.style.WARNING(
                    f'Время начала рассылки #{mailing_id} ещё не наступило.'
                ))
                return

            result = send_mailing(mailing)
            self.stdout.write(self.style.SUCCESS(
                f'Рассылка #{mailing_id}: успешно {result["success_count"]}, '
                f'ошибок {result["failed_count"]}'
            ))
            return

        # Отправка всех подходящих рассылок
        mailings = Mailing.objects.filter(
            start_time__lte=now,
            end_time__gte=now,
            is_disabled=False,
        )

        total_sent = 0
        total_failed = 0
        for mailing in mailings:
            result = send_mailing(mailing)
            total_sent += result['success_count']
            total_failed += result['failed_count']
            self.stdout.write(
                f'Рассылка #{mailing.pk}: успешно {result["success_count"]}, '
                f'ошибок {result["failed_count"]}'
            )

        self.stdout.write(self.style.SUCCESS(
            f'Итого: отправлено {total_sent}, ошибок {total_failed}'
        ))
