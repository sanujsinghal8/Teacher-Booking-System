# from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from users.serializers import UserRegistrationSerializer,LoginSerializer
# from rest_framework_simplejwt.tokens import RefreshToken
from users.tokens import CustomTokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

class UserRegistrationAPIView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "User registered successfully"},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

# class CustomTokenObtainPairView(TokenObtainPairView):
#     serializer_class = CustomTokenObtainPairSerializer

class LoginAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(
            data=request.data,
            context={"request": request}
        )
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "message": "Login failed",
                    "errors": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = serializer.validated_data["user"]
        platform = serializer.validated_data["platform"]
        refresh = CustomTokenObtainPairSerializer.get_token(user)
        refresh["active_role"] = platform

        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "active_role": platform
            },
            status=status.HTTP_200_OK
        )

    