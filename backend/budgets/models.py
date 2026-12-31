from django.core.validators import MinValueValidator
from django.db import models

from itineraries.models import Itinerary


class Budget(models.Model):
    itinerary = models.OneToOneField(
        Itinerary,
        on_delete=models.CASCADE,
        related_name='budget',
    )
    number_of_people = models.PositiveIntegerField(default=1)
    total_estimated_cost = models.PositiveIntegerField(default=0)
    cost_per_person = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f'{self.itinerary.destination.name} Budget'


class Expense(models.Model):
    class Category(models.TextChoices):
        TRANSPORTATION = 'transportation', 'Transportation'
        ACCOMMODATION = 'accommodation', 'Accommodation'
        FOOD = 'food', 'Food'
        PERMITS = 'permits', 'Permits'
        GUIDE_PORTER = 'guide_porter', 'Guide and porter'
        MISCELLANEOUS = 'miscellaneous', 'Miscellaneous'

    budget = models.ForeignKey(Budget, on_delete=models.CASCADE, related_name='expenses')
    category = models.CharField(max_length=30, choices=Category.choices)
    amount = models.PositiveIntegerField(validators=[MinValueValidator(0)])
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['budget', 'category'],
                name='unique_budget_expense_category',
            )
        ]
