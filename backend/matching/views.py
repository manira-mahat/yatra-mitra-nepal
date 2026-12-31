from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from travel_plans.models import TravelPlan
from .algorithms import compatibility_score


class MatchingListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = getattr(request.user, 'profile', None)
        if profile is None:
            return Response([])
        plans = TravelPlan.objects.filter(
            publication_status=TravelPlan.PublicationStatus.PUBLISHED,
            trip_status=TravelPlan.TripStatus.UPCOMING,
        ).exclude(organizer=request.user).select_related(
            'destination', 'itinerary'
        )
        results = []
        for plan in plans:
            result = compatibility_score(profile, plan)
            if result is not None:
                results.append({
                    'travel_plan_id': plan.id,
                    'travel_plan': {
                        'id': plan.id,
                        'destination': plan.destination.name,
                        'start_date': plan.start_date,
                        'end_date': plan.end_date,
                        'available_spaces': plan.available_spaces,
                    },
                    'compatibility_percentage': result['total'],
                    'breakdown': result['breakdown'],
                })
        results.sort(key=lambda item: item['compatibility_percentage'], reverse=True)
        return Response(results)


class MatchingDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, travel_plan_id):
        try:
            plan = TravelPlan.objects.select_related(
                'destination', 'itinerary'
            ).get(
                id=travel_plan_id,
                publication_status=TravelPlan.PublicationStatus.PUBLISHED,
                trip_status=TravelPlan.TripStatus.UPCOMING,
            )
        except TravelPlan.DoesNotExist:
            return Response({'detail': 'Published travel plan not found.'}, status=404)
        profile = getattr(request.user, 'profile', None)
        if profile is None:
            return Response({'detail': 'Profile is required.'}, status=400)
        result = compatibility_score(profile, plan)
        if result is None:
            return Response({'detail': 'No date overlap.'}, status=400)
        return Response({
            'travel_plan_id': plan.id,
            'compatibility_percentage': result['total'],
            'breakdown': result['breakdown'],
        })
