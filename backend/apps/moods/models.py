"""
SOLACE — Mood Tracking Models
Daily mood check-ins with optional notes and intensity tracking
"""
from django.conf import settings
from django.db import models


class MoodEntry(models.Model):
    """
    A single mood check-in entry.
    Logged at login or manually throughout the day.
    """

    class MoodChoice(models.TextChoices):
        HAPPY = 'happy', 'Happy 😊'
        CALM = 'calm', 'Calm 😌'
        GRATEFUL = 'grateful', 'Grateful 🙏'
        HOPEFUL = 'hopeful', 'Hopeful 🌱'
        NEUTRAL = 'neutral', 'Neutral 😐'
        TIRED = 'tired', 'Tired 😴'
        SAD = 'sad', 'Sad 😢'
        ANXIOUS = 'anxious', 'Anxious 😰'
        LONELY = 'lonely', 'Lonely 🥺'
        FRUSTRATED = 'frustrated', 'Frustrated 😤'
        ANGRY = 'angry', 'Angry 😡'
        OVERWHELMED = 'overwhelmed', 'Overwhelmed 😵'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mood_entries',
    )
    mood = models.CharField(
        max_length=20,
        choices=MoodChoice.choices,
    )
    intensity = models.IntegerField(
        default=3,
        help_text="Mood intensity from 1 (mild) to 5 (very strong)"
    )
    note = models.TextField(
        blank=True,
        help_text="Optional private note about how you're feeling"
    )
    triggers = models.CharField(
        max_length=200,
        blank=True,
        help_text="Comma-separated triggers (e.g., 'exams, sleep, work')"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Mood Entry'
        verbose_name_plural = 'Mood Entries'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['mood']),
        ]

    def __str__(self):
        return f"{self.user.alias} - {self.get_mood_display()} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"