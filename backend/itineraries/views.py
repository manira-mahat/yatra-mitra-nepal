from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .algorithms import greedy_stop_order
from .models import Itinerary, ItineraryDay, ItineraryStop
from .serializers import (
    ItineraryDaySerializer,
    ItinerarySerializer,
    ItineraryStopSerializer,
)


class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.owner_id == request.user.id


class ItineraryViewSet(viewsets.ModelViewSet):
    serializer_class = ItinerarySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Itinerary.objects.filter(owner=self.request.user).prefetch_related(
            'days__stops'
        )

    def get_permissions(self):
        if self.action in ('retrieve', 'update', 'partial_update', 'destroy'):
            return [permissions.IsAuthenticated(), IsOwner()]
        return super().get_permissions()

    @action(detail=True, methods=['post'], url_path='suggest-stop-order')
    def suggest_stop_order(self, request, pk=None):
        itinerary = self.get_object()
        stop_ids = request.data.get('stop_ids', [])
        start_stop_id = request.data.get('start_stop_id')
        if not isinstance(stop_ids, list):
            return Response({'stop_ids': 'A list is required.'}, status=400)
        start_stop = None
        if start_stop_id:
            from destinations.models import RouteStop
            try:
                start_stop = RouteStop.objects.get(id=start_stop_id)
            except RouteStop.DoesNotExist:
                return Response({'start_stop_id': 'Stop does not exist.'}, status=400)
        try:
            suggested = greedy_stop_order(itinerary.route, start_stop, stop_ids)
        except (ValueError, TypeError) as exc:
            return Response({'detail': str(exc)}, status=400)
        return Response({
            'suggested_stop_ids': [stop.id for stop in suggested],
            'suggested_stops': [
                {'id': stop.id, 'name': stop.name, 'sequence': stop.sequence}
                for stop in suggested
            ],
        })


class ItineraryDayViewSet(viewsets.ModelViewSet):
    serializer_class = ItineraryDaySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ItineraryDay.objects.filter(itinerary__owner=self.request.user)

    def perform_create(self, serializer):
        itinerary_id = self.request.data.get('itinerary')
        itinerary = Itinerary.objects.filter(
            id=itinerary_id,
            owner=self.request.user,
        ).first()
        if not itinerary:
            raise permissions.PermissionDenied('Itinerary is not owned by you.')
        serializer.save(itinerary=itinerary)


class ItineraryStopViewSet(viewsets.ModelViewSet):
    serializer_class = ItineraryStopSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ItineraryStop.objects.filter(
            itinerary_day__itinerary__owner=self.request.user
        )

    def perform_create(self, serializer):
        day_id = self.request.data.get('itinerary_day')
        day = ItineraryDay.objects.filter(
            id=day_id,
            itinerary__owner=self.request.user,
        ).first()
        if not day:
            raise permissions.PermissionDenied('Itinerary day is not owned by you.')
        route_stop = serializer.validated_data['route_stop']
        if route_stop.route_id != day.itinerary.route_id:
            raise serializers.ValidationError({
                'route_stop': 'Stop must belong to the itinerary route.'
            })
        serializer.save(itinerary_day=day)
