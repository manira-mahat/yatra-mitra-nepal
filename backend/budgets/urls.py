from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import BudgetCalculateView, BudgetViewSet, ItineraryExpenseView

router = DefaultRouter()
router.register('budgets', BudgetViewSet, basename='budget')
urlpatterns = router.urls + [
    path('calculate/', BudgetCalculateView.as_view(), name='budget-calculate'),
]
