from rest_framework import serializers
from decimal import Decimal
from .models import Order,OrderItem
from apps.accounts.serializers import AddressSerializer
from apps.accounts.models import Address

class OrderItemSerializer(serializers.ModelSerializer):
     subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only = True)

     class Meta:
          model = OrderItem
          fields = ['id', 'product', 'product_title', 'price', 'quantity', 'subtotal']
          read_only_fields = ['product_title', 'price']


class OrderSerializer(serializers.ModelSerializer):
    shipping_address_detail = AddressSerializer(source='shipping_address', read_only=True)
    user_phone = serializers.CharField(source='user.phone_number', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    final_amount = serializers.SerializerMethodField()
    items = OrderItemSerializer(many=True, read_only=True)
    class Meta:
         model = Order
         fields = [
            'id',
            'order_number',
            'user_phone',
            'status',
            'status_display',
            'is_paid',
            
            'shipping_address',
            'shipping_address_detail',
            'address_snapshot',         
            'postal_code_snapshot',     
            'receiver_name_snapshot',   
            'receiver_phone_snapshot',
            'total_amount',
            'shipping_cost',
            'final_amount', 
            'items',
            'created_at',
            'updated_at',
        ]
    read_only_fields = ['order_number', 'created_at', 'updated_at', 'is_paid']
    def get_final_amount(self, obj):
         shipping_cost = Decimal(str(obj.shipping_cost)) if obj.shipping_cost else Decimal('0.00')
         return obj.total_amount + shipping_cost - obj.coupon_discount_amount
    

class OrderCreateSerializer(serializers.Serializer):
    shipping_address_id = serializers.IntegerField()

    def validate_shipping_address_id(self, value):
        user = self.context['request'].user
        
        if not Address.objects.filter(id=value, user=user).exists():
            raise serializers.ValidationError("This address does not belong to your account or does not exist.")
        return value
    
class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    admin_note = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = Order
        fields = ['status', 'admin_note', 'updated_at']
        read_only_fields = ['updated_at']
    def validate_admin_note(self, value):
        if len(value) < 5:
            raise serializers.ValidationError("note must be least 5 digit")
        return value