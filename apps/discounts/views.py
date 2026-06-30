# apps/coupons/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from apps.orders.models import Order
from .models import Coupon

class ApplyCouponView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        code = request.data.get('code', '').strip()
        order_id = request.data.get('order_id') 
        
        if not code or not order_id:
            return Response(
                {"error": "Both coupon code and order_id are required."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        coupon = get_object_or_404(Coupon, code__iexact=code)
        order = get_object_or_404(Order, id=order_id, user=request.user, status='pending')

        try:
            # Validate and calculate using the model method
            discount = coupon.validate_and_calculate_discount(request.user, order.total_amount)
            
            # Apply to order
            order.coupon = coupon
            order.coupon_discount_amount = discount
            order.save()
            
            return Response({
                "message": "Coupon applied successfully.",
                "discount_amount": str(discount),
                "final_amount": str(order.total_amount + order.shipping_cost - discount)
            }, status=status.HTTP_200_OK)
            
        except ValidationError as e:
            return Response({"error": e.message}, status=status.HTTP_400_BAD_REQUEST)