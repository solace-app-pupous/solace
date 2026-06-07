from django.contrib import admin
from .models import SelfCareLog, BreathingTechnique, BreathingSession, WelcomeMessage


@admin.register(SelfCareLog)
class SelfCareLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'completion_score', 'ate_meals', 'hydrated', 'enough_sleep', 'exercised']
    list_filter = ['date', 'completion_score']
    search_fields = ['user__alias']
    readonly_fields = ['completion_score', 'created_at']


@admin.register(BreathingTechnique)
class BreathingTechniqueAdmin(admin.ModelAdmin):
    list_display = ['emoji', 'name', 'category', 'difficulty', 'inhale_seconds', 'hold_seconds', 'exhale_seconds', 'default_cycles', 'is_active', 'display_order']
    list_filter = ['category', 'difficulty', 'is_active']
    list_editable = ['display_order', 'is_active']
    search_fields = ['name']


@admin.register(BreathingSession)
class BreathingSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'technique', 'cycles_completed', 'duration_seconds', 'mood_before', 'mood_after', 'completed_at']
    list_filter = ['technique', 'completed_at']
    search_fields = ['user__alias']


@admin.register(WelcomeMessage)
class WelcomeMessageAdmin(admin.ModelAdmin):
    list_display = ['category', 'time_of_day', 'mood_context', 'message_preview', 'author', 'is_active']
    list_filter = ['category', 'time_of_day', 'mood_context', 'is_active']
    list_editable = ['is_active']
    search_fields = ['message', 'author']

    def message_preview(self, obj):
        return obj.message[:60] + '...' if len(obj.message) > 60 else obj.message
    message_preview.short_description = 'Message'