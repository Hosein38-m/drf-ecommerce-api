import random
from . import models as md
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from .serializers import SendOTPSerializers, VerifyOTPSerializer
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .models import Address
from .serializers import AddressSerializer


class AddressViewSet(ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


USER =get_user_model()

class sendOTPAPIView(APIView):
    def post(self, request):
        serializer = SendOTPSerializers(data = request.data)
        if serializer.is_valid():
            phone = serializer.validated_data['phone_number']
            otp = str(random.randint(1000,9999))
            md.OTPRequest.objects.create(
                phone_number = phone,
                otp_code = otp
            )
            print(f"=== OTP for {phone} is: {otp} ===")
            return Response(
                {"message": "OTP code has been generated and sent."}, 
                status=status.HTTP_200_OK
            )
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class VerifyOTPAPIView(APIView):
    def post(self, request):
        serializer = VerifyOTPSerializer(data = request.data)
        if serializer.is_valid(raise_exception=True):
            phone = serializer.validated_data["phone_number"]
            user, created = USER.objects.get_or_create(phone_number = phone)
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            return Response({
                "message": "Login successful",
                "is_new_user": created,
                "access": access_token,
                "refresh": refresh_token
            }, status=status.HTTP_200_OK)