from django.db import models
from django.conf import settings

class TimestampedModel(models.Model):
    """
    Abstract base model to automatically track creation and update timestamps for all models.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Notification(TimestampedModel):
    """
    Notification model for sending system alerts to users.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.user.username} - {self.title}"


class ContactMessage(TimestampedModel):
    """
    Contact us messages submitted by visitors.
    """
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=50, default='New')

    def __str__(self):
        return f"Message from {self.name} - {self.subject}"