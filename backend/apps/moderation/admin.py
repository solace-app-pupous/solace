from django.contrib import admin
from .models import FilteredWord, ModerationLog


@admin.register(FilteredWord)
class FilteredWordAdmin(admin.ModelAdmin):
    list_display = ['word', 'language', 'severity', 'is_active', 'created_at']
    list_filter = ['language', 'severity', 'is_active']
    list_editable = ['severity', 'is_active']
    search_fields = ['word']


@admin.register(ModerationLog)
class ModerationLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'content_type', 'severity', 'action_taken', 'flagged_words_preview', 'created_at']
    list_filter = ['content_type', 'severity', 'action_taken', 'created_at']
    search_fields = ['user__alias', 'original_text', 'flagged_words']
    readonly_fields = ['created_at']

    def flagged_words_preview(self, obj):
        return obj.flagged_words[:50] + '...' if len(obj.flagged_words) > 50 else obj.flagged_words
    flagged_words_preview.short_description = 'Flagged'