from rest_framework import permissions, viewsets
from rest_framework.exceptions import ValidationError

from join_requests.models import TripMember
from travel_plans.models import TravelPlan
from .models import Review
from .serializers import ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    http_method_names = ['get', 'post', 'head', 'options']

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = Review.objects.select_related('travel_plan', 'reviewer')
        plan_id = self.request.query_params.get('travel_plan')
        if plan_id:
            queryset = queryset.filter(travel_plan_id=plan_id)
        return queryset

    def perform_create(self, serializer):
        plan = serializer.validated_data['travel_plan']
        if plan.trip_status != TravelPlan.TripStatus.COMPLETED:
            raise ValidationError({'travel_plan': 'Only completed trips can be reviewed.'})
        if not TripMember.objects.filter(travel_plan=plan, user=self.request.user).exists():
            raise ValidationError({
                'travel_plan': 'Only confirmed participants can review this trip.'
            })
        if Review.objects.filter(travel_plan=plan, reviewer=self.request.user).exists():
            raise ValidationError({'travel_plan': 'You have already reviewed this trip.'})
        serializer.save(reviewer=self.request.user)
