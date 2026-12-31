from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Destination(models.Model):
    class Difficulty(models.TextChoices):
        EASY = 'easy', 'Easy'
        MODERATE = 'moderate', 'Moderate'
        CHALLENGING = 'challenging', 'Challenging'
        DIFFICULT = 'difficult', 'Difficult'

    name = models.CharField(max_length=150, unique=True)
    description = models.TextField()
    district_or_region = models.CharField(max_length=150)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    elevation = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=20, choices=Difficulty.choices)
    estimated_duration = models.PositiveIntegerField(help_text='Days')
    estimated_budget = models.PositiveIntegerField(help_text='NPR')
    best_season = models.CharField(max_length=100)
    preparation_tips = models.TextField(blank=True)
    image = models.URLField(blank=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['district_or_region']),
            models.Index(fields=['difficulty']),
            models.Index(fields=['estimated_budget']),
        ]

    def clean(self):
        if not -90 <= float(self.latitude) <= 90:
            raise ValidationError({'latitude': 'Latitude must be between -90 and 90.'})
        if not -180 <= float(self.longitude) <= 180:
            raise ValidationError({'longitude': 'Longitude must be between -180 and 180.'})

    def __str__(self):
        return self.name


class TrekkingRoute(models.Model):
    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        related_name='routes',
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    total_distance = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    duration = models.PositiveIntegerField(help_text='Days')
    difficulty = models.CharField(max_length=20, choices=Destination.Difficulty.choices)

    class Meta:
        unique_together = ('destination', 'name')

    def __str__(self):
        return f'{self.destination.name}: {self.name}'


class RouteStop(models.Model):
    route = models.ForeignKey(TrekkingRoute, on_delete=models.CASCADE, related_name='stops')
    name = models.CharField(max_length=150)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    elevation = models.PositiveIntegerField()
    description = models.TextField(blank=True)
    sequence = models.PositiveIntegerField()
    distance_from_previous = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        ordering = ['sequence']
        constraints = [
            models.UniqueConstraint(
                fields=['route', 'sequence'],
                name='unique_route_stop_sequence',
            )
        ]

    def clean(self):
        if not -90 <= float(self.latitude) <= 90:
            raise ValidationError({'latitude': 'Latitude must be between -90 and 90.'})
        if not -180 <= float(self.longitude) <= 180:
            raise ValidationError({'longitude': 'Longitude must be between -180 and 180.'})

    def __str__(self):
        return f'{self.sequence}. {self.name}'
