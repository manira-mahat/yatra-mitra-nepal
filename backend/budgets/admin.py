from django.contrib import admin

from .models import Budget, Expense


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('itinerary', 'number_of_people', 'total_estimated_cost', 'cost_per_person')


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('budget', 'category', 'amount')
