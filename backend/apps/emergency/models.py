"""
SOLACE — Emergency & Safety Models
Personal emergency contacts + Philippine crisis hotlines
"""
from django.conf import settings
from django.db import models


class PersonalEmergencyContact(models.Model):
    """A user's personal emergency contact (parent, friend, etc.)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='emergency_contacts',
    )
    name = models.CharField(max_length=100)
    relationship = models.CharField(
        max_length=50,
        help_text="e.g., Parent, Sibling, Best Friend, Partner"
    )
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    is_primary = models.BooleanField(
        default=False,
        help_text="Primary emergency contact"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Emergency Contact'
        verbose_name_plural = 'Emergency Contacts'
        ordering = ['-is_primary', 'name']

    def __str__(self):
        return f"{self.name} ({self.relationship}) - {self.user.alias}"


class CrisisHotline(models.Model):
    """
    System-wide crisis hotlines.
    Pre-populated with Philippine mental health resources.
    """

    name = models.CharField(max_length=100)
    organization = models.CharField(max_length=200)
    phone = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    is_24_7 = models.BooleanField(
        default=False,
        help_text="Available 24/7"
    )
    is_active = models.BooleanField(default=True)
    display_order = models.IntegerField(default=0)

    class Meta:
        verbose_name = 'Crisis Hotline'
        verbose_name_plural = 'Crisis Hotlines'
        ordering = ['display_order', 'name']

    def __str__(self):
        return f"{self.name} - {self.phone}"