from django.db import models
from academics.models import Student,Teacher
from scheduling.models import ScheduleSlot
from users.models import User
from common.models import AuditBaseModel
from django.core.exceptions import ValidationError

class Booking(AuditBaseModel):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        ACCEPTED = 'accepted', 'Accepted'
        REJECTED = 'rejected', 'Rejected'
        CANCELLED = 'cancelled', 'Cancelled'

    student = models.ForeignKey(Student, on_delete=models.PROTECT,related_name="bookings")
    teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT,related_name="teacher_bookings")
    slot = models.OneToOneField(ScheduleSlot, on_delete=models.PROTECT)

    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING)
    
    def clean(self):
        if self.pk is None and self.status != self.Status.PENDING:
            raise ValidationError("Booking can only be created with PENDING status.")   
        if not (self.teacher.min_class <= self.student.grade <= self.teacher.max_class):
            raise ValidationError("Student grade not in teacher's class range.")
        if self.slot.status != ScheduleSlot.Status.AVAILABLE:
            raise ValidationError("Slot is not available for booking.")