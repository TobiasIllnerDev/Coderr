from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from auth_app.models import UserProfile


class ProfileTests(APITestCase):
    """Test the profile endpoint."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="testbusiness",
            email="business@example.com",
            password="SecureTestPassword!482",
        )
        UserProfile.objects.create(user=self.user, type="business")
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

    def test_authenticated_user_can_retrieve_profile(self):
        response = self.client.get(f"/api/profile/{self.user.pk}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            set(response.data),
            {
                "user", "username", "first_name", "last_name", "file",
                "location", "tel", "description", "working_hours",
                "type", "email", "created_at",
            },
        )
        self.assertEqual(response.data["user"], self.user.pk)
        self.assertEqual(response.data["username"], self.user.username)
        self.assertEqual(response.data["email"], self.user.email)
        self.assertEqual(response.data["type"], "business")
        self.assertIsNone(response.data["file"])
        for field in [
            "first_name", "last_name", "location",
            "tel", "description", "working_hours",
        ]:
            with self.subTest(field=field):
                self.assertEqual(response.data[field], "")

    def test_profile_requires_authentication(self):
        self.client.credentials()

        response = self.client.get(f"/api/profile/{self.user.pk}/")

        self.assertEqual(
            response.status_code, status.HTTP_401_UNAUTHORIZED
        )
        self.assertNotIn("email", response.data)
