from django.db import models
from django.contrib.auth.models import User
from core.models import TimestampedModel

class Farm(TimestampedModel):
    """
    Farm profile managed by an approved farmer.
    """
    farmer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='farms'
    )
    name = models.CharField(max_length=150)
    description = models.TextField()
    governorate = models.CharField(max_length=100)
    area = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    image = models.ImageField(upload_to='farms/', blank=True, null=True)
    image_attribution = models.CharField(max_length=255, blank=True)
    image_source_url = models.URLField(max_length=500, blank=True)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Produce(TimestampedModel):
    """
    Agricultural produce items listed by farms.
    """
    farm = models.ForeignKey(
        Farm,
        on_delete=models.CASCADE,
        related_name='produce_items'
    )
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    unit = models.CharField(max_length=50, default='kg')
    available_quantity = models.PositiveIntegerField()
    season = models.CharField(max_length=100)
    harvest_date = models.DateField(blank=True, null=True)
    image = models.ImageField(upload_to='produce/', blank=True, null=True)
    image_attribution = models.CharField(max_length=255, blank=True)
    image_license = models.CharField(max_length=100, blank=True)
    image_source_url = models.URLField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.farm.name})"
