from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, ConsentLog, DataExportRequest


@admin.register(User)
class SolaceUserAdmin(UserAdmin):
    model = User
    list_display = ['alias', 'username', 'user_type', 'status', 'is_verified', 'is_staff', 'created_at']
    list_filter = ['user_type', 'status', 'is_verified', 'is_staff', 'theme']
    search_fields = ['alias', 'username', 'email']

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
        ('Notifications', {
            'fields': (
                'notify_mood_reminder', 'notify_journal_nudge',
                'notify_selfcare_reminder', 'notify_community_messages',
                'notify_affirmations',
            ),
        }),
        ('Activity', {
            'fields': ('last_mood_checkin',),
        }),
    )


@admin.register(ConsentLog)
class ConsentLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'consent_type', 'action', 'previous_value', 'new_value', 'created_at']
    list_filter = ['action', 'consent_type', 'created_at']
    search_fields = ['user__alias']
    readonly_fields = ['created_at']


@admin.register(DataExportRequest)
class DataExportRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'status', 'include_moods', 'include_journals', 'requested_at', 'completed_at']
    list_filter = ['status', 'requested_at']
    search_fields = ['user__alias']