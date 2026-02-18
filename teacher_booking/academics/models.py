from django.db import models
from users.models import User,UserRole,Role
from common.models import AuditBaseModel
from django.core.exceptions import ValidationError

class Student(AuditBaseModel):
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name="student_profile")
    grade = models.PositiveIntegerField()

    def clean(self):
        if not UserRole.objects.filter(
            user=self.user,
            role__name="student"
        ).exists():
            raise ValidationError("User must have STUDENT role.")

    def __str__(self):
        return f"Student - {self.user.name}"

class Teacher(AuditBaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE,related_name="teacher_profile")
    min_class = models.PositiveIntegerField()
    max_class = models.PositiveIntegerField()

    def clean(self):
        if self.min_class > self.max_class:
            raise ValidationError("min_class cannot be greater than max_class.")
        if not UserRole.objects.filter(
            user=self.user,
            role__name="teacher"
        ).exists():
            raise ValidationError("User must have TEACHER role.")


    def __str__(self):
        return f"Teacher - {self.user}"

    
class Subject(AuditBaseModel):
    name = models.CharField(max_length=100,unique=True)

    def __str__(self):
        return self.name

class TeacherSubject(AuditBaseModel):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE,related_name="teacher_subjects")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE,related_name="subject_teachers")
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['teacher', 'subject'],
                name='unique_teacher_subject'
            )
        ]