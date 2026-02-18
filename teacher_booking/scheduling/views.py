from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from academics.models import Teacher
from scheduling.models import ScheduleSlot
from scheduling.serializers import TeacherAvailabilityWindowSerializer,ScheduleSlotSerializer
from scheduling.services import generate_slots
from rest_framework.exceptions import ValidationError
from users.permissions import IsTeacher,IsStudent
from django.shortcuts import get_object_or_404
from .models import TeacherAvailabilityWindow

class TeacherAvailabilityCreateAPIView(APIView):
    permission_classes = [IsTeacher]
    def post(self, request):
        try:
            teacher = Teacher.objects.get(user=request.user)
        except Teacher.DoesNotExist:
            return Response(
                {"error": "Only teachers can add availability"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = TeacherAvailabilityWindowSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "message":"Invalid data",
                "errors":serializer.errors
            },status=status.HTTP_400_BAD_REQUEST)
        
        availability = serializer.save(teacher=teacher) 
        generate_slots(availability)
        
        # validated_data = serializer.validated_data
        # days = validated_data.pop("days")

        # created_windows = []

        # for day in days:
        #     availability = TeacherAvailabilityWindow.objects.create(
        #         teacher=teacher,
        #         days=day,
        #         **validated_data
        #     )
        #     generate_slots(availability)
        #     created_windows.append({
        #                 "day": day,
        #                 "start_time": validated_data["start_time"],
        #                 "end_time": validated_data["end_time"],
        #                 "duration": validated_data["duration"]
        #             })

        return Response({
                "message":serializer.data 
            }, status=status.HTTP_201_CREATED)


class TeacherSlotListAPIView(APIView):
    permission_classes = [IsTeacher]
    def get(self, request):
        try:
            teacher = Teacher.objects.get(user=request.user)
        except Teacher.DoesNotExist:
            return Response(
                {"error": "Only teachers can view slots"},
                status=status.HTTP_403_FORBIDDEN
            )

        slots = teacher.schedule_slots.all().order_by('start_time')
        serializer = ScheduleSlotSerializer(slots, many=True)
        return Response(serializer.data)


class UpdateSlotAPIView(APIView):
    permission_classes = [IsTeacher]
    
    def patch(self,request,slot_id):
        try:
            teacher = Teacher.objects.get(user = request.user)
        except Teacher.DoesNotExist:
            return Response(
                {"error": "Teacher does not exist"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            slot = ScheduleSlot.objects.get(id=slot_id,teacher=teacher)
        except ScheduleSlot.DoesNotExist:
            return Response(
                {"error" : "Slot not found"},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_status = request.data.get("status")

        if new_status not in [
            ScheduleSlot.Status.AVAILABLE,
            ScheduleSlot.Status.BLOCKED]:
            raise ValidationError({
                "Status" : "Status must be 'available' or 'blocked'"
            })

        if new_status == ScheduleSlot.Status.BLOCKED:
            if slot.status != ScheduleSlot.Status.AVAILABLE:
                return Response(
                    {"error": "Only available slots can be blocked"},
                    status= status.HTTP_400_BAD_REQUEST
                )
            
        if new_status == ScheduleSlot.Status.AVAILABLE:
            if slot.status != ScheduleSlot.Status.BLOCKED:
                return Response(
                    {"error":"Only blocked slots can be available"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
        slot.status = new_status
        slot.save()

        return Response(
            {
                "message":f"Slot updated to {new_status}",
                "slot_id": slot_id,
                "status":slot.status
            },
            status=status.HTTP_200_OK
        )
