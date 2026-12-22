from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from auth_app.api.serializers import RegistrationSerializer
from rest_framework import status
from rest_framework.test import APITestCase


class RegistrationTests(APITestCase):
    """Test the registration endpoint."""

    def test_customer_registration_returns_201(self):
        payload = {
            "username": "testcustomer",
            "email": "customer@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "SecureTestPassword!482",
            "type": "customer",
        }

        response = self.client.post(
            "/api/registration/", payload, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            set(response.data),
            {"token", "username", "email", "user_id"},
        )
        self.assertEqual(response.data["username"], payload["username"])
        self.assertEqual(response.data["email"], payload["email"])
        user = get_user_model().objects.get(username=payload["username"])
        self.assertEqual(response.data["user_id"], user.pk)
        self.assertIsInstance(response.data["token"], str)
        self.assertTrue(response.data["token"])
        token = Token.objects.get(user=user)
        self.assertEqual(response.data["token"], token.key)


class RegistrationSerializerTests(APITestCase):
    """Test registration data validation."""

    def test_rejects_mismatched_passwords(self):
        payload = {
            "username": "testcustomer",
            "email": "customer@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "DifferentPassword!937",
            "type": "customer",
        }
        serializer = RegistrationSerializer(data=payload)

        self.assertFalse(serializer.is_valid())
        self.assertIn("repeated_password", serializer.errors)

    def test_accepts_matching_passwords(self):
        payload = {
            "username": "testcustomer",
            "email": "customer@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "SecureTestPassword!482",
            "type": "customer",
        }
        serializer = RegistrationSerializer(data=payload)

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_creates_user_with_hashed_password(self):
        payload = {
            "username": "testcustomer",
            "email": "customer@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "SecureTestPassword!482",
            "type": "customer",
        }
        serializer = RegistrationSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        stored_user = get_user_model().objects.get(pk=user.pk)
        self.assertEqual(stored_user.username, payload["username"])
        self.assertTrue(stored_user.check_password(payload["password"]))
        self.assertNotEqual(stored_user.password, payload["password"])
        self.assertEqual(stored_user.profile.type, payload["type"])

    def test_registration_rejects_mismatched_passwords(self):
        payload = {
            "username": "testcustomer",
            "email": "customer@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "DifferentPassword!937",
            "type": "customer",
        }
        response = self.client.post(
            "/api/registration/", payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("repeated_password", response.data)
        self.assertFalse(get_user_model().objects.exists())

    def test_business_registration_creates_business_profile(self):
        payload = {
            "username": "testbusiness",
            "email": "business@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "SecureTestPassword!482",
            "type": "business",
        }
        response = self.client.post(
            "/api/registration/", payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = get_user_model().objects.get(pk=response.data["user_id"])
        self.assertEqual(user.profile.type, "business")

    def test_registration_rejects_duplicate_username(self):
        get_user_model().objects.create_user(
            username="existinguser", password="ExistingPassword!482"
        )
        payload = {
            "username": "existinguser",
            "email": "new@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "SecureTestPassword!482",
            "type": "customer",
        }
        response = self.client.post(
            "/api/registration/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("username", response.data)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_registration_rejects_invalid_user_type(self):
        payload = {
            "username": "testcustomer",
            "email": "customer@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "SecureTestPassword!482",
            "type": "admin",
        }
        response = self.client.post(
            "/api/registration/", payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("type", response.data)
        self.assertFalse(get_user_model().objects.exists())

    def test_registration_rejects_missing_required_fields(self):
        payload = {
            "username": "testcustomer",
            "email": "customer@example.com",
            "password": "SecureTestPassword!482",
            "repeated_password": "SecureTestPassword!482",
            "type": "customer",
        }
        for field in payload:
            with self.subTest(field=field):
                incomplete_payload = payload.copy()
                incomplete_payload.pop(field)
                response = self.client.post(
                    "/api/registration/", incomplete_payload, format="json"
                )
                self.assertEqual(
                    response.status_code, status.HTTP_400_BAD_REQUEST
                )
                self.assertIn(field, response.data)
                self.assertFalse(get_user_model().objects.exists())
