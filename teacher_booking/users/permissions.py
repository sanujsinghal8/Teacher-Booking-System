from rest_framework.permissions import BasePermission
from users.models import Role,UserRole

class IsStudent(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        return UserRole.objects.filter(user=request.user,role__name="student").exists()
    
class IsTeacher(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        return UserRole.objects.filter(user=request.user,role__name="teacher").exists()