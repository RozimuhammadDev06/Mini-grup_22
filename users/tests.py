from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class UsersAuthApiTests(TestCase):
    def test_register_login_logout_flow(self):
        register_resp = self.client.post(
            reverse('users:register'),
            data={
                'username': 'newuser',
                'first_name': 'Ali',
                'last_name': 'Valiyev',
                'email': 'ali@example.com',
                'password': 'StrongPassword123!',
                'password_confirm': 'StrongPassword123!',
            },
            content_type='application/json',
        )
        self.assertEqual(register_resp.status_code, 201)
        self.assertEqual(register_resp.json()['user']['username'], 'newuser')

        logout_resp = self.client.post(reverse('users:logout'))
        self.assertEqual(logout_resp.status_code, 200)

        login_resp = self.client.post(
            reverse('users:login'),
            data={'username': 'newuser', 'password': 'StrongPassword123!'},
            content_type='application/json',
        )
        self.assertEqual(login_resp.status_code, 200)
        self.assertEqual(login_resp.json()['user']['email'], 'ali@example.com')
