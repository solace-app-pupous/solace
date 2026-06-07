from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class SolaceUserAdmin(UserAdmin):
    model = User
    list_display = ['alias', 'username', 'user_type', 'status', 'is_verified', 'is_staff', 'created_at']
    list_filter = ['user_type', 'status', 'is_verified', 'is_staff', 'theme']
    search_fields = ['alias', 'username', 'email']

    # Add custom fields to the admin form
    fieldsets = UserAdmin.fieldsets + (
        ('Solace Profile', {
            'fields': ('alias', 'avatar', 'user_type', 'status', 'custom_status', 'bio', 'theme'),
        }),
        ('PUP-OUS Verification', {
            'fields': ('pup_student_id', 'is_verified'),
        }),
        ('Privacy & Consent', {
            'fields': ('consent_given', 'consent_date', 'data_sharing_mood', 'data_sharing_journal'),
        }),
        ('Activity', {
            'fields': ('last_mood_checkin',),
        }),
    )