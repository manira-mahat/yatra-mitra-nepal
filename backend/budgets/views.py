from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from itineraries.models import Itinerary
from .models import Budget, Expense
from .serializers import BudgetSerializer, ExpenseSerializer


class BudgetViewSet(viewsets.ModelViewSet):
    serializer_class = BudgetSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Budget.objects.filter(itinerary__owner=self.request.user).prefetch_related(
            'expenses'
        )

    def perform_create(self, serializer):
        itinerary = serializer.validated_data['itinerary']
        if itinerary.owner_id != self.request.user.id:
            raise permissions.PermissionDenied('Itinerary is not owned by you.')
        budget = serializer.save()
        self.recalculate(budget)

    def recalculate(self, budget):
        total = sum(expense.amount for expense in budget.expenses.all())
        people = budget.number_of_people
        budget.total_estimated_cost = total
        budget.cost_per_person = total // people if people else 0
        budget.save(update_fields=['total_estimated_cost', 'cost_per_person'])

    @action(detail=True, methods=['post'], url_path='recalculate')
    def recalculate_budget(self, request, pk=None):
        budget = self.get_object()
        people = request.data.get('number_of_people', budget.number_of_people)
        if not isinstance(people, int) or people < 1:
            return Response({'number_of_people': 'Must be a positive integer.'}, status=400)
        budget.number_of_people = people
        budget.save(update_fields=['number_of_people'])
        self.recalculate(budget)
        return Response(BudgetSerializer(budget).data)


class BudgetCalculateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        people = request.data.get('number_of_people', 1)
        expenses = request.data.get('expenses', {})
        if not isinstance(people, int) or people < 1:
            return Response({'number_of_people': 'Must be a positive integer.'}, status=400)
        if not isinstance(expenses, dict):
            return Response({'expenses': 'Object is required.'}, status=400)
        total = 0
        for category, amount in expenses.items():
            if amount is None:
                continue
            if not isinstance(amount, (int, float)) or amount < 0:
                return Response(
                    {'expenses': 'Each expense amount must be zero or positive.'},
                    status=400,
                )
            total += amount
        return Response({
            'currency': 'NPR',
            'total_estimated_cost': total,
            'estimated_cost_per_person': total / people,
        })


class ItineraryExpenseView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, itinerary_id):
        itinerary = Itinerary.objects.filter(
            id=itinerary_id,
            owner=request.user,
        ).first()
        if not itinerary:
            return Response({'detail': 'Itinerary not found.'}, status=404)
        budget = getattr(itinerary, 'budget', None)
        if not budget:
            return Response({'expenses': []})
        return Response({
            'budget': BudgetSerializer(budget).data,
            'expenses': ExpenseSerializer(budget.expenses.all(), many=True).data,
        })

    def post(self, request, itinerary_id):
        itinerary = Itinerary.objects.filter(
            id=itinerary_id,
            owner=request.user,
        ).first()
        if not itinerary:
            return Response({'detail': 'Itinerary not found.'}, status=404)
        budget, _ = Budget.objects.get_or_create(
            itinerary=itinerary,
            defaults={'number_of_people': request.data.get('number_of_people', 1)},
        )
        serializer = ExpenseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = serializer.validated_data['category']
        expense, created = Expense.objects.update_or_create(
            budget=budget,
            category=category,
            defaults={
                'amount': serializer.validated_data['amount'],
                'description': serializer.validated_data.get('description', ''),
            },
        )
        total = sum(item.amount for item in budget.expenses.all())
        budget.total_estimated_cost = total
        budget.cost_per_person = total // budget.number_of_people
        budget.save(update_fields=['total_estimated_cost', 'cost_per_person'])
        return Response(ExpenseSerializer(expense).data, status=201 if created else 200)
