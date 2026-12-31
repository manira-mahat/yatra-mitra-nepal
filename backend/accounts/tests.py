from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import UserProfile


User = get_user_model()


class AuthenticationApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='traveler@example.com',
            full_name='Test Traveler',
            password='StrongPass!2026',
            phone='9800000000',
        )
        UserProfile.objects.create(user=self.user)

    def test_register_creates_user_profile_and_token(self):
        response = self.client.post(
            '/api/auth/register/',
            {
                'email': 'newtraveler@example.com',
                'full_name': 'New Traveler',
                'phone': '9811111111',
                'password': 'StrongPass!2026',
                'password_confirm': 'StrongPass!2026',
                'home_location': 'Kathmandu',
                'preferred_budget_min': 15000,
                'preferred_budget_max': 40000,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn('token', response.data)
        user = User.objects.get(email='newtraveler@example.com')
        self.assertTrue(hasattr(user, 'profile'))
        self.assertTrue(user.check_password('StrongPass!2026'))
        self.assertNotEqual(user.password, 'StrongPass!2026')

    def test_register_rejects_duplicate_email(self):
        response = self.client.post(
            '/api/auth/register/',
            {
                'email': 'traveler@example.com',
                'full_name': 'Duplicate',
                'password': 'StrongPass!2026',
                'password_confirm': 'StrongPass!2026',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('email', response.data)

    def test_login_returns_token_and_me_requires_authentication(self):
        login = self.client.post(
            '/api/auth/login/',
            {'email': 'traveler@example.com', 'password': 'StrongPass!2026'},
            format='json',
        )

        self.assertEqual(login.status_code, 200)
        token = login.data['token']
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token}')

        me = self.client.get('/api/auth/me/')
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data['email'], 'traveler@example.com')

        unauthenticated = APITestCase()
        unauthenticated.client = self.client_class()
        denied = unauthenticated.client.get('/api/auth/me/')
        self.assertEqual(denied.status_code, 401)

    def test_profile_update_only_affects_current_user(self):
        token, _ = Token.objects.get_or_create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

        response = self.client.patch(
            '/api/auth/profile/',
            {
                'full_name': 'Updated Traveler',
                'phone': '9822222222',
                'profile': {
                    'home_location': 'Pokhara',
                    'trekking_experience': 'intermediate',
                    'preferred_budget_min': 20000,
                    'preferred_budget_max': 50000,
                },
            },
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['full_name'], 'Updated Traveler')
        self.assertEqual(response.data['profile']['home_location'], 'Pokhara')
        self.user.refresh_from_db()
        self.assertEqual(self.user.full_name, 'Updated Traveler')

    def test_logout_deletes_token(self):
        token, _ = Token.objects.get_or_create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

        response = self.client.post('/api/auth/logout/')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Token.objects.filter(user=self.user).exists())
