from django.http import HttpResponse, HttpResponseForbidden, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from .utils import in_group, group_required, log_action
from .models import Directory, AdminAllocation, WorkerShift
from django.contrib.auth import logout

# Create your views here.

@login_required
def index(request):
    if in_group(request.user, "SUPER_ADMIN"):
        return redirect("super_admin_dashboard")
    if in_group(request.user, "ADMIN"):
        return redirect("admin_dashboard")
    if in_group(request.user, "WORKER"):
        return redirect("worker_dashboard")
    if in_group(request.user, "MODERATOR"):
        return redirect("moderator_dashboard")
    return HttpResponse("У вас нет роли. Обратитесь к администратору.", status=403)

# --- SUPER_ADMIN ---
@login_required
@group_required("SUPER_ADMIN")
def super_admin_dashboard(request):
    dirs = Directory.objects.all().order_by("-created_at")
    return render(request, "scheduling/super_admin_dashboard.html", {"dirs": dirs})

# действие: отправить распоряжение администраторам
@login_required
@group_required("SUPER_ADMIN")
def send_directive(request, pk: int):
    directive = get_object_or_404(Directory, pk=pk)
    directive.status = Directory.Status.SENT
    directive.save()
    log_action(request.user, "SEND_DIRECTIVE", f"Directory#{directive.id} '{directive.title}'")
    return redirect("super_admin_dashboard")

# действие: утвердить итог
@login_required
@group_required("SUPER_ADMIN")
def approve_directive(request, pk: int):
    directive = get_object_or_404(Directory, pk=pk)
    directive.status = Directory.Status.APPROVED
    directive.save()
    log_action(request.user, "APPROVE_SUPERADMIN", f"Directory#{directive.id} '{directive.title}'")
    return redirect("super_admin_dashboard")

# --- ADMIN ---
@login_required
@group_required("ADMIN")
def admin_dashboard(request):
    allocs = AdminAllocation.objects.filter(admin_user=request.user).order_by("-updated_at")
    return render(request, "scheduling/admin_dashboard.html", {"allocs": allocs})

# действие: подтвердить и заблокировать распределение
@login_required
@group_required("ADMIN")
def admin_confirm_allocation(request, pk: int):
    alloc = get_object_or_404(AdminAllocation, pk=pk, admin_user=request.user)
    from .models import AdminAllocation as A
    alloc.status = A.Status.CONFIRMED
    alloc.save()
    WorkerShift.objects.filter(allocation=alloc).update(locked=True)
    alloc.status = A.Status.LOCKED
    alloc.save()
    log_action(request.user, "CONFIRM_ADMIN", f"Allocation#{alloc.id} for {alloc.admin_user}")
    return redirect("admin_dashboard")

# --- WORKER ---
@login_required
@group_required("WORKER")
def worker_dashboard(request):
    shifts = WorkerShift.objects.filter(worker_user=request.user).order_by("work_date")
    return render(request, "scheduling/worker_dashboard.html", {"shifts": shifts})

# --- MODERATOR ---
@login_required
@group_required("MODERATOR")
def moderator_dashboard(request):
    dirs = Directory.objects.all().order_by("-created_at")
    allocs = AdminAllocation.objects.all().order_by("-updated_at")
    shifts = WorkerShift.objects.all().order_by("work_date")
    return render(
        request,
        "scheduling/moderator_dashboard.html",
        {"dirs": dirs, "allocs": allocs, "shifts": shifts},
    )

def app_logout(request):
    logout(request)                      # разлогиниваем
    return redirect('/admin/login/')