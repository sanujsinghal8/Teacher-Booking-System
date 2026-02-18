from django.urls import path
from scheduling.views import (
    TeacherAvailabilityCreateAPIView,
    TeacherSlotListAPIView,
    UpdateSlotAPIView,
)

urlpatterns = [
    path('availability/', TeacherAvailabilityCreateAPIView.as_view()),
    path('slots/', TeacherSlotListAPIView.as_view()),
    path('slots/<int:slot_id>/update', UpdateSlotAPIView.as_view()),
]
