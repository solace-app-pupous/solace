"""
SOLACE — Wellness & Self-Care Models
Daily self-care tracking with gentle reminders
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

    # Self-care checklist items
    ate_meals = models.BooleanField(default=False, verbose_name='Ate meals today')
    took_vitamins = models.BooleanField(default=False, verbose_name='Took vitamins/meds')
    hydrated = models.BooleanField(default=False, verbose_name='Drank enough water')
    enough_sleep = models.BooleanField(default=False, verbose_name='Got enough sleep')
    exercised = models.BooleanField(default=False, verbose_name='Moved/exercised')
    went_outside = models.BooleanField(default=False, verbose_name='Went outside')
    connected_with_someone = models.BooleanField(default=False, verbose_name='Connected with someone')

    notes = models.TextField(
        blank=True,
        help_text="Optional notes about your day"
    )
    completion_score = models.IntegerField(
        default=0,
        editable=False,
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
        # Auto-calculate completion score
        checks = [
            self.ate_meals, self.took_vitamins, self.hydrated,
            self.enough_sleep, self.exercised, self.went_outside,
            self.connected_with_someone,
        ]
        self.completion_score = sum(1 for c in checks if c)
        super().save(*args, **kwargs)