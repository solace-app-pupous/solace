from django.contrib import admin
from .models import JournalEntry


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'mood_tag', 'word_count', 'is_favorite', 'created_at']
    list_filter = ['mood_tag', 'is_favorite', 'created_at']
    search_fields = ['user__alias', 'title']
    readonly_fields = ['word_count', 'created_at', 'updated_at']