from django.core.exceptions import ValidationError
from django.db import models

from destinations.models import Destination, RouteStop, TrekkingRoute


class Itinerary(models.Model):
    owner = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='itineraries',
    )
    destination = models.ForeignKey(Destination, on_delete=models.PROTECT)
    route = models.ForeignKey(TrekkingRoute, on_delete=models.PROTECT)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        ordering = ['-start_date', '-id']
        indexes = [models.Index(fields=['owner', 'start_date'])]

    def clean(self):
        if self.route_id and self.destination_id:
            if self.route.destination_id != self.destination_id:
                raise ValidationError({'route': 'Route must belong to the selected destination.'})
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationError({'end_date': 'End date must not precede start date.'})

    def __str__(self):
        return f'{self.owner.full_name}: {self.destination.name}'


class ItineraryDay(models.Model):
    itinerary = models.ForeignKey(Itinerary, on_delete=models.CASCADE, related_name='days')
    day_number = models.PositiveIntegerField()
    starting_point = models.CharField(max_length=150, blank=True)
    ending_point = models.CharField(max_length=150, blank=True)
    activities = models.TextField(blank=True)
    distance = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    accommodation_notes = models.TextField(blank=True)
    additional_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['day_number']
        constraints = [
            models.UniqueConstraint(
                fields=['itinerary', 'day_number'],
                name='unique_itinerary_day',
            )
        ]


class ItineraryStop(models.Model):
    itinerary_day = models.ForeignKey(
        ItineraryDay,
        on_delete=models.CASCADE,
        related_name='stops',
    )
    route_stop = models.ForeignKey(RouteStop, on_delete=models.PROTECT)
    sequence = models.PositiveIntegerField(default=1)
    visit_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['sequence']
