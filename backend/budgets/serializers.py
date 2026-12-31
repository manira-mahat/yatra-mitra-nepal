from rest_framework import serializers

from .models import Budget, Expense


class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = ['id', 'category', 'amount', 'description']


class BudgetSerializer(serializers.ModelSerializer):
    expenses = ExpenseSerializer(many=True, required=False)

    class Meta:
        model = Budget
        fields = [
            'id', 'itinerary', 'number_of_people',
            'total_estimated_cost', 'cost_per_person', 'expenses',
        ]
        read_only_fields = ['total_estimated_cost', 'cost_per_person']
