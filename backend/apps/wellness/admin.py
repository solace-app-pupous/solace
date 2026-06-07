from django.contrib import admin
from .models import SelfCareLog


@admin.register(SelfCareLog)
class SelfCareLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'completion_score', 'ate_meals', 'hydrated', 'enough_sleep', 'exercised']
    list_filter = ['date', 'completion_score']
    search_fields = ['user__alias']
    readonly_fields = ['completion_score', 'created_at']