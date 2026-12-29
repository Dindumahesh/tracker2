
import calendar

from datetime import date, timedelta

from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages

from .models import Task, StepCount


# =====================================
# DAILY TIMETABLE
# =====================================

DAILY_TIMETABLE = [
    ("Wake Up", "05:30", "06:00"),
    ("Fresh Up", "06:00", "06:30"),
    ("Exercise", "06:30", "07:00"),
    ("Study Time", "07:00", "08:00"),
]


# =====================================
# CREATE TODAY'S TASKS
# =====================================

def create_daily_tasks():

    today = timezone.localdate()

    for task_name, start_time, end_time in DAILY_TIMETABLE:

        Task.objects.get_or_create(
            task_name=task_name,
            task_date=today,
            defaults={
                "start_time": start_time,
                "end_time": end_time,
            }
        )


# =====================================
# ADD NEW TASK
# =====================================

def add_task(request):

    today = timezone.localdate()

    error = ""

    if request.method == "POST":

        task_name = request.POST.get(
            "task_name", ""
        ).strip()

        start_time = request.POST.get(
            "start_time", ""
        )

        end_time = request.POST.get(
            "end_time", ""
        )

        if not task_name or not start_time or not end_time:

            error = "Please fill in all fields."

        else:

            try:

                from datetime import datetime

                start = datetime.strptime(
                    start_time, "%H:%M"
                ).time()

                end = datetime.strptime(
                    end_time, "%H:%M"
                ).time()

                if start >= end:

                    error = "End time must be after start time."

                elif Task.objects.filter(
                    task_name__iexact=task_name,
                    task_date=today
                ).exists():

                    error = "This task already exists today."

                else:

                    Task.objects.create(
                        task_name=task_name,
                        start_time=start,
                        end_time=end,
                        task_date=today,
                    )

                    messages.success(
                        request,
                        "New task added successfully!"
                    )

                    return redirect("my_schedule")

            except ValueError:

                error = "Please enter valid times."

    return render(
        request,
        "tracker/add_task.html",
        {
            "today": today,
            "error": error,
        }
    )


# =====================================
# DASHBOARD
# =====================================

def dashboard(request):

    today = timezone.localdate()

    create_daily_tasks()

    step_record, created = StepCount.objects.get_or_create(
        step_date=today,
        defaults={
            "steps": 0,
            "daily_goal": 10000,
        }
    )

    if request.method == "POST":

        if request.POST.get("action") == "save_steps":

            try:
                entered_steps = int(request.POST.get("steps", 0))
                entered_goal = int(
                    request.POST.get("daily_goal", step_record.daily_goal)
                )

                if (
                    0 <= entered_steps <= 1000000
                    and 1 <= entered_goal <= 1000000
                ):

                    step_record.steps = entered_steps
                    step_record.daily_goal = entered_goal
                    step_record.save()

            except (ValueError, TypeError):
                pass

            return redirect("dashboard")

        task_id = request.POST.get("task_id")

        task = Task.objects.filter(
            id=task_id,
            task_date=today
        ).first()

        if task:

            task.is_completed = (
                request.POST.get("is_completed") == "true"
            )

            task.save()

        return redirect("dashboard")

    tasks = Task.objects.filter(
        task_date=today
    )

    total_tasks = tasks.count()

    completed_tasks = tasks.filter(
        is_completed=True
    ).count()

    pending_tasks = total_tasks - completed_tasks

    progress = 0

    if total_tasks > 0:
        progress = round(
            (completed_tasks / total_tasks) * 100
        )

    total_steps = step_record.steps
    step_goal = step_record.daily_goal

    step_progress = 0

    if step_goal > 0:
        step_progress = min(
            round((total_steps / step_goal) * 100),
            100
        )

    walking_distance = round(
        total_steps * 0.0007, 2
    )

    calories_estimate = round(
        total_steps * 0.04
    )

    weekly_labels = []
    weekly_steps = []
    weekly_task_progress = []

    weekly_total_steps = 0
    weekly_total_completed = 0
    weekly_total_tasks = 0

    for i in range(6, -1, -1):

        current_date = today - timedelta(days=i)

        day_step_record = StepCount.objects.filter(
            step_date=current_date
        ).first()

        day_steps = (
            day_step_record.steps
            if day_step_record
            else 0
        )

        weekly_labels.append(
            current_date.strftime("%a")
        )

        weekly_steps.append(day_steps)

        weekly_total_steps += day_steps

        day_tasks = Task.objects.filter(
            task_date=current_date
        )

        day_total = day_tasks.count()

        day_completed = day_tasks.filter(
            is_completed=True
        ).count()

        day_progress = 0

        if day_total > 0:
            day_progress = round(
                (day_completed / day_total) * 100
            )

        weekly_task_progress.append(day_progress)

        weekly_total_tasks += day_total
        weekly_total_completed += day_completed

    weekly_average_steps = round(
        weekly_total_steps / 7
    )

    weekly_task_completion = 0

    if weekly_total_tasks > 0:
        weekly_task_completion = round(
            (weekly_total_completed / weekly_total_tasks) * 100
        )

    context = {

        "tasks": tasks,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "progress": progress,
        "today": today,

        "total_steps": total_steps,
        "step_goal": step_goal,
        "step_progress": step_progress,
        "walking_distance": walking_distance,
        "calories_estimate": calories_estimate,

        "weekly_labels": weekly_labels,
        "weekly_steps": weekly_steps,
        "weekly_task_progress": weekly_task_progress,
        "weekly_total_steps": weekly_total_steps,
        "weekly_average_steps": weekly_average_steps,
        "weekly_task_completion": weekly_task_completion,
    }

    return render(
        request,
        "tracker/dashboard.html",
        context
    )


