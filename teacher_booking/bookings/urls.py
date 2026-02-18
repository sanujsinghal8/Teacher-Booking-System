from django.urls import path
from bookings.views import (
    BookingCreateAPIView,
    BookingListAPiView,
    BookingUpdateStatusAPIView,
    OverviewBookingAPIView
)

urlpatterns = [
    path('create/', BookingCreateAPIView.as_view()),
    path('<int:booking_id>/update/' , BookingUpdateStatusAPIView.as_view()),
    path('overview/',OverviewBookingAPIView.as_view()),
    path('my/', BookingListAPiView.as_view(), name='my-bookings'),
]