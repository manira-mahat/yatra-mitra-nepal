from django.db import transaction
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from notifications.models import Notification
from travel_plans.models import TravelPlan
from .models import JoinRequest, TripMember
from .serializers import JoinRequestSerializer


class JoinRequestViewSet(viewsets.ModelViewSet):
    serializer_class = JoinRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def get_queryset(self):
        user = self.request.user
        direction = self.request.query_params.get('direction')
        if direction == 'sent':
            return JoinRequest.objects.filter(requester=user).select_related(
                'travel_plan', 'requester'
            )
        if direction == 'received':
            return JoinRequest.objects.filter(
                travel_plan__organizer=user
            ).select_related('travel_plan', 'requester')
        sent = JoinRequest.objects.filter(requester=user)
        received = JoinRequest.objects.filter(travel_plan__organizer=user)
        return (sent | received).distinct().select_related('travel_plan', 'requester')

    def perform_create(self, serializer):
        plan = serializer.validated_data['travel_plan']
        if plan.organizer_id == self.request.user.id:
            raise PermissionDenied('Organizers cannot join their own trips.')
        if plan.publication_status != TravelPlan.PublicationStatus.PUBLISHED:
            raise PermissionDenied('Requests are allowed only for published trips.')
        if plan.trip_status in (
            TravelPlan.TripStatus.CANCELLED,
            TravelPlan.TripStatus.COMPLETED,
        ):
            raise PermissionDenied('This trip is not available for requests.')
        if plan.available_spaces <= 0:
            raise PermissionDenied('This trip has no available spaces.')
        if JoinRequest.objects.filter(
            travel_plan=plan,
            requester=self.request.user,
            status=JoinRequest.Status.PENDING,
        ).exists():
            raise PermissionDenied('An active join request already exists.')
        join_request = serializer.save(requester=self.request.user)
        Notification.objects.create(
            recipient=plan.organizer,
            title='New join request',
            message=f'{self.request.user.full_name} requested to join {plan.destination.name}.',
            notification_type=Notification.Type.NEW_JOIN_REQUEST,
            related_object_id=join_request.id,
        )

    @action(detail=True, methods=['patch'])
    def accept(self, request, pk=None):
        with transaction.atomic():
            join_request = JoinRequest.objects.select_for_update().select_related(
                'travel_plan', 'requester'
            ).get(pk=pk)
            plan = TravelPlan.objects.select_for_update().get(
                pk=join_request.travel_plan_id
            )
            if plan.organizer_id != request.user.id:
                raise PermissionDenied('Only the organizer can accept requests.')
            if join_request.status != JoinRequest.Status.PENDING:
                raise ValidationError('Only pending requests can be accepted.')
            if plan.publication_status == TravelPlan.PublicationStatus.CLOSED:
                raise ValidationError('Closed trips cannot accept requests.')
            if plan.trip_status in (
                TravelPlan.TripStatus.CANCELLED,
                TravelPlan.TripStatus.COMPLETED,
            ):
                raise ValidationError('Inactive trips cannot accept requests.')
            if plan.current_participants >= plan.maximum_participants:
                raise ValidationError('Trip capacity is full.')
            join_request.status = JoinRequest.Status.ACCEPTED
            join_request.save(update_fields=['status', 'updated_at'])
            TripMember.objects.get_or_create(travel_plan=plan, user=join_request.requester)
            plan.current_participants = TripMember.objects.filter(travel_plan=plan).count()
            plan.save(update_fields=['current_participants'])
            Notification.objects.create(
                recipient=join_request.requester,
                title='Join request accepted',
                message=f'You joined {plan.destination.name}.',
                notification_type=Notification.Type.REQUEST_ACCEPTED,
                related_object_id=plan.id,
            )
        return Response(JoinRequestSerializer(join_request).data)

    @action(detail=True, methods=['patch'])
    def reject(self, request, pk=None):
        join_request = self.get_object()
        if join_request.travel_plan.organizer_id != request.user.id:
            raise PermissionDenied('Only the organizer can reject requests.')
        if join_request.status != JoinRequest.Status.PENDING:
            raise ValidationError('Only pending requests can be rejected.')
        join_request.status = JoinRequest.Status.REJECTED
        join_request.save(update_fields=['status', 'updated_at'])
        Notification.objects.create(
            recipient=join_request.requester,
            title='Join request rejected',
            message=f'Your request for {join_request.travel_plan.destination.name} was rejected.',
            notification_type=Notification.Type.REQUEST_REJECTED,
            related_object_id=join_request.travel_plan_id,
        )
        return Response(JoinRequestSerializer(join_request).data)

    @action(detail=True, methods=['patch'])
    def cancel(self, request, pk=None):
        join_request = self.get_object()
        if join_request.requester_id != request.user.id:
            raise PermissionDenied('Only the requester can cancel a request.')
        if join_request.status != JoinRequest.Status.PENDING:
            raise ValidationError('Only pending requests can be cancelled.')
        join_request.status = JoinRequest.Status.CANCELLED
        join_request.save(update_fields=['status', 'updated_at'])
        return Response(JoinRequestSerializer(join_request).data)