# =====================================
# MY SCHEDULE
# =====================================

def my_schedule(request):

    today = timezone.localdate()

    create_daily_tasks()

    if request.method == "POST":

        task_id = request.POST.get("task_id")

        task = Task.objects.filter(
            id=task_id,
            task_date=today
        ).first()

        if task:

            task.is_completed = (
                request.POST.get("is_completed") == "true"
            )

            task.save()

        return redirect("my_schedule")

    tasks = Task.objects.filter(
        task_date=today
    )

    total_tasks = tasks.count()

    completed_tasks = tasks.filter(
        is_completed=True
    ).count()

    pending_tasks = total_tasks - completed_tasks

    progress = 0

    if total_tasks > 0:
        progress = round(
            (completed_tasks / total_tasks) * 100
        )

    context = {
        "tasks": tasks,
        "today": today,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "progress": progress,
    }

    return render(
        request,
        "tracker/my_schedule.html",
        context
    )


# =====================================
# CALENDAR
# =====================================

def calendar_view(request):

    today = timezone.localdate()

    create_daily_tasks()

    try:

        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))

        if month < 1 or month > 12:
            raise ValueError

        if year < 2000 or year > 2100:
            raise ValueError

    except (ValueError, TypeError):

        year = today.year
        month = today.month

    month_name = calendar.month_name[month]

    month_calendar = calendar.monthcalendar(year, month)

    monthly_tasks = Task.objects.filter(
        task_date__year=year,
        task_date__month=month
    )

    calendar_days = []

    for week in month_calendar:

        week_data = []

        for day in week:

            if day == 0:

                week_data.append(None)

            else:

                current_date = date(year, month, day)

                day_tasks = monthly_tasks.filter(
                    task_date=current_date
                )

                total = day_tasks.count()

                completed = day_tasks.filter(
                    is_completed=True
                ).count()

                pending = total - completed

                progress = 0

                if total > 0:
                    progress = round(
                        (completed / total) * 100
                    )

                week_data.append({
                    "day": day,
                    "date": current_date,
                    "total": total,
                    "completed": completed,
                    "pending": pending,
                    "progress": progress,
                    "is_today": current_date == today,
                })

        calendar_days.append(week_data)

    if month == 1:
        previous_month = 12
        previous_year = year - 1
    else:
        previous_month = month - 1
        previous_year = year

    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    context = {
        "today": today,
        "year": year,
        "month": month,
        "month_name": month_name,
        "calendar_days": calendar_days,
        "previous_month": previous_month,
        "previous_year": previous_year,
        "next_month": next_month,
        "next_year": next_year,
    }

    return render(
        request,
        "tracker/calendar.html",
        context
    )


# =====================================
# PROGRESS TRACKER
# =====================================

