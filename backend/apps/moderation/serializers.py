"""
SOLACE — Moderation Serializers
"""
from rest_framework import serializers


class TextCheckSerializer(serializers.Serializer):
    """For checking text against the profanity filter."""
    text = serializers.CharField(max_length=5000)
    content_type = serializers.ChoiceField(
        choices=['journal', 'chat', 'forum', 'bio', 'status'],
        default='chat',
    )