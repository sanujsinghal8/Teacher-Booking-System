from rest_framework import serializers
from academics.models import Student, Teacher, Subject, TeacherSubject


class StudentSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only = True)
    grade = serializers.CharField()

    def create(self, validated_data):
        return Student.objects.create(**validated_data)
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class TeacherSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    min_class = serializers.IntegerField()
    max_class = serializers.IntegerField()

    def validate(self, data):
        if data['min_class'] > data['max_class']:
            raise serializers.ValidationError(
                "min_class cannot be greater than max_class"
            )
        return data

    def create(self, validated_data):
        return Teacher.objects.create(**validated_data)
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class SubjectSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField()

    def create(self, validated_data):
        return Subject.objects.create(**validated_data)
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance
    

class TeacherSubjectSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    subject = serializers.PrimaryKeyRelatedField(
        queryset=Subject.objects.all()
    )

    def create(self, validated_data):
        return TeacherSubject.objects.create(**validated_data)
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance