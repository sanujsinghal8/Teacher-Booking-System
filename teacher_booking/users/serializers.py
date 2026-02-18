from rest_framework import serializers
from .models import User, Role, UserRole
from django.db import transaction
from django.contrib.auth import authenticate


class UserRegistrationSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)

    name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=4)

    roles = serializers.ListField(
        child=serializers.ChoiceField(choices=Role.RoleChoice.choices),
        write_only=True,min_length=1
    )

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value
    # def validate_roles(self, value):
    #     if not value:
    #         raise serializers.ValidationError("At least one role is required")
    #     return value
    
    @transaction.atomic
    def create(self, validated_data):
        roles = validated_data.pop('roles')
        password = validated_data.pop('password')
        user = User.objects.create(
            name=validated_data["name"],
            email=validated_data["email"]
        )
        user.set_password(password)  
        user.save()

        role_name = Role.objects.filter(name__in=roles)
        user_roles = [
            UserRole(user=user, role=role)
            for role in role_name]
        UserRole.objects.bulk_create(user_roles, ignore_conflicts=True)

    # how to optimize and how get_or_create works
        # for role_name in roles:
        #     role = Role.objects.get(name=role_name)
        #     UserRole.objects.get_or_create(
        #         user=user, 
        #         role=role
        #     )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    platform = serializers.ChoiceField(choices=["student","teacher"])

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")
        platform = data.get("platform")
        user = authenticate(
            request=self.context.get("request"),
            email=email,
            password=password
        )

        if not user:
            raise serializers.ValidationError(
                {"detail": "Invalid email or password"}
            )
# check for deleted_at
        if not user.is_active or user.deleted_at:
            raise serializers.ValidationError(
                {"detail": "User account is disabled"}
            )
        
        if not UserRole.objects.filter(
            user=user,
            role__name = platform
        ).exists():
            raise serializers.ValidationError(
                {"error": f"you are not registered as {platform}"}
            )

        data["user"] = user
        return data
