from django.db import models


class Report(models.Model):
    class Type(models.TextChoices):
        USER = 'user', 'User'
        TRAVEL_PLAN = 'travel_plan', 'Travel plan'
        REVIEW = 'review', 'Review'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        REVIEWED = 'reviewed', 'Reviewed'
        RESOLVED = 'resolved', 'Resolved'

    reporter = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='reports',
    )
    report_type = models.CharField(max_length=20, choices=Type.choices)
    object_id = models.PositiveIntegerField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
