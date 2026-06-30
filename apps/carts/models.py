from django.db import models
from django.conf import settings
from apps.products.models import Product


class Cart(models.Model):
    """
    Main Cart model associated with a specific user.
    Each user can only have one active cart at a time.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cart'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cart"
        verbose_name_plural = "Carts"

    def __str__(self):
        return f"Cart of User: {self.user.phone_number}"

    @property
    def total_price(self):
        """Calculates the total price of all items currently in the cart."""
        return sum(item.subtotal for item in self.items.all())

    @property
    def items_count(self):
        """Returns total quantity of items in the cart."""
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    """
    Line items inside the cart linking a product and its quantity.
    """
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cart Item"
        verbose_name_plural = "Cart Items"
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.quantity}x {self.product.title} in Cart"

    @property
    def subtotal(self):
        """Calculates the cost of this item based on the product's current final price."""
        return self.product.final_price * self.quantity