from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from join_requests.models import TripMember
from notifications.models import Notification

from .models import TravelPlan
from .serializers import TravelPlanSerializer


class IsOrganizerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.organizer_id == request.user.id


class TravelPlanViewSet(viewsets.ModelViewSet):
    serializer_class = TravelPlanSerializer

    def get_queryset(self):
        if self.action in ('list', 'retrieve'):
            return TravelPlan.objects.filter(publication_status='published').select_related(
                'organizer', 'destination', 'itinerary'
            )
        return TravelPlan.objects.filter(organizer=self.request.user).select_related(
            'organizer', 'destination', 'itinerary'
        )

    def get_permissions(self):
        if self.action in ('retrieve', 'list'):
            return [permissions.IsAuthenticated()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [permissions.IsAuthenticated(), IsOrganizerOrReadOnly()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    def perform_update(self, serializer):
        plan = serializer.save()
        for member in TripMember.objects.filter(travel_plan=plan).select_related('user'):
            Notification.objects.get_or_create(
                recipient=member.user,
                notification_type=Notification.Type.TRIP_UPDATED,
                title='Trip updated',
                message=f'{plan.destination.name} has been updated.',
                related_object_id=plan.id,
            )

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        plan = self.get_object()
        if plan.organizer_id != request.user.id:
            return Response({'detail': 'Only the organizer can publish this plan.'}, status=403)
        plan.publication_status = TravelPlan.PublicationStatus.PUBLISHED
        plan.save(update_fields=['publication_status'])
        return Response(TravelPlanSerializer(plan).data)

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        plan = self.get_object()
        if plan.organizer_id != request.user.id:
            return Response({'detail': 'Only the organizer can close this plan.'}, status=403)
        plan.publication_status = TravelPlan.PublicationStatus.CLOSED
        plan.save(update_fields=['publication_status'])
        return Response(TravelPlanSerializer(plan).data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        plan = self.get_object()
        if plan.organizer_id != request.user.id:
            return Response({'detail': 'Only the organizer can cancel this plan.'}, status=403)
        plan.trip_status = TravelPlan.TripStatus.CANCELLED
        plan.save(update_fields=['trip_status'])
        for member in TripMember.objects.filter(travel_plan=plan).select_related('user'):
            Notification.objects.create(
                recipient=member.user,
                title='Trip cancelled',
                message=f'{plan.destination.name} has been cancelled.',
                notification_type=Notification.Type.TRIP_CANCELLED,
                related_object_id=plan.id,
            )
        return Response(TravelPlanSerializer(plan).data)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        plan = self.get_object()
        if plan.organizer_id != request.user.id:
            return Response({'detail': 'Only the organizer can complete this plan.'}, status=403)
        plan.trip_status = TravelPlan.TripStatus.COMPLETED
        plan.save(update_fields=['trip_status'])
        for member in TripMember.objects.filter(travel_plan=plan).select_related('user'):
            Notification.objects.create(
                recipient=member.user,
                title='Trip completed',
                message=f'{plan.destination.name} is complete and eligible for review.',
                notification_type=Notification.Type.TRIP_COMPLETED,
                related_object_id=plan.id,
            )
        return Response(TravelPlanSerializer(plan).data)
