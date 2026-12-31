from rest_framework.routers import DefaultRouter

from .views import (
    ItineraryDayViewSet,
    ItineraryStopViewSet,
    ItineraryViewSet,
)

router = DefaultRouter()
router.register('itineraries', ItineraryViewSet, basename='itinerary')
router.register('itinerary-days', ItineraryDayViewSet, basename='itinerary-day')
router.register('itinerary-stops', ItineraryStopViewSet, basename='itinerary-stop')
urlpatterns = router.urls
