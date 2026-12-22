from django.contrib.auth import get_user_model
from rest_framework import serializers
from django.db import transaction
from auth_app.models import UserProfile


class RegistrationSerializer(serializers.ModelSerializer):
    """Validate registration data."""

    repeated_password = serializers.CharField(write_only=True)
    type = serializers.ChoiceField(choices=["customer", "business"])

    class Meta:
        model = get_user_model()
        fields = [
            "username", "email", "password", "repeated_password", "type",
        ]
        extra_kwargs = {
            "password": {"write_only": True},
            "email": {"required": True, "allow_blank": False},
        }

    def validate(self, attrs):
        """Ensure both passwords match."""
        if attrs["password"] != attrs["repeated_password"]:
            raise serializers.ValidationError({
                "repeated_password": "Passwords do not match."
            })
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        """Create a user and their profile together."""
        validated_data.pop("repeated_password")
        user_type = validated_data.pop("type")
        user = get_user_model().objects.create_user(**validated_data)
        UserProfile.objects.create(user=user, type=user_type)
        return user


class ProfileSerializer(serializers.ModelSerializer):
    """Return profile data together with user information."""

    username = serializers.CharField(source="user.username", read_only=True)
    first_name = serializers.CharField(
        source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    created_at = serializers.DateTimeField(
        source="user.date_joined", read_only=True
    )

    class Meta:
        model = UserProfile
        fields = [
            "user", "username", "first_name", "last_name", "file",
            "location", "tel", "description", "working_hours",
            "type", "email", "created_at",
        ]
        read_only_fields = ["user", "type"]
