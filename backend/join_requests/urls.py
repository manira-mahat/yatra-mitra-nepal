from rest_framework.routers import DefaultRouter

from .views import JoinRequestViewSet

router = DefaultRouter()
router.register('join-requests', JoinRequestViewSet, basename='join-request')
urlpatterns = router.urls
