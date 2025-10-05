from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group

GROUPS = ['SUPER_ADMIN', 'ADMIN', 'WORKER', 'MODERATOR']

class Command(BaseCommand):
    help = 'Создаёт базовые группы ролей'

    def handle(self, *args, **options):
        for name in GROUPS:
            Group.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS('Базовые роли созданы/уже существуют.'))
