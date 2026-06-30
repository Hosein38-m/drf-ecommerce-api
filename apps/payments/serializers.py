from rest_framework import serializers
from .models import Payment

class PaymentInitiateSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(required=True)
    gateway = serializers.ChoiceField(choices=Payment.GATEWAY_CHOICES, default=Payment.GATEWAY_ZARINPAL)