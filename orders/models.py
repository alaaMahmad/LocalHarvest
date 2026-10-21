from django.db import models
from django.contrib.auth.models import User
from core.models import TimestampedModel
from farms.models import Farm, Produce

class Order(TimestampedModel):
    """
    Order / Reservation model for produce items with cash on pickup.
    """
    STATUS_CHOICES = (
        ('pending', 'قيد الانتظار'),
        ('confirmed', 'مؤكد'),
        ('ready_for_pickup', 'جاهز للاستلام'),
        ('completed', 'مكتمل'),
        ('cancelled', 'ملغي'),
    )

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='orders')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    pickup_date = models.DateField()
    pickup_time = models.TimeField(blank=True, null=True)
    pickup_location = models.CharField(max_length=255)
    notes = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"طلب رقم #{self.id} - {self.customer.username}"


class OrderItem(TimestampedModel):
    """
    Items included in a specific order.
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    produce = models.ForeignKey(Produce, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} من {self.produce.name} (طلب #{self.order.id})"