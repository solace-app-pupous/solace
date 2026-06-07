"""
SOLACE — Accounts Serializers
Registration, Login, and Profile management with anonymity
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """
    Registration serializer.
    Accepts username, email, password — auto-generates alias.
    Never returns real name to the client.
    """
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password],
    )
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm',
            'user_type', 'pup_student_id',
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')

        user = User(**validated_data)
        user.set_password(password)
        user.save()  # alias is auto-generated in model.save()
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Profile serializer — returns alias, NEVER real name.
    Used for the user's own profile view and settings.
    """
    display_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            'id', 'alias', 'display_name', 'avatar', 'user_type',
            'status', 'custom_status', 'bio', 'theme',
            'is_verified', 'consent_given', 'consent_date',
            'data_sharing_mood', 'data_sharing_journal',
            'last_mood_checkin', 'created_at',
        ]
        read_only_fields = ['id', 'alias', 'is_verified', 'created_at']


class UserPublicSerializer(serializers.ModelSerializer):
    """
    Public serializer — what OTHER users see in community.
    Absolutely NO real identity fields.
    """
    display_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = ['id', 'alias', 'display_name', 'avatar', 'status', 'custom_status', 'bio']


class UpdateProfileSerializer(serializers.ModelSerializer):
    """Serializer for updating profile settings."""

    class Meta:
        model = User
        fields = ['avatar', 'status', 'custom_status', 'bio', 'theme']


class ConsentSerializer(serializers.ModelSerializer):
    """Serializer for privacy consent management."""

    class Meta:
        model = User
        fields = [
            'consent_given', 'consent_date',
            'data_sharing_mood', 'data_sharing_journal',
        ]
        read_only_fields = ['consent_date']