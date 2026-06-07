"""
SOLACE — Journal & Diary Serializers
Private entries with mood tags, search, and favorites
"""
from rest_framework import serializers
from .models import JournalEntry


class JournalCreateSerializer(serializers.ModelSerializer):
    """For creating a new journal entry."""

    class Meta:
        model = JournalEntry
        fields = ['title', 'content', 'mood_tag', 'is_favorite']

    def validate_title(self, value):
        if len(value.strip()) < 1:
            raise serializers.ValidationError("Title cannot be empty.")
        return value.strip()

    def validate_content(self, value):
        if len(value.strip()) < 1:
            raise serializers.ValidationError(
                "Take your time... but write at least a few words."
            )
        return value

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class JournalListSerializer(serializers.ModelSerializer):
    """
    For listing journals — shows preview, not full content.
    Keeps the list view lightweight.
    """
    content_preview = serializers.SerializerMethodField()
    time_ago = serializers.SerializerMethodField()

    class Meta:
        model = JournalEntry
        fields = [
            'id', 'title', 'content_preview', 'mood_tag',
            'word_count', 'is_favorite', 'time_ago',
            'created_at', 'updated_at',
        ]

    def get_content_preview(self, obj):
        if len(obj.content) > 150:
            return obj.content[:150] + '...'
        return obj.content

    def get_time_ago(self, obj):
        from django.utils import timezone
        diff = timezone.now() - obj.created_at
        if diff.days > 30:
            months = diff.days // 30
            return f"{months}mo ago"
        if diff.days > 0:
            return f"{diff.days}d ago"
        hours = diff.seconds // 3600
        if hours > 0:
            return f"{hours}h ago"
        minutes = diff.seconds // 60
        if minutes > 0:
            return f"{minutes}m ago"
        return "just now"


class JournalDetailSerializer(serializers.ModelSerializer):
    """For reading a single journal entry — full content."""
    time_ago = serializers.SerializerMethodField()

    class Meta:
        model = JournalEntry
        fields = [
            'id', 'title', 'content', 'mood_tag',
            'word_count', 'is_favorite', 'time_ago',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'word_count', 'created_at', 'updated_at']

    def get_time_ago(self, obj):
        from django.utils import timezone
        diff = timezone.now() - obj.created_at
        if diff.days > 0:
            return f"{diff.days}d ago"
        hours = diff.seconds // 3600
        if hours > 0:
            return f"{hours}h ago"
        minutes = diff.seconds // 60
        if minutes > 0:
            return f"{minutes}m ago"
        return "just now"


class JournalUpdateSerializer(serializers.ModelSerializer):
    """For updating an existing journal entry."""

    class Meta:
        model = JournalEntry
        fields = ['title', 'content', 'mood_tag', 'is_favorite']