"""
SOLACE — Self-Care Tracker Serializers
Daily wellness checklist with gentle encouragement
"""
from rest_framework import serializers
from .models import SelfCareLog


class SelfCareCreateSerializer(serializers.ModelSerializer):
    """For creating or updating today's self-care log."""

    class Meta:
        model = SelfCareLog
        fields = [
            'ate_meals', 'took_vitamins', 'hydrated',
            'enough_sleep', 'exercised', 'went_outside',
            'connected_with_someone', 'notes',
        ]

    def create(self, validated_data):
        user = self.context['request'].user
        date = self.context.get('date')
        validated_data['user'] = user
        validated_data['date'] = date
        return super().create(validated_data)


class SelfCareLogSerializer(serializers.ModelSerializer):
    """For reading self-care logs with score and encouragement."""
    encouragement = serializers.SerializerMethodField()
    checklist = serializers.SerializerMethodField()

    class Meta:
        model = SelfCareLog
        fields = [
            'id', 'date', 'ate_meals', 'took_vitamins', 'hydrated',
            'enough_sleep', 'exercised', 'went_outside',
            'connected_with_someone', 'notes',
            'completion_score', 'checklist', 'encouragement',
            'created_at',
        ]
        read_only_fields = ['id', 'completion_score', 'created_at']

    def get_checklist(self, obj):
        return [
            {'item': 'Ate meals', 'done': obj.ate_meals, 'emoji': '🍽️'},
            {'item': 'Took vitamins/meds', 'done': obj.took_vitamins, 'emoji': '💊'},
            {'item': 'Drank enough water', 'done': obj.hydrated, 'emoji': '💧'},
            {'item': 'Got enough sleep', 'done': obj.enough_sleep, 'emoji': '😴'},
            {'item': 'Moved/exercised', 'done': obj.exercised, 'emoji': '🏃'},
            {'item': 'Went outside', 'done': obj.went_outside, 'emoji': '🌤️'},
            {'item': 'Connected with someone', 'done': obj.connected_with_someone, 'emoji': '💬'},
        ]

    def get_encouragement(self, obj):
        score = obj.completion_score
        if score == 7:
            return "Perfect day! You took amazing care of yourself! 🌟"
        elif score >= 5:
            return "Great job! You're doing really well today. 💚"
        elif score >= 3:
            return "Good effort! Every small step counts. 🌱"
        elif score >= 1:
            return "You showed up today. That matters. 💛"
        else:
            return "It's okay to have off days. Tomorrow is a fresh start. 🤗"