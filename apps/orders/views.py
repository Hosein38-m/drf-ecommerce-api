from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.shortcuts import get_object_or_404
from apps.carts.models import Cart
from apps.accounts.models import Address
from .models import Order, OrderItem
from .serializers import OrderCreateSerializer, OrderSerializer


class CreateOrderView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data, context= {'request': request})
        if serializer.is_valid():
            user = request.user
            shipping_address_id = serializer.validated_data['shipping_address_id']
            address = get_object_or_404(Address, id=shipping_address_id, user=user)
            try:
                cart = Cart.objects.get(user = user)
        
            except Cart.DoesNotExist:
                return Response({"error": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)
            if not cart.items.exists():
                return Response({"error": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)
            try:
                with transaction.atomic():
                    order = Order.objects.create(
                        user=user,
                        shipping_address=address,
                        address_snapshot = address.full_address,
                        postal_code_snapshot =address.postal_code ,
                        receiver_name_snapshot= address.receiver_name , 
                        receiver_phone_snapshot= address.receiver_phone,
                        total_amount=cart.total_price,
                        shipping_cost=50.00,
                    )
                    for item in cart.items.all():
                        product = item.product
                        if product.stock < item.quantity:
                            raise ValueError(f"Not enough stock for product: {product.title}")
                        product.stock -= item.quantity
                        product.save()
                        OrderItem.objects.create(
                                    order=order,
                                    product=product,
                                    product_title=product.title,
                                    price=product.final_price,
                                    quantity=item.quantity
                                )   
                        cart.items.all().delete()
                    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
            except ValueError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return(Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST))


class OrderListView(ListAPIView):
    """
    Returns a list of all orders placed by the authenticated user.
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
class OrderDetailView(RetrieveAPIView):
    """
    Returns the detailed invoice of a specific order using its UUID (order_number).
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'order_number'

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)