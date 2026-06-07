"""
SOLACE — Accounts & Anonymity Models
Custom User model with alias system for PUP-OUS students
"""
import random
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


# ============================================================
# ALIAS GENERATION — Two-word anonymous code names
# ============================================================
ADJECTIVES = [
    'Gentle', 'Cosmic', 'Quiet', 'Brave', 'Warm', 'Calm', 'Kind',
    'Bright', 'Soft', 'Serene', 'Peaceful', 'Golden', 'Silver',
    'Crystal', 'Midnight', 'Morning', 'Starlit', 'Dreamy', 'Cozy',
    'Tender', 'Humble', 'Radiant', 'Hopeful', 'Steady', 'Misty',
    'Velvet', 'Azure', 'Amber', 'Coral', 'Sage', 'Olive', 'Luna',
    'Solar', 'Ocean', 'Forest', 'Cloud', 'Rain', 'Snow', 'Dawn',
    'Dusk', 'Autumn', 'Spring', 'Bloom', 'Petal', 'Willow', 'Cedar',
    'River', 'Meadow', 'Harbor', 'Haven', 'Ivory', 'Maple', 'Indigo',
]

NOUNS = [
    'Owl', 'Fox', 'Bear', 'Wolf', 'Deer', 'Dove', 'Swan', 'Eagle',
    'Hawk', 'Finch', 'Robin', 'Lark', 'Crane', 'Heron', 'Panda',
    'Otter', 'Seal', 'Whale', 'Star', 'Moon', 'Sun', 'Sky',
    'Cloud', 'Rain', 'Wave', 'Leaf', 'Tree', 'Rose', 'Lily',
    'Iris', 'Fern', 'Moss', 'Sage', 'Gem', 'Pearl', 'Shell',
    'Stone', 'Flame', 'Spark', 'Glow', 'Light', 'Dream', 'Song',
    'Echo', 'Muse', 'Soul', 'Heart', 'Spirit', 'Breeze', 'Brook',
    'Creek', 'Peak', 'Vale', 'Cove', 'Isle', 'Reef', 'Dune',
]


def generate_alias():
    """Generate a unique two-word alias like 'GentleOwl' or 'CosmicFox'."""
    max_attempts = 100
    for _ in range(max_attempts):
        adj = random.choice(ADJECTIVES)
        noun = random.choice(NOUNS)
        alias = f"{adj}{noun}"
        if not User.objects.filter(alias=alias).exists():
            return alias
    # Fallback: add random number
    return f"{random.choice(ADJECTIVES)}{random.choice(NOUNS)}{random.randint(100, 999)}"


