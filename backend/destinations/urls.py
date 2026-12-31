from rest_framework.routers import DefaultRouter

from .views import DestinationViewSet, RouteStopViewSet, TrekkingRouteViewSet

router = DefaultRouter()
router.register('destinations', DestinationViewSet, basename='destination')
router.register('routes', TrekkingRouteViewSet, basename='route')
router.register('route-stops', RouteStopViewSet, basename='route-stop')
urlpatterns = router.urls
