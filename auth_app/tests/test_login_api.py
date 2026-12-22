from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase


class LoginTests(APITestCase):
    """Test the login endpoint."""

    def test_login_with_valid_credentials_returns_200(self):
        user = get_user_model().objects.create_user(
            username="testcustomer",
            email="customer@example.com",
            password="SecureTestPassword!482",
        )
        payload = {
            "username": "testcustomer",
            "password": "SecureTestPassword!482",
        }
        response = self.client.post("/api/login/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            set(response.data),
            {"token", "username", "email", "user_id"},
        )
        self.assertEqual(response.data["username"], user.username)
        self.assertEqual(response.data["email"], user.email)
        self.assertEqual(response.data["user_id"], user.pk)
        token = Token.objects.get(user=user)
        self.assertEqual(response.data["token"], token.key)

    def test_login_rejects_wrong_password(self):
        get_user_model().objects.create_user(
            username="testcustomer",
            password="SecureTestPassword!482",
        )
        payload = {
            "username": "testcustomer",
            "password": "WrongPassword!937",
        }
        response = self.client.post("/api/login/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertNotIn("token", response.data)
        self.assertFalse(Token.objects.exists())

    def test_login_rejects_unknown_username(self):
        payload = {
            "username": "unknownuser",
            "password": "SecureTestPassword!482",
        }
        response = self.client.post("/api/login/", payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertNotIn("token", response.data)
        self.assertFalse(Token.objects.exists())

    def test_login_rejects_missing_or_blank_credentials(self):
        payload = {
            "username": "testcustomer",
            "password": "SecureTestPassword!482",
        }
        for field in payload:
            for value in [None, ""]:
                with self.subTest(field=field, value=value):
                    data = payload.copy()
                    data.pop(field)
                    if value is not None:
                        data[field] = value
                    response = self.client.post(
                        "/api/login/", data, format="json"
                    )
                    self.assertEqual(
                        response.status_code, status.HTTP_400_BAD_REQUEST
                    )
                    self.assertIn(field, response.data)
                    self.assertFalse(Token.objects.exists())

    def test_login_reuses_existing_token(self):
        user = get_user_model().objects.create_user(
            username="testcustomer",
            password="SecureTestPassword!482",
        )
        token = Token.objects.create(user=user)
        payload = {
            "username": "testcustomer",
            "password": "SecureTestPassword!482",
        }
        response = self.client.post("/api/login/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["token"], token.key)
        self.assertEqual(Token.objects.count(), 1)
