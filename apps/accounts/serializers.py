import re
import datetime
from rest_framework import serializers
from django.utils import timezone
from .models import OTPRequest,Address

class SendOTPSerializers(serializers.Serializer):
    phone_number = serializers.CharField(max_length = 11)

    pattern = r'^09\d{9}$'
    def validate_phone_number(self, value):
        if re.match(self.pattern, value):
            return value
        else:
            raise serializers.ValidationError
        
class AddressSerializer(serializers.ModelSerializer):
    address_type_display = serializers.CharField(source='get_address_type_display', read_only=True)

    class Meta:
        model = Address
        fields = [
            'id', 
            'address_type',
            'address_type_display',
            'full_address', 
            'postal_code', 
            'receiver_name', 
            'receiver_phone', 
            'is_default',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def validate_receiver_phone(self, value):
        if not value.isdigit() or len(value) != 11:
            raise serializers.ValidationError("Receiver phone number must be exactly 11 digits.")
        return value

    def validate_postal_code(self, value):
        if not value.isdigit() or len(value) != 10:
            raise serializers.ValidationError("Postal code must be exactly 10 digits.")
        return value
        
class VerifyOTPSerializer(serializers.Serializer):
    phone_number = serializers.CharField(max_length = 11)
    code = serializers.CharField(max_length = 6)

    def validate(self, attrs):
        phone = attrs.get('phone_number')
        code = attrs.get('code')
        otp_record = OTPRequest.objects.filter(phone_number = phone).last()
        if not otp_record:
            raise serializers.ValidationError("No OTP request found for this phone number.")
        if otp_record.otp_code != code:
            raise serializers.ValidationError("The code is incorrect.")
        if otp_record.created_at + datetime.timedelta(minutes=2) <= timezone.now():
            raise serializers.ValidationError("The OTP code has expired. Please request a new one.")
        otp_record.delete()
        return attrs