# apps/payments/views.py
import requests
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from apps.orders.models import Order
from apps.discounts.models import CouponUsage
from .models import Payment
from .serializers import PaymentInitiateSerializer

class PaymentInitiateAPIView(APIView):
    """
    API View to initiate a payment transaction and get the gateway redirect URL.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = PaymentInitiateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        order_id = serializer.validated_data['order_id']
        gateway = serializer.validated_data['gateway']
        
        order = get_object_or_404(Order, id=order_id, user=request.user, status='pending')
        
        final_payable_amount = order.total_amount + order.shipping_cost - order.coupon_discount_amount

        payment = Payment.objects.create(
            user=request.user,
            order=order,
            amount=final_payable_amount,
            gateway=gateway,
            status=Payment.STATUS_PENDING
        )

        callback_url = f"http://127.0.0.1:8000/api/v1/payments/callback/{payment.transaction_uuid}/"

        # Note: This is a placeholder for real sandbox/production gateway integration (e.g., ZarinPal request)
        # For demonstration, we simulate a successful authority token generation from a gateway
        simulated_authority = f"auth_{payment.transaction_uuid}"
        
        payment.authority = simulated_authority
        payment.save()

        # In production, you would redirect to: f"https://www.zarinpal.com/pg/StartPay/{payment.authority}"
        # For our REST API test, we return the simulation redirect link and transaction details
        return Response({
            "message": "Payment initiated successfully.",
            "transaction_uuid": payment.transaction_uuid,
            "payable_amount": str(final_payable_amount),
            "redirect_url": f"http://127.0.0.1:8000/api/v1/payments/callback/{payment.transaction_uuid}/?Status=OK"
        }, status=status.HTTP_200_OK)


class PaymentCallbackAPIView(APIView):
    """
    API View acting as the bank gateway callback handler.
    Validates transaction results and updates order/coupon structures.
    """
    # Callback is typically accessed by the user's browser redirecting from the bank
    permission_classes = [] 

    def get(self, request, transaction_uuid, *args, **kwargs):
        payment = get_object_or_404(Payment, transaction_uuid=transaction_uuid, status=Payment.STATUS_PENDING)
        order = payment.order
        
        gateway_status = request.query_params.get('Status')
        
        payment.gateway_raw_response = request.query_params
        
        if gateway_status == 'OK':
            # Note: In production, you MUST execute a POST request to the gateway's verify endpoint here.
            # E.g., requests.post('.../Verification.json', data={MerchantID, Authority, Amount})
            
            # Simulate a successful verification and a generated reference ID from the bank
            simulated_ref_id = f"ref_{payment.transaction_uuid.hex[:12]}"
            
            # Update payment transaction
            payment.status = Payment.STATUS_SUCCESS
            payment.ref_id = simulated_ref_id
            payment.save()
            
            # Update order status to Processing (meaning paid and awaiting shipment)
            order.is_paid = True
            order.status = 'processing' # updates from 'pending'
            order.save()
            
            # Record Coupon Usage if a coupon was successfully tied to this order
            if order.coupon:
                CouponUsage.objects.get_or_create(
                    coupon=order.coupon,
                    user=order.user,
                    order=order
                )
                
            return Response({
                "status": "success",
                "message": "Payment verified and completed successfully.",
                "reference_id": payment.ref_id
            }, status=status.HTTP_200_OK)
            
        else:
            # Payment failed or was canceled by the user
            payment.status = Payment.STATUS_FAILED
            payment.save()
            
            return Response({
                "status": "failed",
                "message": "Payment transaction failed or was canceled by the user."
            }, status=status.HTTP_400_BAD_REQUEST)