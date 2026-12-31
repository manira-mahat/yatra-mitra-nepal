from django.urls import path

from .my_trips_views import CreatedTripsView, JoinedTripsView, TripHistoryView

urlpatterns = [
    path('created/', CreatedTripsView.as_view(), name='created-trips'),
    path('joined/', JoinedTripsView.as_view(), name='joined-trips'),
    path('history/', TripHistoryView.as_view(), name='trip-history'),
]
