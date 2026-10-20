from django.db import models
from django.contrib.auth.models import User
from farms.models import Farm, Produce
from core.models import TimestampedModel

class Order(TimestampedModel):
    """
    Customer reservation and order model (Cash on pickup).
    """
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Ready for Pickup', 'Ready for Pickup'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders'
    )
    farm = models.ForeignKey(
        Farm,
        on_delete=models.CASCADE,
        related_name='orders'
    )
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    pickup_date = models.DateField()
    pickup_location = models.CharField(max_length=255)
    notes = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"Order #{self.id} - {self.customer.username}"


class OrderItem(TimestampedModel):
    """
    Individual items inside a specific order.
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    produce = models.ForeignKey(
        Produce,
        on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} of {self.produce.name} in Order #{self.order.id}"


class Review(TimestampedModel):
    """
    Customer reviews and ratings for farms or produce.
    """
    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    farm = models.ForeignKey(
        Farm,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    produce = models.ForeignKey(
        Produce,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='reviews'
    )
    order = models.ForeignKey(
        Order,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='reviews'
    )
    rating = models.PositiveIntegerField(default=5)
    comment = models.TextField()

    def __str__(self):
        return f"Review by {self.reviewer.username} - {self.rating} Stars"
