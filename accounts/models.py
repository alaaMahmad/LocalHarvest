from django.db import models
from django.contrib.auth.models import User
from core.models import TimestampedModel

class UserProfile(TimestampedModel):
    """
    User profile extension to manage user roles (Customer, Farmer, Admin) and details.
    """
    ROLE_CHOICES = (
        ('customer', 'Customer'),
        ('farmer', 'Farmer'),
        ('admin', 'Admin'),
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=20, blank=True, null=True)
    location = models.CharField(max_length=150, blank=True, null=True)
    is_approved_farmer = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"