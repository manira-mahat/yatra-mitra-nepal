from django.urls import path

from .views import MatchingDetailView, MatchingListView

urlpatterns = [
    path('', MatchingListView.as_view(), name='matching-list'),
    path('<int:travel_plan_id>/', MatchingDetailView.as_view(), name='matching-detail'),
]
