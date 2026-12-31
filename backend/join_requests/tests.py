from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from destinations.models import Destination
from itineraries.models import Itinerary
from travel_plans.models import TravelPlan
from .models import JoinRequest
from .models import TripMember
from notifications.models import Notification


User = get_user_model()


class JoinRequestTests(TestCase):
    def setUp(self):
        self.organizer = User.objects.create_user(
            email='organizer@example.com',
            full_name='Organizer',
            password='StrongPass!2026',
        )
        self.requester = User.objects.create_user(
            email='requester@example.com',
            full_name='Requester',
            password='StrongPass!2026',
        )
        self.destination = Destination.objects.create(
            name='Langtang',
            description='Test',
            district_or_region='Langtang',
            latitude=28.2128,
            longitude=85.5572,
            elevation=3870,
            difficulty='moderate',
            estimated_duration=8,
            estimated_budget=40000,
            best_season='Autumn',
        )
        from destinations.models import TrekkingRoute
        self.route = TrekkingRoute.objects.create(
            destination=self.destination,
            name='Langtang Route',
            total_distance=40,
            duration=8,
            difficulty='moderate',
        )
        self.itinerary = Itinerary.objects.create(
            owner=self.organizer,
            destination=self.destination,
            route=self.route,
            start_date='2026-05-01',
            end_date='2026-05-08',
        )
        self.plan = TravelPlan.objects.create(
            organizer=self.organizer,
            destination=self.destination,
            itinerary=self.itinerary,
            start_date='2026-05-01',
            end_date='2026-05-08',
            estimated_budget_per_person=40000,
            maximum_participants=2,
            publication_status='published',
        )
        self.client = APIClient()

    def authenticate(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    def test_organizer_cannot_join_own_trip(self):
        self.authenticate(self.organizer)
        response = self.client.post(
            '/api/join-requests/',
            {'travel_plan': self.plan.id, 'message': 'Join'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)

    def test_accept_request_creates_member_and_capacity(self):
        join_request = JoinRequest.objects.create(
            travel_plan=self.plan,
            requester=self.requester,
            status='pending',
        )
        self.authenticate(self.organizer)
        response = self.client.patch(
            f'/api/join-requests/{join_request.id}/accept/',
            {},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.plan.refresh_from_db()
        self.assertEqual(self.plan.current_participants, 1)
        self.assertTrue(
            self.plan.members.filter(user=self.requester).exists()
        )
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.requester,
                notification_type='request_accepted',
            ).exists()
        )

    def test_duplicate_request_and_full_capacity_are_rejected(self):
        JoinRequest.objects.create(
            travel_plan=self.plan,
            requester=self.requester,
            status='pending',
        )
        self.authenticate(self.requester)
        response = self.client.post(
            '/api/join-requests/',
            {'travel_plan': self.plan.id, 'message': 'Duplicate'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)

        self.plan.maximum_participants = 1
        self.plan.current_participants = 1
        self.plan.save(update_fields=['maximum_participants', 'current_participants'])
        response = self.client.post(
            '/api/join-requests/',
            {'travel_plan': self.plan.id, 'message': 'No space'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)

    def test_unauthorized_accept_is_rejected(self):
        join_request = JoinRequest.objects.create(
            travel_plan=self.plan,
            requester=self.requester,
            status='pending',
        )
        self.authenticate(self.requester)
        response = self.client.patch(
            f'/api/join-requests/{join_request.id}/accept/',
            {},
            format='json',
        )
        self.assertEqual(response.status_code, 403)
