from django.contrib import admin
from .models import Student,Teacher,Subject,TeacherSubject

admin.site.register(Student)
admin.site.register(Teacher)
admin.site.register(Subject)
admin.site.register(TeacherSubject)

# Register your models here.
