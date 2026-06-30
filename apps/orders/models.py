import uuid
from django.db import models
from django.conf import settings
from apps.products.models import Product


class Order(models.Model):
    """
    Main Order model storing the overall transaction information, 
    shipping details, and current status.
    """
    
    STATUS_PENDING = 'pending'
    STATUS_PAID = 'paid'
    STATUS_PROCESSING = 'processing'
    STATUS_SHIPPED = 'shipped'
    STATUS_CANCELED = 'canceled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending Payment'),
        (STATUS_PAID, 'Paid'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_SHIPPED, 'Shipped'),
        (STATUS_CANCELED, 'Canceled'),
    ]

    order_number = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.PROTECT, 
        related_name='orders'
    )
    
    shipping_address = models.ForeignKey('accounts.Address', on_delete=models.PROTECT, related_name='order_address')    
    address_snapshot = models.TextField(help_text="Historical full address text at the purchase time", null=True, blank=True)
    postal_code_snapshot = models.CharField(max_length=10, null=True, blank=True)
    receiver_name_snapshot = models.CharField(max_length=255, null=True, blank=True)
    receiver_phone_snapshot = models.CharField(max_length=11, null=True, blank=True)

    coupon = models.ForeignKey(
        'discounts.Coupon', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='orders'
    )
    coupon_discount_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=0.00,
    )
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    is_paid = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ['-created_at']

    def __str__(self):
        return f"Order {self.order_number} - User: {self.user.phone_number}"


class OrderItem(models.Model):
    """
    Line items for each product included in an order. 
    Snapshots product details to preserve invoice history.
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name='order_items')
    
    product_title = models.CharField(max_length=255, help_text="Historical product title")
    price = models.DecimalField(max_digits=12, decimal_places=2, help_text="Price per unit at purchase time")
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"

    def __str__(self):
        return f"{self.quantity}x {self.product_title} (Order: {self.order.order_number})"
        
    @property
    def subtotal(self):
        """Calculates the total cost for this specific line item."""
        return self.price * self.quantity