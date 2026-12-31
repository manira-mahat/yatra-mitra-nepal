import datetime
from django.test import SimpleTestCase, TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

from destinations.models import Destination, TrekkingRoute
from itineraries.models import Itinerary
from travel_plans.models import TravelPlan
from accounts.models import UserProfile

from .algorithms import compatibility_score, date_overlap_score, range_overlap_score


class CompatibilityAlgorithmTests(SimpleTestCase):
    def test_disjoint_dates_score_zero(self):
        score = date_overlap_score(
            datetime.date(2026, 1, 1),
            datetime.date(2026, 1, 5),
            datetime.date(2026, 2, 1),
            datetime.date(2026, 2, 5),
        )
        self.assertEqual(score, 0.0)

    def test_exact_range_has_full_score(self):
        self.assertEqual(range_overlap_score(10000, 30000, 10000, 30000), 1.0)

    def test_budget_range_disjoint_has_zero_score(self):
        self.assertEqual(range_overlap_score(10000, 20000, 30000, 40000), 0.0)

    def test_exact_budget_matches(self):
        self.assertEqual(range_overlap_score(40000, 40000, 40000, 40000), 1.0)

    def test_exact_budget_disjoint(self):
        self.assertEqual(range_overlap_score(30000, 30000, 40000, 40000), 0.0)


class MatchingApiTests(TestCase):
    def setUp(self):
        self.User = get_user_model()
        self.user = self.User.objects.create_user(
            email='match@example.com',
            full_name='Match User',
            password='StrongPass!2026',
        )
        self.profile = UserProfile.objects.create(
            user=self.user,
            trekking_experience='intermediate',
            preferred_budget_min=30000,
            preferred_budget_max=50000,
            preferred_duration_min=5,
            preferred_duration_max=8,
            preferred_travel_start=datetime.date(2026, 10, 1),
            preferred_travel_end=datetime.date(2026, 10, 10),
        )
        self.destination = Destination.objects.create(
            name='Mardi Himal',
            description='Test',
            district_or_region='Annapurna',
            latitude=28.4871,
            longitude=83.9134,
            elevation=4500,
            difficulty='moderate',
            estimated_duration=7,
            estimated_budget=35000,
            best_season='Autumn',
        )
        self.profile.preferred_destination = self.destination
        self.profile.save(update_fields=['preferred_destination'])
        route = TrekkingRoute.objects.create(
            destination=self.destination,
            name='Mardi Route',
            total_distance=35,
            duration=7,
            difficulty='moderate',
        )
        itinerary = Itinerary.objects.create(
            owner=self.user,
            destination=self.destination,
            route=route,
            start_date=datetime.date(2026, 10, 2),
            end_date=datetime.date(2026, 10, 8),
        )
        self.plan = TravelPlan.objects.create(
            organizer=self.user,
            destination=self.destination,
            itinerary=itinerary,
            start_date=datetime.date(2026, 10, 2),
            end_date=datetime.date(2026, 10, 8),
            estimated_budget_per_person=40000,
            required_trekking_experience='intermediate',
            maximum_participants=5,
            publication_status='published',
        )

    def test_matching_detail_returns_breakdown_and_total(self):
        token = Token.objects.create(user=self.user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = client.get(f'/api/matching/{self.plan.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('compatibility_percentage', response.data)
        breakdown = response.data['breakdown']
        self.assertEqual(set(breakdown), {
            'destination', 'dates', 'budget', 'experience', 'duration'
        })
        self.assertGreaterEqual(response.data['compatibility_percentage'], 0)
        self.assertLessEqual(response.data['compatibility_percentage'], 100)
