from django.urls import path
from academics.views import (
    StudentCreateAPIView,
    TeacherCreateAPIView,
    SubjectListAPIView,
    AddTeacherSubjectAPIView,
    TeacherSubjectListAPIView
)

urlpatterns = [
    path('student/profile/', StudentCreateAPIView.as_view()),
    path('teacher/profile/', TeacherCreateAPIView.as_view()),
    path('subjects/', SubjectListAPIView.as_view()),
    path('teacher/subjects/', TeacherSubjectListAPIView.as_view()),
    path('teacher/subjects/add/', AddTeacherSubjectAPIView.as_view()),
]
