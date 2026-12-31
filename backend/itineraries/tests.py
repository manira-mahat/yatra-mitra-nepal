from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from destinations.models import Destination, RouteStop, TrekkingRoute
from .algorithms import greedy_stop_order
from .models import Itinerary


User = get_user_model()


class GreedyAlgorithmTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name='Test Trek',
            description='Test',
            district_or_region='Test',
            latitude=28,
            longitude=84,
            elevation=3000,
            difficulty='moderate',
            estimated_duration=5,
            estimated_budget=20000,
            best_season='Autumn',
        )
        self.route = TrekkingRoute.objects.create(
            destination=self.destination,
            name='Test Route',
            total_distance=20,
            duration=5,
            difficulty='moderate',
        )
        self.stops = [
            RouteStop.objects.create(
                route=self.route,
                name=f'Stop {sequence}',
                latitude=28 + sequence * 0.01,
                longitude=84,
                elevation=2000 + sequence * 100,
                sequence=sequence,
            )
            for sequence in range(1, 4)
        ]

    def test_greedy_order_is_sequential(self):
        result = greedy_stop_order(
            self.route,
            self.stops[0],
            [stop.id for stop in self.stops],
        )
        self.assertEqual([stop.sequence for stop in result], [1, 2, 3])

    def test_stop_from_another_route_is_rejected(self):
        other_route = TrekkingRoute.objects.create(
            destination=self.destination,
            name='Other Route',
            total_distance=10,
            duration=3,
            difficulty='easy',
        )
        other_stop = RouteStop.objects.create(
            route=other_route,
            name='Other',
            latitude=29,
            longitude=84,
            elevation=1000,
            sequence=1,
        )
        with self.assertRaises(ValueError):
            greedy_stop_order(self.route, self.stops[0], [other_stop.id])


class ItineraryPermissionTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email='owner@example.com',
            full_name='Owner',
            password='StrongPass!2026',
        )
        self.other = User.objects.create_user(
            email='other@example.com',
            full_name='Other',
            password='StrongPass!2026',
        )
        self.destination = Destination.objects.create(
            name='Mardi',
            description='Test',
            district_or_region='Annapurna',
            latitude=28.4871,
            longitude=83.9134,
            elevation=4500,
            difficulty='moderate',
            estimated_duration=7,
            estimated_budget=35000,
            best_season='Spring',
        )
        self.route = TrekkingRoute.objects.create(
            destination=self.destination,
            name='Mardi Route',
            total_distance=30,
            duration=7,
            difficulty='moderate',
        )
        self.itinerary = Itinerary.objects.create(
            owner=self.owner,
            destination=self.destination,
            route=self.route,
            start_date='2026-04-01',
            end_date='2026-04-07',
        )
        self.client = APIClient()

    def test_owner_can_retrieve_but_other_cannot(self):
        from rest_framework.authtoken.models import Token

        owner_token = Token.objects.create(user=self.owner)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {owner_token.key}')
        owner_response = self.client.get(f'/api/itineraries/{self.itinerary.id}/')
        self.assertEqual(owner_response.status_code, 200)

        other_token = Token.objects.create(user=self.other)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {other_token.key}')
        other_response = self.client.get(f'/api/itineraries/{self.itinerary.id}/')
        self.assertEqual(other_response.status_code, 404)

    def test_owner_can_update_and_delete_itinerary(self):
        from rest_framework.authtoken.models import Token

        token = Token.objects.create(user=self.owner)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = self.client.patch(
            f'/api/itineraries/{self.itinerary.id}/',
            {'end_date': '2026-04-09'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        delete_response = self.client.delete(
            f'/api/itineraries/{self.itinerary.id}/'
        )
        self.assertEqual(delete_response.status_code, 204)
