from rest_framework import serializers
from scheduling.models import TeacherAvailabilityWindow,ScheduleSlot


class TeacherAvailabilityWindowSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    # days = serializers.ListField(
    #     child = serializers.IntegerField(min_value=0, max_value=6),
    #     required=True)

    days = serializers.IntegerField(required=True)
    start_time = serializers.TimeField(required=True)
    end_time = serializers.TimeField(required=True)
    duration = serializers.IntegerField(required=True,min_value=1)

    def validate(self, data):
        if data["start_time"] >= data["end_time"]:
            raise serializers.ValidationError(
                {"end_time": "end time must be after start time"})
        return data

    def create(self, validated_data):
        return TeacherAvailabilityWindow.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for data, value in validated_data.items():
            setattr(instance, data, value)
        instance.save()
        return instance


class ScheduleSlotSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    status = serializers.CharField(read_only=True)

    def validate(self, data):
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        if start_time >= end_time:
            raise serializers.ValidationError(
                "start_time must be before end_time."
            )
        return data

    def create(self, validated_data):
        return ScheduleSlot.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for data, value in validated_data.items():
            setattr(instance, data, value)
        instance.save()
        return instance