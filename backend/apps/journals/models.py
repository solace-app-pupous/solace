"""
SOLACE — Journal & Diary Models
Private encrypted journal entries with mood tags
"""
from django.conf import settings
from django.db import models


class JournalEntry(models.Model):
    """
    A private journal/diary entry.
    Content is stored with the understanding that privacy is paramount.
    Enhanced encryption will be applied at the application layer.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='journal_entries',
    )
    title = models.CharField(
        max_length=200,
        help_text="Entry title (private)"
    )
    content = models.TextField(
        help_text="Journal content (private, encrypted at rest)"
    )
    mood_tag = models.CharField(
        max_length=20,
        blank=True,
        help_text="Optional mood tag for this entry"
    )
    word_count = models.IntegerField(
        default=0,
        editable=False,
    )
    is_favorite = models.BooleanField(
        default=False,
        help_text="Mark as favorite for easy access"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Journal Entry'
        verbose_name_plural = 'Journal Entries'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.alias} - {self.title[:30]} ({self.created_at.strftime('%Y-%m-%d')})"

    def save(self, *args, **kwargs):
        # Auto-calculate word count
        if self.content:
            self.word_count = len(self.content.split())
        super().save(*args, **kwargs)