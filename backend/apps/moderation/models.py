"""
SOLACE — Content Moderation Models
Profanity filter word lists and moderation logs
"""
from django.conf import settings
from django.db import models


class FilteredWord(models.Model):
    """
    Custom word list for profanity filtering.
    Managed via admin — supports English, Tagalog, Bisaya.
    """

    class LanguageChoice(models.TextChoices):
        ENGLISH = 'en', 'English'
        TAGALOG = 'tl', 'Tagalog'
        BISAYA = 'bs', 'Bisaya'
        UNIVERSAL = 'all', 'Universal'

    class SeverityChoice(models.TextChoices):
        MILD = 'mild', 'Mild'
        MODERATE = 'moderate', 'Moderate'
        SEVERE = 'severe', 'Severe'

    word = models.CharField(
        max_length=100,
        unique=True,
        help_text="The word or phrase to filter"
    )
    language = models.CharField(
        max_length=5,
        choices=LanguageChoice.choices,
        default=LanguageChoice.UNIVERSAL,
    )
    severity = models.CharField(
        max_length=10,
        choices=SeverityChoice.choices,
        default=SeverityChoice.MODERATE,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Filtered Word'
        verbose_name_plural = 'Filtered Words'
        ordering = ['language', 'word']

    def __str__(self):
        return f"[{self.get_language_display()}] {self.word} ({self.get_severity_display()})"


class ModerationLog(models.Model):
    """
    Log of content that was flagged by the profanity filter.
    For moderator review and pattern tracking.
    """

    class ContentType(models.TextChoices):
        JOURNAL = 'journal', 'Journal Entry'
        CHAT = 'chat', 'Chat Message'
        FORUM = 'forum', 'Forum Post'
        BIO = 'bio', 'User Bio'
        STATUS = 'status', 'Custom Status'

    class ActionTaken(models.TextChoices):
        BLOCKED = 'blocked', 'Blocked'
        WARNED = 'warned', 'Warned'
        CLEANED = 'cleaned', 'Auto-Cleaned'
        ALLOWED = 'allowed', 'Allowed (False Positive)'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='moderation_logs',
    )
    content_type = models.CharField(
        max_length=20,
        choices=ContentType.choices,
    )
    original_text = models.TextField(
        help_text="The original text that was flagged"
    )
    flagged_words = models.TextField(
        help_text="Comma-separated list of flagged words found"
    )
    severity = models.CharField(
        max_length=10,
        choices=FilteredWord.SeverityChoice.choices,
        default=FilteredWord.SeverityChoice.MODERATE,
    )
    action_taken = models.CharField(
        max_length=10,
        choices=ActionTaken.choices,
        default=ActionTaken.WARNED,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Moderation Log'
        verbose_name_plural = 'Moderation Logs'
        ordering = ['-created_at']

    def __str__(self):
        alias = self.user.alias if self.user else 'Unknown'
        return f"{alias} — {self.get_content_type_display()} — {self.get_action_taken_display()}"