from django.urls import path
from django.http import HttpResponse
from . import views

urlpatterns = [
    path("", views.index, name="index"),

    path("panel/super/", views.super_admin_dashboard, name="super_admin_dashboard"),
    path("panel/super/send/<int:pk>/", views.send_directive, name="send_directive"),
    path("panel/super/approve/<int:pk>/", views.approve_directive, name="approve_directive"),

    path("panel/admin/", views.admin_dashboard, name="admin_dashboard"),
    path("panel/admin/confirm/<int:pk>/", views.admin_confirm_allocation, name="admin_confirm_allocation"),

    path("panel/worker/", views.worker_dashboard, name="worker_dashboard"),
    path("panel/moderator/", views.moderator_dashboard, name="moderator_dashboard"),
    
    path("auth/logout/", views.app_logout, name="app_logout"),
]
