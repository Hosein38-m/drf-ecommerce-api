from django.urls import path, include
from .views import sendOTPAPIView, VerifyOTPAPIView, AddressViewSet
from rest_framework.routers import SimpleRouter

app_name = 'accounts'
router = SimpleRouter()
router.register(r'addresses', AddressViewSet, basename='address')
urlpatterns = [
    path('', include(router.urls)),
    path('otp/send/', sendOTPAPIView.as_view(), name='otp_send'),
    path('otp/verify/', VerifyOTPAPIView.as_view(), name='otp_verify'),
]