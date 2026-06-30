from django.urls import path
from .views import PaymentInitiateAPIView, PaymentCallbackAPIView

app_name = 'payments'

urlpatterns = [
    path('initiate/', PaymentInitiateAPIView.as_view(), name='payment_initiate'),
    path('callback/<uuid:transaction_uuid>/', PaymentCallbackAPIView.as_view(), name='payment_callback'),
]