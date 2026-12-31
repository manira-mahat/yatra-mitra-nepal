from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from destinations.models import Destination, TrekkingRoute
from itineraries.models import Itinerary
from .models import TravelPlan


User = get_user_model()


class TravelPlanApiTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email='travel@example.com',
            full_name='Travel Owner',
            password='StrongPass!2026',
        )
        self.destination = Destination.objects.create(
            name='Ghorepani',
            description='Test',
            district_or_region='Myagdi',
            latitude=28.3991,
            longitude=83.6926,
            elevation=3210,
            difficulty='moderate',
            estimated_duration=5,
            estimated_budget=25000,
            best_season='Autumn',
        )
        self.route = TrekkingRoute.objects.create(
            destination=self.destination,
            name='Poon Hill Route',
            total_distance=25,
            duration=5,
            difficulty='moderate',
        )
        self.itinerary = Itinerary.objects.create(
            owner=self.owner,
            destination=self.destination,
            route=self.route,
            start_date='2026-10-01',
            end_date='2026-10-05',
        )
        self.client = APIClient()
        token = Token.objects.create(user=self.owner)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    def test_owner_can_publish_own_plan(self):
        plan = TravelPlan.objects.create(
            organizer=self.owner,
            destination=self.destination,
            itinerary=self.itinerary,
            start_date='2026-10-01',
            end_date='2026-10-05',
            estimated_budget_per_person=25000,
            maximum_participants=5,
        )
        response = self.client.post(
            f'/api/travel-plans/{plan.id}/publish/',
            {},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        plan.refresh_from_db()
        self.assertEqual(plan.publication_status, 'published')

    def test_date_validation_rejected(self):
        response = self.client.post(
            '/api/travel-plans/',
            {
                'destination': self.destination.id,
                'itinerary': self.itinerary.id,
                'start_date': '2026-10-06',
                'end_date': '2026-10-01',
                'estimated_budget_per_person': 25000,
                'maximum_participants': 5,
            },
            format='json',
        )
        self.assertEqual(response.status_code, 400)
