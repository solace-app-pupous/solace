"""
SOLACE — Wellness & Self-Care Models
Daily self-care tracking + Guided breathing exercises
"""
from django.conf import settings
from django.db import models


class SelfCareLog(models.Model):
    """
    Daily self-care checklist.
    Encourages rather than pressures — no punitive mechanics.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='selfcare_logs',
    )
    date = models.DateField()

    ate_meals = models.BooleanField(default=False, verbose_name='Ate meals today')
    took_vitamins = models.BooleanField(default=False, verbose_name='Took vitamins/meds')
    hydrated = models.BooleanField(default=False, verbose_name='Drank enough water')
    enough_sleep = models.BooleanField(default=False, verbose_name='Got enough sleep')
    exercised = models.BooleanField(default=False, verbose_name='Moved/exercised')
    went_outside = models.BooleanField(default=False, verbose_name='Went outside')
    connected_with_someone = models.BooleanField(default=False, verbose_name='Connected with someone')

    notes = models.TextField(blank=True)
    completion_score = models.IntegerField(
        default=0, editable=False,
        help_text="Auto-calculated: how many items checked"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Self-Care Log'
        verbose_name_plural = 'Self-Care Logs'
        ordering = ['-date']
        unique_together = ['user', 'date']
        indexes = [
            models.Index(fields=['user', '-date']),
        ]

    def __str__(self):
        return f"{self.user.alias} - {self.date} ({self.completion_score}/7)"

    def save(self, *args, **kwargs):
        checks = [
            self.ate_meals, self.took_vitamins, self.hydrated,
            self.enough_sleep, self.exercised, self.went_outside,
            self.connected_with_someone,
        ]
        self.completion_score = sum(1 for c in checks if c)
        super().save(*args, **kwargs)


class BreathingTechnique(models.Model):
    """
    Predefined breathing exercise techniques.
    Seeded into the database — not user-created.
    """

    class DifficultyChoice(models.TextChoices):
        BEGINNER = 'beginner', 'Beginner'
        INTERMEDIATE = 'intermediate', 'Intermediate'
        ADVANCED = 'advanced', 'Advanced'

    class CategoryChoice(models.TextChoices):
        CALMING = 'calming', 'Calming'
        ENERGIZING = 'energizing', 'Energizing'
        FOCUS = 'focus', 'Focus'
        SLEEP = 'sleep', 'Sleep'
        ANXIETY = 'anxiety', 'Anxiety Relief'

    name = models.CharField(max_length=100)
    description = models.TextField(
        help_text="What this technique does and when to use it"
    )
    category = models.CharField(
        max_length=20,
        choices=CategoryChoice.choices,
        default=CategoryChoice.CALMING,
    )
    difficulty = models.CharField(
        max_length=20,
        choices=DifficultyChoice.choices,
        default=DifficultyChoice.BEGINNER,
    )

    # Breathing pattern (in seconds)
    inhale_seconds = models.IntegerField(help_text="Seconds to inhale")
    hold_seconds = models.IntegerField(default=0, help_text="Seconds to hold")
    exhale_seconds = models.IntegerField(help_text="Seconds to exhale")
    hold_after_exhale = models.IntegerField(default=0, help_text="Seconds to hold after exhale")

    # Session defaults
    default_cycles = models.IntegerField(
        default=4,
        help_text="Default number of breath cycles"
    )
    estimated_minutes = models.FloatField(
        default=1.0,
        help_text="Estimated session duration in minutes"
    )

    # Visual/audio cues
    color_theme = models.CharField(
        max_length=20,
        default='#2E7D32',
        help_text="Hex color for the breathing animation"
    )
    emoji = models.CharField(max_length=10, default='🧘')

    # Guidance text
    tip = models.TextField(
        blank=True,
        help_text="A helpful tip shown before starting"
    )

    is_active = models.BooleanField(default=True)
    display_order = models.IntegerField(default=0)

    class Meta:
        verbose_name = 'Breathing Technique'
        verbose_name_plural = 'Breathing Techniques'
        ordering = ['display_order', 'name']

    def __str__(self):
        return f"{self.emoji} {self.name} ({self.inhale_seconds}-{self.hold_seconds}-{self.exhale_seconds})"

    @property
    def pattern_label(self):
        parts = [f"In {self.inhale_seconds}s"]
        if self.hold_seconds:
            parts.append(f"Hold {self.hold_seconds}s")
        parts.append(f"Out {self.exhale_seconds}s")
        if self.hold_after_exhale:
            parts.append(f"Hold {self.hold_after_exhale}s")
        return " → ".join(parts)

    @property
    def cycle_duration(self):
        return (
            self.inhale_seconds + self.hold_seconds +
            self.exhale_seconds + self.hold_after_exhale
        )


class BreathingSession(models.Model):
    """
    A completed breathing session by a user.
    Tracks what technique, how many cycles, and mood before/after.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='breathing_sessions',
    )
    technique = models.ForeignKey(
        BreathingTechnique,
        on_delete=models.SET_NULL,
        null=True,
        related_name='sessions',
    )
    cycles_completed = models.IntegerField(
        help_text="Number of breath cycles completed"
    )
    duration_seconds = models.IntegerField(
        help_text="Total session duration in seconds"
    )
    mood_before = models.CharField(
        max_length=20,
        blank=True,
        help_text="How the user felt before breathing"
    )
    mood_after = models.CharField(
        max_length=20,
        blank=True,
        help_text="How the user felt after breathing"
    )
    notes = models.TextField(
        blank=True,
        help_text="Optional reflection after the session"
    )
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Breathing Session'
        verbose_name_plural = 'Breathing Sessions'
        ordering = ['-completed_at']
        indexes = [
            models.Index(fields=['user', '-completed_at']),
        ]

    def __str__(self):
        tech_name = self.technique.name if self.technique else "Free"
        return f"{self.user.alias} - {tech_name} ({self.cycles_completed} cycles)"

    @property
    def duration_display(self):
        minutes = self.duration_seconds // 60
        seconds = self.duration_seconds % 60
        if minutes > 0:
            return f"{minutes}m {seconds}s"
        return f"{seconds}s"