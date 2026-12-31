from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from join_requests.models import TripMember
from travel_plans.models import TravelPlan
from travel_plans.serializers import TravelPlanSerializer


class CreatedTripsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        plans = TravelPlan.objects.filter(organizer=request.user)
        return Response(TravelPlanSerializer(plans, many=True).data)


class JoinedTripsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        plans = TravelPlan.objects.filter(members__user=request.user)
        return Response(TravelPlanSerializer(plans, many=True).data)


class TripHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        plans = TravelPlan.objects.filter(
            organizer=request.user,
        ).union(
            TravelPlan.objects.filter(
                members__user=request.user,
                trip_status__in=[
                    TravelPlan.TripStatus.COMPLETED,
                    TravelPlan.TripStatus.CANCELLED,
                ],
            )
        ).filter(
            trip_status__in=[
                TravelPlan.TripStatus.COMPLETED,
                TravelPlan.TripStatus.CANCELLED,
            ]
        )
        return Response(TravelPlanSerializer(plans, many=True).data)
