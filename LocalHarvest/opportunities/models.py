from django.db import models
from django.contrib.auth.models import User
from farms.models import Farm
from core.models import TimestampedModel

class Opportunity(TimestampedModel):
    """
    Agricultural help opportunities (Volunteer or Symbolic Reward).
    """
    TYPE_CHOICES = (
        ('Volunteer', 'Volunteer'),
        ('Symbolic Reward', 'Symbolic Reward'),
    )
    STATUS_CHOICES = (
        ('Open', 'Open'),
        ('Closed', 'Closed'),
        ('Completed', 'Completed'),
    )

    farm = models.ForeignKey(
        Farm,
        on_delete=models.CASCADE,
        related_name='opportunities'
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    opportunity_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    date = models.DateField()
    start_time = models.TimeField()
    duration_hours = models.PositiveIntegerField()
    reward_amount = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    capacity = models.PositiveIntegerField()
    available_slots = models.PositiveIntegerField()
    governorate = models.CharField(max_length=100)
    area = models.CharField(max_length=100)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Open')

    def __str__(self):
        return f"{self.title} - {self.farm.name}"


class OpportunityApplication(TimestampedModel):
    """
    Applications submitted by volunteers/users for agricultural opportunities.
    """
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
        ('Completed', 'Completed'),
    )

    opportunity = models.ForeignKey(
        Opportunity,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    volunteer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='opportunity_applications'
    )
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')
    attendance_status = models.BooleanField(default=False)
    note = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Application by {self.volunteer.username} for {self.opportunity.title}"