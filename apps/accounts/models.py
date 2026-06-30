from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.core.validators import RegexValidator
from django.conf import settings


class OTPRequest(models.Model):
    phone_number = models.CharField(max_length=11)
    otp_code = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "OTP Request"
        verbose_name_plural = "OTP Requests"

    def __str__(self):
        return f"{self.phone_number} - {self.code}"




class Address(models.Model):
    
    ADDRESS_TYPES = [
        ('home', 'Home'),
        ('work', 'WorkSpace'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='addresses'
    )
    
    address_type = models.CharField(max_length=10, choices=ADDRESS_TYPES, default='home')
    full_address = models.TextField()
    postal_code = models.CharField(max_length=10)
    receiver_name = models.CharField(max_length=255)
    receiver_phone = models.CharField(max_length=11)
    
    is_default = models.BooleanField(default=False)  
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "address"
        verbose_name_plural = "addresses"
    
    def __str__(self):
        return f"{self.get_address_type_display()} - {self.receiver_name}"
    
    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).update(is_default=False)
        super().save(*args, **kwargs)

class UserManager(BaseUserManager):
    """
    Custom manager for User model where phone number is the unique identifier
    for authentication instead of usernames.
    """
    
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('The Phone Number field must be set')
        
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(phone_number, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model for the e-commerce platform.
    Authenticates using phone number instead of username.
    """
    
    phone_regex = RegexValidator(
        regex=r'^09\d{9}$',
        message="Phone number must be entered in the format: '09123456789'. 11 digits allowed."
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=11, unique=True)
    
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True, null=True, unique=True)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False) 
    
    date_joined = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return f"{self.phone_number} - {self.first_name} {self.last_name}"