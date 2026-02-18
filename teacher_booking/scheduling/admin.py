from django.contrib import admin

from .models import TeacherAvailabilityWindow,ScheduleSlot

admin.site.register(TeacherAvailabilityWindow)
admin.site.register(ScheduleSlot)
# Register your models here.
