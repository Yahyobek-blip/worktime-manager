from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError

# Create your models here.


class Directory(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'черновик'
        SENT = 'SENT', 'отправлено администратором'
        PARTIAL = 'PARTIALLY_CONFIRMED', 'частично утверждено'
        APPROVED = 'APPROVED', 'утверждено глвным администратором'
        CLOSED = 'CLOSED', 'закрыто'
        
    title = models.CharField(max_length=200)
    period_start = models.DateField()
    period_end = models.DateField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='directories_created'
    )
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__ (self):
        return f"{self.title} ({self.period_start} - {self.period_end})"
    

class AdminAllocation(models.Model):
    class Status(models.TextChoices):
        RECEIVED = 'RECEIVED', 'Получено'
        ALLOCATED = 'ALLOCATED', 'Распределено по рабочим'
        CONFIRMED = 'CONFIRMED', 'Подтверждено админом'
        LOCKED = 'LOCKED', 'Заблокировано (редактирование запрещено)'

    directive = models.ForeignKey(Directory, on_delete=models.CASCADE, related_name='allocations')
    admin_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    total_hours_for_admin = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.RECEIVED)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Alloc for {self.admin_user} in {self.directive}'
    
class WorkerShift(models.Model):
    allocation = models.ForeignKey(AdminAllocation, on_delete=models.CASCADE, related_name='shifts')
    worker_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    work_date = models.DateField()
    hours = models.PositiveIntegerField(default=0)
    locked = models.BooleanField(default=False)

    def clean(self):
        A = AdminAllocation.Status
        if self.allocation and self.allocation.status == A.LOCKED:
            raise ValidationError("Распределение заблокировано: изменить смены нельзя.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
        
               
    def __str__(self):
        return f'{self.worker_user} {self.work_date} ({self.hours}h)'


class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=64)
    target = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-timestamp',)

    def __str__(self):
        return f'[{self.timestamp:%Y-%m-%d %H:%M}] {self.actor} -> {self.action}: {self.target}'