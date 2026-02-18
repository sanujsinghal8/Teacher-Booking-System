from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from users.models import UserRole

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        roles = UserRole.objects.filter(user= user).values_list('role__name', flat=True)
        token['roles'] = list(roles)
        token['email'] = user.email
        token['name'] = user.name
        return token
    

