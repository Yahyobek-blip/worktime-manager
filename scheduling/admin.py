from django.contrib import admin
from .models import Directory, AdminAllocation, WorkerShift, AuditLog

# Register your models here.

@admin.register(Directory)
class DirectoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'period_start', 'period_end', 'status', 'created_by', 'created_at')
    list_filter = ('status', 'period_start', 'period_end', 'created_by')
    search_fields = ('title',)

@admin.register(AdminAllocation)
class AdminAllocationAdmin(admin.ModelAdmin):
    list_display = ('id', 'directive', 'admin_user', 'total_hours_for_admin', 'status', 'updated_at')
    list_filter = ('status', 'admin_user')
    search_fields = ('directive__title', 'admin_user__username')

@admin.register(WorkerShift)
class WorkerShiftAdmin(admin.ModelAdmin):
    list_display = ('id', 'allocation', 'worker_user', 'work_date', 'hours', 'locked')
    list_filter = ('locked', 'work_date', 'worker_user')
    search_fields = ('worker_user__username',)

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'timestamp', 'actor', 'action', 'target')
    list_filter = ('action', 'timestamp')
    search_fields = ('target', 'action', 'actor__username')