# ============================================================
# USER MODEL
# ============================================================
class User(AbstractUser):
    """
    Custom User model for Solace.
    Extends Django's AbstractUser with anonymity, PUP-OUS context,
    and mental health app-specific fields.
    """

    class UserType(models.TextChoices):
        STUDENT = 'student', 'Student'
        WORKING_STUDENT = 'working_student', 'Working Student'
        PEER_COUNSELOR = 'peer_counselor', 'Peer Counselor'
        MODERATOR = 'moderator', 'Moderator'
        ADMIN = 'admin', 'Admin'

    class StatusChoice(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        NEED_SPACE = 'need_space', 'Need Space'
        DO_NOT_DISTURB = 'dnd', 'Do Not Disturb'
        CUSTOM = 'custom', 'Custom'

    class ThemeChoice(models.TextChoices):
        LIGHT = 'light', 'Light Mode'
        DARK = 'dark', 'Dark Mode'

    # --- Anonymity ---
    alias = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        help_text="Auto-generated anonymous code name (e.g., GentleOwl)"
    )
    avatar = models.CharField(
        max_length=50,
        default='default',
        help_text="Selected avatar identifier"
    )

    # --- PUP-OUS Context ---
    user_type = models.CharField(
        max_length=20,
        choices=UserType.choices,
        default=UserType.STUDENT,
    )
    pup_student_id = models.CharField(
        max_length=30,
        blank=True,
        null=True,
        help_text="PUP-OUS Student ID for verification"
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="Whether the student identity has been verified"
    )

    # --- Status & Preferences ---
    status = models.CharField(
        max_length=20,
        choices=StatusChoice.choices,
        default=StatusChoice.AVAILABLE,
    )
    custom_status = models.CharField(
        max_length=100,
        blank=True,
        help_text="Custom status message"
    )
    bio = models.TextField(
        max_length=300,
        blank=True,
        help_text="Short bio (visible to community)"
    )
    theme = models.CharField(
        max_length=10,
        choices=ThemeChoice.choices,
        default=ThemeChoice.LIGHT,
    )

    # --- Privacy & Consent ---
    consent_given = models.BooleanField(
        default=False,
        help_text="User has agreed to privacy policy and terms"
    )
    consent_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When consent was given"
    )
    data_sharing_mood = models.BooleanField(
        default=False,
        help_text="Consent to include anonymized mood data in research"
    )
    data_sharing_journal = models.BooleanField(
        default=False,
        help_text="Consent to include anonymized journal data in research"
    )
    
    # --- Notification Preferences ---
    notify_mood_reminder = models.BooleanField(
        default=True,
        help_text="Receive daily mood check-in reminders"
    )
    notify_journal_nudge = models.BooleanField(
        default=True,
        help_text="Receive journaling nudges after 3 days of inactivity"
    )
    notify_selfcare_reminder = models.BooleanField(
        default=True,
        help_text="Receive daily self-care checklist reminders"
    )
    notify_community_messages = models.BooleanField(
        default=True,
        help_text="Receive notifications for community messages"
    )
    notify_affirmations = models.BooleanField(
        default=True,
        help_text="Receive daily affirmation messages"
    )
    
    # --- Tracking ---
    last_mood_checkin = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last time user completed a mood check-in"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.alias} ({self.get_user_type_display()})"

    def save(self, *args, **kwargs):
        # Auto-generate alias if not set
        if not self.alias:
            self.alias = generate_alias()
        super().save(*args, **kwargs)

    @property
    def display_name(self):
        """Always return alias — never expose real name in community."""
        return self.alias
    
    

class ConsentLog(models.Model):
    """
    Audit trail for all consent changes.
    Required by RA 10173 — must track when and what consent was given/revoked.
    """

    class ConsentAction(models.TextChoices):
        GRANTED = 'granted', 'Consent Granted'
        REVOKED = 'revoked', 'Consent Revoked'
        UPDATED = 'updated', 'Consent Updated'

    user = models.ForeignKey(
        'User',
        on_delete=models.CASCADE,
        related_name='consent_logs',
    )
    action = models.CharField(
        max_length=10,
        choices=ConsentAction.choices,
    )
    consent_type = models.CharField(
        max_length=50,
        help_text="Which consent was changed (e.g., 'terms', 'mood_sharing', 'journal_sharing')"
    )
    previous_value = models.BooleanField(
        null=True,
        help_text="Previous consent state"
    )
    new_value = models.BooleanField(
        help_text="New consent state"
    )
    ip_address = models.GenericIPAddressField(
        null=True, blank=True,
        help_text="IP address when consent was changed"
    )
    user_agent = models.TextField(
        blank=True,
        help_text="Browser/device info when consent was changed"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Consent Log'
        verbose_name_plural = 'Consent Logs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.alias} — {self.consent_type} — {self.get_action_display()}"


class DataExportRequest(models.Model):
    """
    Track data export requests (Download My Data).
    RA 10173 requires organizations to provide data portability.
    """

    class StatusChoice(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'

    user = models.ForeignKey(
        'User',
        on_delete=models.CASCADE,
        related_name='data_export_requests',
    )
    status = models.CharField(
        max_length=15,
        choices=StatusChoice.choices,
        default=StatusChoice.PENDING,
    )
    include_moods = models.BooleanField(default=True)
    include_journals = models.BooleanField(default=True)
    include_breathing = models.BooleanField(default=True)
    include_selfcare = models.BooleanField(default=True)
    include_profile = models.BooleanField(default=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Data Export Request'
        verbose_name_plural = 'Data Export Requests'
        ordering = ['-requested_at']

    def __str__(self):
        return f"{self.user.alias} — Export — {self.get_status_display()}"