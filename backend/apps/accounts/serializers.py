"""
SOLACE — Accounts Serializers
Registration, Login, Profile, Settings, and Consent
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

# ============================================================
# AVATAR CHOICES — Available avatars for users
# ============================================================
AVATAR_CHOICES = [
    {'id': 'default', 'name': 'Default', 'emoji': '🙂'},
    {'id': 'bear', 'name': 'Bear', 'emoji': '🐻'},
    {'id': 'fox', 'name': 'Fox', 'emoji': '🦊'},
    {'id': 'owl', 'name': 'Owl', 'emoji': '🦉'},
    {'id': 'cat', 'name': 'Cat', 'emoji': '🐱'},
    {'id': 'dog', 'name': 'Dog', 'emoji': '🐶'},
    {'id': 'rabbit', 'name': 'Rabbit', 'emoji': '🐰'},
    {'id': 'panda', 'name': 'Panda', 'emoji': '🐼'},
    {'id': 'deer', 'name': 'Deer', 'emoji': '🦌'},
    {'id': 'dove', 'name': 'Dove', 'emoji': '🕊️'},
    {'id': 'butterfly', 'name': 'Butterfly', 'emoji': '🦋'},
    {'id': 'turtle', 'name': 'Turtle', 'emoji': '🐢'},
    {'id': 'whale', 'name': 'Whale', 'emoji': '🐋'},
    {'id': 'star', 'name': 'Star', 'emoji': '⭐'},
    {'id': 'moon', 'name': 'Moon', 'emoji': '🌙'},
    {'id': 'sun', 'name': 'Sun', 'emoji': '☀️'},
    {'id': 'cloud', 'name': 'Cloud', 'emoji': '☁️'},
    {'id': 'flower', 'name': 'Flower', 'emoji': '🌸'},
    {'id': 'tree', 'name': 'Tree', 'emoji': '🌳'},
    {'id': 'leaf', 'name': 'Leaf', 'emoji': '🍃'},
]


class RegisterSerializer(serializers.ModelSerializer):
    """
    Registration serializer.
    Accepts username, email, password — auto-generates alias.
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
        user.save()
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Full profile — the user's own view.
    Includes alias, settings, preferences, and consent.
    """
    display_name = serializers.ReadOnlyField()
    avatar_emoji = serializers.SerializerMethodField()

    class Meta:
        model = User
        
        fields = [
            'id', 'alias', 'display_name', 'avatar', 'avatar_emoji',
            'user_type', 'status', 'custom_status', 'bio', 'theme',
            'is_verified', 'is_staff', 'consent_given', 'consent_date',
            'data_sharing_mood', 'data_sharing_journal',
            'notify_mood_reminder', 'notify_journal_nudge',
            'notify_selfcare_reminder', 'notify_community_messages',
            'notify_affirmations',
            'last_mood_checkin', 'created_at',
        ]

        read_only_fields = ['id', 'alias', 'is_verified', 'is_staff', 'created_at']

    def get_avatar_emoji(self, obj):
        for avatar in AVATAR_CHOICES:
            if avatar['id'] == obj.avatar:
                return avatar['emoji']
        return '🙂'


class UserPublicSerializer(serializers.ModelSerializer):
    """
    Public profile — what OTHER users see in community.
    Absolutely NO real identity fields.
    """
    display_name = serializers.ReadOnlyField()
    avatar_emoji = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'alias', 'display_name', 'avatar', 'avatar_emoji',
            'status', 'custom_status', 'bio',
        ]

    def get_avatar_emoji(self, obj):
        for avatar in AVATAR_CHOICES:
            if avatar['id'] == obj.avatar:
                return avatar['emoji']
        return '🙂'


class UpdateProfileSerializer(serializers.ModelSerializer):
    """Update avatar, status, bio, theme."""

    class Meta:
        model = User
        fields = ['avatar', 'status', 'custom_status', 'bio', 'theme']

    def validate_avatar(self, value):
        valid_ids = [a['id'] for a in AVATAR_CHOICES]
        if value not in valid_ids:
            raise serializers.ValidationError(
                f"Invalid avatar. Choose from: {', '.join(valid_ids)}"
            )
        return value


class NotificationSettingsSerializer(serializers.ModelSerializer):
    """Update notification preferences."""

    class Meta:
        model = User
        fields = [
            'notify_mood_reminder',
            'notify_journal_nudge',
            'notify_selfcare_reminder',
            'notify_community_messages',
            'notify_affirmations',
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """Change password — requires current password."""
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password],
    )
    new_password_confirm = serializers.CharField(write_only=True)

    def validate_current_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError(
                {"new_password_confirm": "New passwords do not match."}
            )
        return attrs


class ConsentSerializer(serializers.ModelSerializer):
    """Privacy consent management."""

    class Meta:
        model = User
        fields = [
            'consent_given', 'consent_date',
            'data_sharing_mood', 'data_sharing_journal',
        ]
        read_only_fields = ['consent_date']