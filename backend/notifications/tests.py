from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import Notification


class NotificationApiTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email='notify@example.com',
            full_name='Notify User',
            password='StrongPass!2026',
        )
        self.token = Token.objects.create(user=self.user)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        Notification.objects.create(
            recipient=self.user,
            title='Test notification',
            message='Test message',
            notification_type='trip_updated',
        )

    def test_mark_one_and_mark_all_read(self):
        notification = Notification.objects.get(recipient=self.user)
        response = self.client.patch(
            f'/api/notifications/{notification.id}/read/'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['is_read'])

        Notification.objects.create(
            recipient=self.user,
            title='Second',
            message='Second notification',
            notification_type='trip_completed',
        )
        response = self.client.patch('/api/notifications/mark-all-read/')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Notification.objects.filter(recipient=self.user, is_read=False).exists()
        )
