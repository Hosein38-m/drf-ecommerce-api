from django.db import models
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field
from django.db.models import Avg


class Category(models.Model):
    """
    Self-referencing Category model to support multi-level subcategories (Tree structure).
    """
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True)
    parent = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='children'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Brand(models.Model):
    """
    Product Brand information.
    """
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True)
    logo = models.ImageField(upload_to='brands/%Y/%m/', null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Brand"
        verbose_name_plural = "Brands"

    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Main Product model containing core commercial information.
    """
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, allow_unicode=True)
    description = CKEditor5Field("Description", blank = True)
    
    # Pricing & Inventory
    price = models.DecimalField(max_digits=12 ,decimal_places=2) # e.g., 9999999999.99
    discount_price = models.DecimalField(max_digits=12, decimal_places=2,null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    
    is_available = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False) 
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def average_rating(self):
        result = self.reviews.filter(is_approved=True).aggregate(Avg('rating'))
        avg_score = result['rating__avg']
        return round(avg_score, 1) if avg_score is not None else 0.0
    @property
    def reviews_count(self):
        """
        Returns the total number of approved reviews for this product.
        """
        return self.reviews.filter(is_approved=True).count()
    @property
    def final_price(self):
        """Returns the discounted price if available, otherwise the original price."""
        if self.discount_price and self.discount_price < self.price:
            return self.discount_price
        return self.price


class ProductImage(models.Model):
    """
    Supports multiple images for a single product (One-to-Many relation).
    """
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/%Y/%m/')
    is_feature_image = models.BooleanField(default=False) # Main image shown in lists
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Product Image"
        verbose_name_plural = "Product Images"

    def __str__(self):
        return f"Image for {self.product.title}"