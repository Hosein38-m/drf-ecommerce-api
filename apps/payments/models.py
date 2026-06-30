import uuid
from django.db import models
from django.conf import settings
from apps.orders.models import Order


class Payment(models.Model):
    """
    Stores financial transactions linked to orders.
    Tracks successful, failed, or pending payments from any bank gateway.
    """

    GATEWAY_ZARINPAL = 'zarinpal'
    GATEWAY_IDPAY = 'idpay'
    GATEWAY_MELLAT = 'mellat'

    GATEWAY_CHOICES = [
        (GATEWAY_ZARINPAL, 'ZarinPal'),
        (GATEWAY_IDPAY, 'IDPay'),
        (GATEWAY_MELLAT, 'Mellat Bank'),
    ]

    STATUS_PENDING = 'pending'
    STATUS_SUCCESS = 'success'
    STATUS_FAILED = 'failed'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_SUCCESS, 'Success'),
        (STATUS_FAILED, 'Failed'),
    ]

    # Unique local transaction token for secure callback matching (e.g., /payments/callback/<uuid>/)
    transaction_uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    # Relations
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='payments')
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='payments')
    
    # Financial details
    amount = models.DecimalField(max_digits=12, decimal_places=2, help_text="Amount sent to the gateway")
    gateway = models.CharField(max_length=20, choices=GATEWAY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    
    # Gateway Tracking Identifiers (Crucial for banking reconciliation)
    authority = models.CharField(
        max_length=255, 
        blank=True, 
        null=True, 
        db_index=True,
        help_text="The unique token received from the gateway to initiate payment."
    )
    ref_id = models.CharField(
        max_length=255, 
        blank=True, 
        null=True, 
        unique=True,
        help_text="The reference ID returned by the bank after a successful transaction."
    )
    
    # Logs for debugging
    gateway_raw_response = models.JSONField(
        blank=True, 
        null=True, 
        help_text="Stores the exact raw response received from the bank for debugging purposes."
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Payment"
        verbose_name_plural = "Payments"
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment {self.transaction_uuid} - Order: {self.order.order_number} - Status: {self.status}"