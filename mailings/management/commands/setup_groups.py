"""
Создание группы "Менеджер".
Запуск: python manage.py setup_groups
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group


class Command(BaseCommand):
    help = "Создание группы Менеджеры"

    def handle(self, *args, **options):
        group, created = Group.objects.get_or_create(name="Менеджеры")
        if created:
            self.stdout.write(self.style.SUCCESS('Группа "Менеджеры" создана.'))
        else:
            self.stdout.write('Группа "Менеджеры" уже существует.')
