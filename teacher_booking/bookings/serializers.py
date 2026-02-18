from rest_framework import serializers
from bookings.models import Booking
from scheduling.models import ScheduleSlot
from academics.models import Teacher


class BookingCreateSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only = True)
    teacher = serializers.PrimaryKeyRelatedField(
        queryset=Teacher.objects.all(),required=True
    )
    slot = serializers.PrimaryKeyRelatedField(
        queryset=ScheduleSlot.objects.all(),required=True
    )
    description = serializers.CharField(allow_blank=True,required=True)

    def create(self, validated_data):
        return Booking.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

    def validate(self, data):
        slot = data['slot']

        if slot.status != ScheduleSlot.Status.AVAILABLE:
            raise serializers.ValidationError("Slot is not available.")

        if slot.teacher != data['teacher']:
            raise serializers.ValidationError("Slot does not belong to this teacher.")

        return data


class BookingListSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    status = serializers.CharField(read_only=True)

    student_name = serializers.CharField(source='student.user.name', read_only= True)
    teacher_name = serializers.CharField(source='teacher.user.name', read_only= True)
    slot_start = serializers.DateTimeField(source='slot.start_time', read_only=True)
    slot_end = serializers.DateTimeField(source='slot.end_time', read_only=True)

    description = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(source='createdAt', read_only=True)
    
    class Meta:
        model = Booking
        fields = (
            'id',
            'status',
            'student_name',
            'teacher_name',
            'slot_start',
            'slot_end',
            'description',
            'created_at',
        )
        read_only_fields = fields