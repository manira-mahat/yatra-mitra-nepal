from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        NEW_JOIN_REQUEST = 'new_join_request', 'New join request'
        REQUEST_ACCEPTED = 'request_accepted', 'Request accepted'
        REQUEST_REJECTED = 'request_rejected', 'Request rejected'
        TRIP_UPDATED = 'trip_updated', 'Trip updated'
        TRIP_CANCELLED = 'trip_cancelled', 'Trip cancelled'
        TRIP_COMPLETED = 'trip_completed', 'Trip completed'

    recipient = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    title = models.CharField(max_length=150)
    message = models.TextField()
    notification_type = models.CharField(max_length=30, choices=Type.choices)
    is_read = models.BooleanField(default=False)
    related_object_id = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
