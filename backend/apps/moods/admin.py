from django.contrib import admin
from .models import MoodEntry


@admin.register(MoodEntry)
class MoodEntryAdmin(admin.ModelAdmin):
    list_display = ['user', 'mood', 'intensity', 'created_at']
    list_filter = ['mood', 'intensity', 'created_at']
    search_fields = ['user__alias', 'note']
    readonly_fields = ['created_at']