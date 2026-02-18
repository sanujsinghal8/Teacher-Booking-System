from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from academics.models import Student, Teacher, Subject, TeacherSubject
from academics.serializers import (
    StudentSerializer,
    TeacherSerializer,
    SubjectSerializer,
    TeacherSubjectSerializer
)
from users.models import UserRole, Role,User
from users.permissions import IsStudent,IsTeacher


class StudentCreateAPIView(APIView):
    permission_classes = [IsStudent]

    def post(self, request):
        if not UserRole.objects.filter(user=request.user,role__name=Role.RoleChoice.STUDENT).exists():
            return Response(
                {"error": "User is not a student"},
                status=status.HTTP_403_FORBIDDEN
            )
        if Student.objects.filter(user=request.user).exists():
            return Response(
                {"error": "Student profile already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = StudentSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "message":"Invalid data",
                "errors":serializer.errors
            },status=status.HTTP_400_BAD_REQUEST)

        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class TeacherCreateAPIView(APIView):
    permission_classes = [IsTeacher]

    def post(self, request):
        if not UserRole.objects.filter(user=request.user,role__name=Role.RoleChoice.TEACHER).exists():
            return Response(
                {"error": "User is not a teacher"},
                status=status.HTTP_403_FORBIDDEN
            )
        if Teacher.objects.filter(user=request.user).exists():
            return Response(
                {"error": "Teacher profile already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = TeacherSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                "message":"Invalid data",
                "errors":serializer.errors
            },status=status.HTTP_400_BAD_REQUEST)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class SubjectListAPIView(APIView):
    permission_classes = [IsStudent | IsTeacher]
    def get(self, request):
        try:
            subjects = Subject.objects.filter(deleted_at__isnull=True)
            if not subjects.exists():
                return Response(
                    {"message": "No subjects available",
                    "data": []
                },status=status.HTTP_200_OK)

            serializer = SubjectSerializer(subjects, many=True)
            return Response(
                {
                    "success": True,
                    "data": serializer.data
                } ,status=status.HTTP_200_OK)
        except :
            return Response(
                {
                    "success": False,
                    "message": "Something went wrong",
                } ,status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AddTeacherSubjectAPIView(APIView):
    permission_classes = [IsTeacher ]
    def post(self, request):
        try:
            teacher = Teacher.objects.get(user=request.user)
        except Teacher.DoesNotExist:
            return Response(
                {"error": "Only teachers can add subjects"},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = TeacherSubjectSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                "message":"Invalid data",
                "errors":serializer.errors
            },status=status.HTTP_400_BAD_REQUEST)
        serializer.save(teacher=teacher)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class TeacherSubjectListAPIView(APIView):
    permission_classes = [IsTeacher ]

    def get(self, request):
        try:
            teacher = Teacher.objects.get(user=request.user)
        except Teacher.DoesNotExist:
            return Response(
                {"error": "Only teachers can view subjects"},
                status=status.HTTP_403_FORBIDDEN
            )

        subjects = TeacherSubject.objects.filter(teacher=teacher)
        serializer = TeacherSubjectSerializer(subjects, many=True)
        return Response(serializer.data)