def progress_tracker(request):

    today = timezone.localdate()

    all_tasks = Task.objects.all()

    total_tasks = all_tasks.count()

    completed_tasks = all_tasks.filter(
        is_completed=True
    ).count()

    pending_tasks = total_tasks - completed_tasks

    overall_progress = 0

    if total_tasks > 0:
        overall_progress = round(
            (completed_tasks / total_tasks) * 100
        )

    monthly_tasks = Task.objects.filter(
        task_date__year=today.year,
        task_date__month=today.month
    )

    monthly_total = monthly_tasks.count()

    monthly_completed = monthly_tasks.filter(
        is_completed=True
    ).count()

    monthly_pending = monthly_total - monthly_completed

    monthly_progress = 0

    if monthly_total > 0:
        monthly_progress = round(
            (monthly_completed / monthly_total) * 100
        )

    progress_days = []

    for i in range(6, -1, -1):

        current_date = today - timedelta(days=i)

        day_tasks = Task.objects.filter(
            task_date=current_date
        )

        day_total = day_tasks.count()

        day_completed = day_tasks.filter(
            is_completed=True
        ).count()

        day_pending = day_total - day_completed

        day_progress = 0

        if day_total > 0:
            day_progress = round(
                (day_completed / day_total) * 100
            )

        progress_days.append({
            "date": current_date,
            "day_name": current_date.strftime("%a"),
            "total": day_total,
            "completed": day_completed,
            "pending": day_pending,
            "progress": day_progress,
        })

    context = {
        "today": today,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "overall_progress": overall_progress,
        "monthly_total": monthly_total,
        "monthly_completed": monthly_completed,
        "monthly_pending": monthly_pending,
        "monthly_progress": monthly_progress,
        "progress_days": progress_days,
    }

    return render(
        request,
        "tracker/progress_tracker.html",
        context
    )


# =====================================
# DAILY HISTORY + WEEKLY & MONTHLY REPORTS
# =====================================

def daily_history(request):

    today = timezone.localdate()

    history_tasks = Task.objects.filter(
        task_date__lt=today
    ).order_by("-task_date", "start_time")

    total_tasks = history_tasks.count()

    completed_tasks = history_tasks.filter(
        is_completed=True
    ).count()

    pending_tasks = total_tasks - completed_tasks

    history_days = history_tasks.values(
        "task_date"
    ).distinct().count()

    weekly_start = today - timedelta(days=6)

    weekly_tasks = Task.objects.filter(
        task_date__gte=weekly_start,
        task_date__lte=today
    )

    weekly_total = weekly_tasks.count()

    weekly_completed = weekly_tasks.filter(
        is_completed=True
    ).count()

    weekly_pending = weekly_total - weekly_completed

    weekly_progress = 0

    if weekly_total > 0:
        weekly_progress = round(
            (weekly_completed / weekly_total) * 100
        )

    monthly_tasks = Task.objects.filter(
        task_date__year=today.year,
        task_date__month=today.month
    )

    monthly_total = monthly_tasks.count()

    monthly_completed = monthly_tasks.filter(
        is_completed=True
    ).count()

    monthly_pending = monthly_total - monthly_completed

    monthly_progress = 0

    if monthly_total > 0:
        monthly_progress = round(
            (monthly_completed / monthly_total) * 100
        )

    context = {

        "today": today,

        "history_tasks": history_tasks,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "history_days": history_days,

        "weekly_start": weekly_start,
        "weekly_total": weekly_total,
        "weekly_completed": weekly_completed,
        "weekly_pending": weekly_pending,
        "weekly_progress": weekly_progress,

        "monthly_total": monthly_total,
        "monthly_completed": monthly_completed,
        "monthly_pending": monthly_pending,
        "monthly_progress": monthly_progress,
    }

    return render(
        request,
        "tracker/daily_history.html",
        context
    )


# =====================================
# PENDING TASKS
# =====================================

def pending_tasks(request):

    today = timezone.localdate()

    tasks = Task.objects.filter(
        is_completed=False
    ).order_by("-task_date", "start_time")

    total_pending = tasks.count()

    today_pending = tasks.filter(
        task_date=today
    ).count()

    previous_pending = tasks.filter(
        task_date__lt=today
    ).count()

    context = {
        "today": today,
        "tasks": tasks,
        "total_pending": total_pending,
        "today_pending": today_pending,
        "previous_pending": previous_pending,
    }

    return render(
        request,
        "tracker/pending_tasks.html",
        context
    )


# =====================================
# SETTINGS
# =====================================

def settings_view(request):

    today = timezone.localdate()

    context = {
        "today": today,
    }

    return render(
        request,
        "tracker/settings.html",
        context
    )
