"""
SOLACE — Mood Tracking Serializers
Check-in, history, and analytics
"""
from rest_framework import serializers
from .models import MoodEntry


class MoodCheckInSerializer(serializers.ModelSerializer):
    """
    For creating a new mood check-in.
    "How are you feeling today?"
    """

    class Meta:
        model = MoodEntry
        fields = ['mood', 'intensity', 'note', 'triggers']

    def validate_intensity(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                "Intensity must be between 1 (mild) and 5 (very strong)."
            )
        return value

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class MoodEntrySerializer(serializers.ModelSerializer):
    """For reading mood history — includes display labels."""
    mood_display = serializers.CharField(source='get_mood_display', read_only=True)
    time_ago = serializers.SerializerMethodField()

    class Meta:
        model = MoodEntry
        fields = [
            'id', 'mood', 'mood_display', 'intensity',
            'note', 'triggers', 'time_ago', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_time_ago(self, obj):
        from django.utils import timezone
        diff = timezone.now() - obj.created_at
        if diff.days > 0:
            return f"{diff.days}d ago"
        hours = diff.seconds // 3600
        if hours > 0:
            return f"{hours}h ago"
        minutes = diff.seconds // 60
        return f"{minutes}m ago"


class MoodSummarySerializer(serializers.Serializer):
    """For mood analytics — daily/weekly/monthly summaries."""
    date = serializers.DateField()
    total_entries = serializers.IntegerField()
    average_intensity = serializers.FloatField()
    dominant_mood = serializers.CharField()
    moods = serializers.ListField()