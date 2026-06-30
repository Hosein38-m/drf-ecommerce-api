from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal

class Coupon(models.Model):
    """
    Stores discount coupons that can be applied to orders.
    Supports both percentage and fixed amount discount types.
    """
    
    TYPE_PERCENTAGE = 'percentage'
    TYPE_FIXED = 'fixed'

    TYPE_CHOICES = [
        (TYPE_PERCENTAGE, 'Percentage (%)'),
        (TYPE_FIXED, 'Fixed Amount'),
    ]

    code = models.CharField(max_length=50, unique=True, db_index=True)
    
    discount_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_PERCENTAGE)
    
    value = models.DecimalField(max_digits=10, decimal_places=2)
    
    max_discount_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        null=True, 
        blank=True, 
        help_text="Maximum ceiling for percentage discounts (e.g., max 50$ discount)."
    )
    min_order_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=0.00,
        help_text="Minimum order total required to use this coupon."
    )
    
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    max_uses = models.PositiveIntegerField(
        null=True, 
        blank=True, 
        help_text="Total number of times this coupon can be used across the whole platform."
    )
    max_uses_per_user = models.PositiveIntegerField(
        default=1, 
        help_text="How many times a single user can use this coupon."
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Coupon"
        verbose_name_plural = "Coupons"

    def __str__(self):
        return f"{self.code} ({self.discount_type}: {self.value})"
    def validate_and_calculate_discount(self, user, order_total_amount):
        """
        Validates the coupon against all business constraints 
        and returns the calculated discount amount.
        """
        now = timezone.now()
        
        if not self.is_active:
            raise ValidationError("This coupon is no longer active.")
            
        if not (self.valid_from <= now <= self.valid_to):
            raise ValidationError("This coupon has expired or is not yet valid.")
            
        if order_total_amount < self.min_order_amount:
            raise ValidationError(f"Minimum order total of {self.min_order_amount} is required for this coupon.")
            
        if self.max_uses and self.usages.count() >= self.max_uses:
            raise ValidationError("This coupon usage limit has been reached.")
            
        user_usages_count = self.usages.filter(user=user).count()
        if user_usages_count >= self.max_uses_per_user:
            raise ValidationError("You have already reached the maximum usage limit for this coupon.")

        if self.discount_type == self.TYPE_FIXED:
            discount_amount = self.value
        else: 
            discount_amount = order_total_amount * (self.value / Decimal('100.00'))
            if self.max_discount_amount and discount_amount > self.max_discount_amount:
                discount_amount = self.max_discount_amount
                
        return min(discount_amount, order_total_amount)

class CouponUsage(models.Model):
    """
    Tracks which user used which coupon on which order.
    Essential for enforcing 'max_uses_per_user' constraints.
    """
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='coupon_usages')
    order = models.OneToOneField('orders.Order', on_delete=models.CASCADE, related_name='coupon_usage')
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Coupon Usage"
        verbose_name_plural = "Coupon Usages"

    def __str__(self):
        return f"{self.user.phone_number} used {self.coupon.code}"