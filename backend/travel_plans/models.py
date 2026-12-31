from django.core.exceptions import ValidationError
from django.db import models

from destinations.models import Destination
from itineraries.models import Itinerary


class TravelPlan(models.Model):
    class PublicationStatus(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'
        CLOSED = 'closed', 'Closed'

    class TripStatus(models.TextChoices):
        UPCOMING = 'upcoming', 'Upcoming'
        ONGOING = 'ongoing', 'Ongoing'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    organizer = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='organized_travel_plans',
    )
    destination = models.ForeignKey(Destination, on_delete=models.PROTECT)
    itinerary = models.ForeignKey(
        Itinerary,
        on_delete=models.PROTECT,
        related_name='travel_plans',
    )
    start_date = models.DateField()
    end_date = models.DateField()
    estimated_budget_per_person = models.PositiveIntegerField()
    required_trekking_experience = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
        ],
        default='beginner',
    )
    maximum_participants = models.PositiveIntegerField()
    current_participants = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    trip_status = models.CharField(
        max_length=20,
        choices=TripStatus.choices,
        default=TripStatus.UPCOMING,
    )

    class Meta:
        ordering = ['start_date', '-id']
        indexes = [
            models.Index(fields=['publication_status', 'trip_status']),
            models.Index(fields=['destination', 'start_date']),
        ]

    @property
    def available_spaces(self):
        return max(self.maximum_participants - self.current_participants, 0)

    def clean(self):
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationError({'end_date': 'End date must not precede start date.'})
        if self.maximum_participants < 1:
            raise ValidationError({'maximum_participants': 'At least one participant slot is required.'})
        if self.current_participants > self.maximum_participants:
            raise ValidationError({'current_participants': 'Participant count cannot exceed capacity.'})
        if self.itinerary_id and self.organizer_id:
            if self.itinerary.owner_id != self.organizer_id:
                raise ValidationError({'itinerary': 'Itinerary must belong to the organizer.'})
        if self.itinerary_id and self.destination_id:
            if self.itinerary.destination_id != self.destination_id:
                raise ValidationError({'destination': 'Destination must match the itinerary.'})
