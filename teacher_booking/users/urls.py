from django.urls import path
from .views import UserRegistrationAPIView,LoginAPIView
# from .views import LoginAPIView

urlpatterns = [
    path('register/', UserRegistrationAPIView.as_view(), name='register'),
    path('login/', LoginAPIView.as_view(), name='jwt-login'),
    # path('login/', LoginAPIView.as_view(), name='token_obtain_pair'),
    # path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
