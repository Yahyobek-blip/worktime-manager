from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from datetime import date, timedelta

from scheduling.models import Directory, AdminAllocation, WorkerShift  # если позже переименуем Directory -> Directive, поменяем импорт

User = get_user_model()

class Command(BaseCommand):
    help = 'Создаёт демо-пользователей/роли/данные для быстрой проверки'

    def handle(self, *args, **options):

        for g in ['SUPER_ADMIN', 'ADMIN', 'WORKER', 'MODERATOR']:
            Group.objects.get_or_create(name=g)

        def ensure_user(username, password, group=None, is_superuser=False, is_staff=False):
            user, created = User.objects.get_or_create(username=username, defaults={'is_staff': is_staff, 'is_superuser': is_superuser})
            if created:
                user.set_password(password)
                user.save()
            if group:
                grp = Group.objects.get(name=group)
                user.groups.add(grp)
            return user

        super_admin = ensure_user('superadmin', 'superadmin123', group='SUPER_ADMIN', is_staff=True, is_superuser=True)
        admin1 = ensure_user('admin1', 'admin123', group='ADMIN', is_staff=True)
        admin2 = ensure_user('admin2', 'admin123', group='ADMIN', is_staff=True)
        worker1 = ensure_user('worker1', 'worker123', group='WORKER')
        worker2 = ensure_user('worker2', 'worker123', group='WORKER')
        worker3 = ensure_user('worker3', 'worker123', group='WORKER')
        moderator = ensure_user('moderator', 'moderator123', group='MODERATOR', is_staff=True)

        
        start = date.today()
        end = start + timedelta(days=6)
        directive = Directory.objects.create(
            title='Распоряжение на неделю',
            period_start=start,
            period_end=end,
            created_by=super_admin,
            status=Directory.Status.SENT,  
        )

        alloc1 = AdminAllocation.objects.create(
            directive=directive, admin_user=admin1, total_hours_for_admin=40, status=AdminAllocation.Status.ALLOCATED
        )
        alloc2 = AdminAllocation.objects.create(
            directive=directive, admin_user=admin2, total_hours_for_admin=30, status=AdminAllocation.Status.RECEIVED
        )

        
        WorkerShift.objects.create(allocation=alloc1, worker_user=worker1, work_date=start, hours=8, locked=False)
        WorkerShift.objects.create(allocation=alloc1, worker_user=worker2, work_date=start+timedelta(days=1), hours=8, locked=False)
        WorkerShift.objects.create(allocation=alloc1, worker_user=worker3, work_date=start+timedelta(days=2), hours=8, locked=False)

        self.stdout.write(self.style.SUCCESS('Демо-данные готовы: superadmin/admin1/admin2/worker1..3/moderator + 1 директива.'))
