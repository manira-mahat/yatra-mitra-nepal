from rest_framework.routers import DefaultRouter

from .views import TravelPlanViewSet

router = DefaultRouter()
router.register('travel-plans', TravelPlanViewSet, basename='travel-plan')
urlpatterns = router.urls
