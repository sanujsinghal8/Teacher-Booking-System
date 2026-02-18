from django.db import models
from academics.models import Teacher
from users.models import User
from common.models import AuditBaseModel
from django.core.exceptions import ValidationError
from django.utils import timezone
import datetime


class TeacherAvailabilityWindow(AuditBaseModel):
    class DayChoice(models.IntegerChoices):
        MONDAY = 0, 'Monday'
        TUESDAY = 1, 'Tuesday'
        WEDNESDAY = 2, 'Wednesday'
        THURSDAY = 3, 'Thursday'
        FRIDAY = 4, 'Friday'
        SATURDAY = 5, 'Saturday'
        SUNDAY = 6, 'Sunday'

    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE,related_name="availability_windows")
    days =models.IntegerField(choices=DayChoice)
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration = models.PositiveIntegerField(help_text="Minutes")

    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError("start_time must be before end_time.")
        
        today = timezone.localdate()
        selected_day = self.days
        if today.weekday() == selected_day:
            if self.start_time <= timezone.localtime().time():
                raise ValidationError("start_time must be in the future.")
            

class ScheduleSlot(AuditBaseModel):
    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        BOOKED = 'booked', 'Booked'
        BLOCKED = 'blocked', 'Blocked'

    teacher = models.ForeignKey(Teacher,on_delete=models.CASCADE,related_name="schedule_slots")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE
    )
    # class Meta:
    #     unique_together = ("teacher", "start_time", "end_time")
    def clean(self):
        if self.pk is None and self.status != self.Status.AVAILABLE:
            raise ValidationError("Schedule slot must be created as AVAILABLE.")

        if self.start_time >= self.end_time:
            raise ValidationError("Invalid slot time range.")
        if self.start_time <= timezone.now():
            raise ValidationError("Slot start_time must be in the future.")

    