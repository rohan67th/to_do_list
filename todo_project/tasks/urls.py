from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.landing, name='landing'),
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'), # Added logout

    # User Pages (NEW)
    path('user/<int:user_id>/', views.userland, name='userland'),
    path('user/<int:user_id>/pending/', views.user_tasks_pending, name='user_tasks_pending'),
    path('user/<int:user_id>/completed/', views.user_tasks_completed, name='user_tasks_completed'),
    path('user/task/toggle/<int:pk>/', views.user_task_toggle, name='user_task_toggle'),
    path('task/complete/<int:task_id>/', views.complete_task_and_notify_admin, name='complete_task_notify'),

    #  Task Pages
    path('tasks/', views.task_list, name='task_list'), 
    path('tasks/pending/', views.task_list_pending, name='task_list_pending'),
    path('tasks/completed/', views.task_list_completed, name='task_list_completed'),
    path('tasks/create/', views.task_create, name='task_create'),
    path('tasks/edit/<int:pk>/', views.task_edit, name='task_edit'),
    path('tasks/delete/<int:pk>/', views.task_delete, name='task_delete'),
    path('tasks/toggle/<int:pk>/', views.task_toggle, name='task_toggle'),
    path('notifications/read/<int:notification_id>/', views.mark_notification_as_read, name='mark_notification_read'),
    path('notifications/read/all/', views.mark_all_notifications_as_read, name='mark_all_notifications_read'),
]