from django.contrib.auth import get_user_model
from django.test import TestCase

from destinations.models import Destination, TrekkingRoute
from itineraries.models import Itinerary
from join_requests.models import TripMember
from travel_plans.models import TravelPlan
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from .models import Review


User = get_user_model()


class ReviewEligibilityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='review@example.com',
            full_name='Reviewer',
            password='StrongPass!2026',
        )
        self.destination = Destination.objects.create(
            name='Review Trek',
            description='Test',
            district_or_region='Test',
            latitude=28,
            longitude=84,
            elevation=3000,
            difficulty='easy',
            estimated_duration=4,
            estimated_budget=15000,
            best_season='Autumn',
        )
        self.route = TrekkingRoute.objects.create(
            destination=self.destination,
            name='Review Route',
            total_distance=20,
            duration=4,
            difficulty='easy',
        )
        self.itinerary = Itinerary.objects.create(
            owner=self.user,
            destination=self.destination,
            route=self.route,
            start_date='2026-01-01',
            end_date='2026-01-04',
        )
        self.plan = TravelPlan.objects.create(
            organizer=self.user,
            destination=self.destination,
            itinerary=self.itinerary,
            start_date='2026-01-01',
            end_date='2026-01-04',
            estimated_budget_per_person=15000,
            maximum_participants=3,
            trip_status='completed',
        )
        TripMember.objects.create(travel_plan=self.plan, user=self.user)

    def test_confirmed_participant_is_eligible_model_membership(self):
        self.assertTrue(
            TripMember.objects.filter(
                travel_plan=self.plan,
                user=self.user,
            ).exists()
        )

    def test_api_rejects_duplicate_review(self):
        Review.objects.create(
            travel_plan=self.plan,
            reviewer=self.user,
            rating=5,
            feedback='Excellent',
        )
        token = Token.objects.create(user=self.user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = client.post(
            '/api/reviews/',
            {
                'travel_plan': self.plan.id,
                'rating': 4,
                'feedback': 'Duplicate',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 400)
