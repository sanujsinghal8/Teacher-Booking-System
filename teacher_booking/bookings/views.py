from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from bookings.serializers import BookingCreateSerializer,BookingListSerializer
from bookings.models import Booking
from academics.models import Student,Teacher
from scheduling.models import ScheduleSlot
from users.models import UserRole,Role
from users.permissions import IsTeacher,IsStudent
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from django.utils import timezone
from django.db.models import Count,Q
from rest_framework.pagination import PageNumberPagination


class BookingCreateAPIView(APIView):
    permission_classes = [IsStudent]

    @transaction.atomic
    def post(self, request):
        try:
            student = Student.objects.get(user=request.user)
        except Student.DoesNotExist:
            return Response(
                {"error": "Only students can create bookings"},
                status=status.HTTP_403_FORBIDDEN
            )
        data = request.data

        try:
            slot = ScheduleSlot.objects.get(id=data["slot"])
        except ScheduleSlot.DoesNotExist:
            raise ValidationError({"slot": "Invalid slot"})

        serializer = BookingCreateSerializer(data=data)
        if not serializer.is_valid():
            return Response({
                "message":"Invalid data",
                "errors":serializer.errors
            },status=status.HTTP_400_BAD_REQUEST)
        booking = serializer.save(student=student, status=Booking.Status.PENDING)

        return Response(
            {"message": "Booking request created", "booking_id": booking.id},
            status=status.HTTP_201_CREATED
        )


class BookingListAPiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        user = request.user
        is_student  = UserRole.objects.filter(
            user = user,
            role__name = Role.RoleChoice.STUDENT).exists()
        is_teacher  = UserRole.objects.filter(
            user = user,
            role__name = Role.RoleChoice.TEACHER).exists()
        bookings = Booking.objects.none()

        if is_student:
            try:
                student = Student.objects.get(user=user)
                bookings = bookings | Booking.objects.filter(student=student)
            except Student.DoesNotExist:
                pass
        if is_teacher:
            try:
                teacher = Teacher.objects.get(user=user)
                bookings = bookings | Booking.objects.filter(teacher=teacher)
            except Teacher.DoesNotExist:
                pass
            
        bookings = bookings.distinct().order_by('-created_at')
        
        paginator = PageNumberPagination()
        paginator.page_size = 5
        result_paginator = paginator.paginate_queryset(bookings,request)
        serializer = BookingListSerializer(result_paginator, many=True)
        return paginator.get_paginated_response(serializer.data)


class OverviewBookingAPIView(APIView):
    permission_classes = [IsTeacher]

    def get(self,request):
        teacher = get_object_or_404(
            Teacher.objects.select_related("user"),
            user=request.user
        )
        bookings = (
            Booking.objects
            .filter(teacher=teacher)
            .select_related(
                "student__user",
                "teacher__user",
                "slot"
            )
        )
        status_counts = bookings.aggregate(
            pending=Count(
                "id",
                filter=Q(status=Booking.Status.PENDING)
            ),
            accepted=Count(
                "id",
                filter=Q(status=Booking.Status.ACCEPTED)
            ),
        )

        today = timezone.localtime()
        todays_booking = bookings.filter(slot__start_time = today).order_by("slot__start_time")
        serializer = BookingListSerializer(todays_booking, many=True)
        
        return Response(
            {
                "pending": status_counts["pending"],
                "accepted": status_counts["accepted"],
                "today": todays_booking.count(),
                "today_bookings": serializer.data
            },
            status=status.HTTP_200_OK
        )


class BookingUpdateStatusAPIView(APIView):
    permission_classes = [ IsTeacher]

    @transaction.atomic
    def patch(self, request, booking_id):
        try:
            booking = Booking.objects.get(id=booking_id)
        except Booking.DoesNotExist:
            return Response(
                {"error": "Booking not found"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            teacher = Teacher.objects.get(user=request.user)
        except Teacher.DoesNotExist:
            return Response(
                {"error": "Teacher not found"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if booking.teacher != teacher:
            return Response(
                {"error": "You are not allowed to update this booking"},
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status != Booking.Status.PENDING:
            return Response(
                {"error": "Only PENDING bookings can be updated"},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_status = request.data.get("status")

        if new_status not in [
            Booking.Status.ACCEPTED,
            Booking.Status.REJECTED
        ]:
            return Response(
                {"error": "Status must be ACCEPTED or REJECTED"},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking.status = new_status
        booking.save()

        if new_status == Booking.Status.ACCEPTED:
            slot = booking.slot
            slot.status = ScheduleSlot.Status.BOOKED
            slot.save()

        return Response(
            {
                "message": f"Booking {new_status}",
                "booking_id": booking.id,
                "status": booking.status
            },
            status=status.HTTP_200_OK
        )
