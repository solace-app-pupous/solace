"""
SOLACE — Wellness Serializers
Breathing techniques, sessions, and self-care
"""
from rest_framework import serializers
from .models import BreathingTechnique, BreathingSession


class BreathingTechniqueSerializer(serializers.ModelSerializer):
    """List of available breathing techniques."""
    pattern_label = serializers.ReadOnlyField()
    cycle_duration = serializers.ReadOnlyField()

    class Meta:
        model = BreathingTechnique
        fields = [
            'id', 'name', 'description', 'category', 'difficulty',
            'inhale_seconds', 'hold_seconds', 'exhale_seconds',
            'hold_after_exhale', 'default_cycles', 'estimated_minutes',
            'color_theme', 'emoji', 'tip', 'pattern_label', 'cycle_duration',
        ]


class BreathingSessionCreateSerializer(serializers.ModelSerializer):
    """For logging a completed breathing session."""

    class Meta:
        model = BreathingSession
        fields = [
            'technique', 'cycles_completed', 'duration_seconds',
            'mood_before', 'mood_after', 'notes',
        ]

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class BreathingSessionSerializer(serializers.ModelSerializer):
    """For reading session history."""
    technique_name = serializers.CharField(source='technique.name', read_only=True, default='Free Breathing')
    technique_emoji = serializers.CharField(source='technique.emoji', read_only=True, default='🧘')
    duration_display = serializers.ReadOnlyField()

    class Meta:
        model = BreathingSession
        fields = [
            'id', 'technique', 'technique_name', 'technique_emoji',
            'cycles_completed', 'duration_seconds', 'duration_display',
            'mood_before', 'mood_after', 'notes', 'completed_at',
        ]
        
        
class WelcomeMessageSerializer(serializers.Serializer):
    """For returning a contextual greeting/message."""
    message = serializers.CharField()
    category = serializers.CharField()
    author = serializers.CharField()
    mood_context = serializers.CharField()