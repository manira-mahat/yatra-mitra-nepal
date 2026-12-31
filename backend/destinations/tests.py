from django.test import SimpleTestCase, TestCase

from .algorithms import haversine_distance
from .models import Destination, RouteStop, TrekkingRoute


class HaversineTests(SimpleTestCase):
    def test_same_point_has_zero_distance(self):
        self.assertEqual(haversine_distance(27.7, 85.3, 27.7, 85.3), 0.0)

    def test_known_distance_is_positive(self):
        distance = haversine_distance(27.7172, 85.3240, 28.2096, 83.9856)
        self.assertGreater(distance, 100)
        self.assertLess(distance, 145)

    def test_invalid_coordinates_are_rejected(self):
        with self.assertRaises(ValueError):
            haversine_distance(91, 85, 27, 85)


class DestinationApiTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(
            name='Annapurna Base Camp',
            description='High Himalayan trek',
            district_or_region='Annapurna',
            latitude=28.5306,
            longitude=83.8798,
            elevation=4130,
            difficulty='challenging',
            estimated_duration=12,
            estimated_budget=65000,
            best_season='Spring and autumn',
        )

    def test_filter_by_region_and_budget(self):
        from rest_framework.test import APIClient

        client = APIClient()
        response = client.get(
            '/api/destinations/',
            {'region': 'Annapurna', 'budget': '70000'},
        )
        self.assertEqual(response.status_code, 200)
