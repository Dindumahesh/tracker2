
from django.db import models


class Task(models.Model):

    task_name = models.CharField(max_length=200)

    start_time = models.TimeField()

    end_time = models.TimeField()

    task_date = models.DateField()

    is_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        ordering = ['start_time']

        unique_together = ('task_name', 'task_date')


    def __str__(self):
        return f"{self.task_name} - {self.task_date}"


class StepCount(models.Model):

    step_date = models.DateField(unique=True)

    steps = models.PositiveIntegerField(default=0)

    daily_goal = models.PositiveIntegerField(default=10000)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return f"{self.step_date} - {self.steps} Steps"
