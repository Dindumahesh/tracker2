
from django.urls import path
from . import views

urlpatterns = [

    path('', views.dashboard, name='dashboard'),

    path(
        'my-schedule/',
        views.my_schedule,
        name='my_schedule'
    ),

    path(
        'add-task/',
        views.add_task,
        name='add_task'
    ),

    path('calendar/', views.calendar_view, name='calendar'),

    path(
        'progress-tracker/',
        views.progress_tracker,
        name='progress_tracker'
    ),

    path(
        'daily-history/',
        views.daily_history,
        name='daily_history'
    ),

    path(
        'pending-tasks/',
        views.pending_tasks,
        name='pending_tasks'
    ),

    path('settings/', views.settings_view, name='settings'),

]
