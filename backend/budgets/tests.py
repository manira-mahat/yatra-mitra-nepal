from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from destinations.models import Destination, TrekkingRoute
from itineraries.models import Itinerary


User = get_user_model()


class BudgetApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='budget@example.com',
            full_name='Budget User',
            password='StrongPass!2026',
        )
        self.destination = Destination.objects.create(
            name='Budget Trek',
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
            name='Budget Route',
            total_distance=20,
            duration=4,
            difficulty='easy',
        )
        self.itinerary = Itinerary.objects.create(
            owner=self.user,
            destination=self.destination,
            route=self.route,
            start_date='2026-09-01',
            end_date='2026-09-04',
        )
        self.client = APIClient()
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    def test_npr_budget_calculation(self):
        response = self.client.post(
            '/api/budgets/calculate/',
            {
                'number_of_people': 2,
                'expenses': {
                    'transportation': 10000,
                    'food': 6000,
                },
            },
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['currency'], 'NPR')
        self.assertEqual(response.data['total_estimated_cost'], 16000)
        self.assertEqual(response.data['estimated_cost_per_person'], 8000)

    def test_itinerary_expense_endpoint(self):
        response = self.client.post(
            f'/api/itineraries/{self.itinerary.id}/expenses/',
            {
                'category': 'food',
                'amount': 5000,
                'description': 'Meals',
            },
            format='json',
        )
        self.assertIn(response.status_code, (200, 201))
        retrieved = self.client.get(
            f'/api/itineraries/{self.itinerary.id}/expenses/'
        )
        self.assertEqual(retrieved.status_code, 200)
