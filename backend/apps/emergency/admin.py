from django.contrib import admin
from .models import PersonalEmergencyContact, CrisisHotline


@admin.register(PersonalEmergencyContact)
class PersonalEmergencyContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'relationship', 'phone', 'user', 'is_primary']
    list_filter = ['is_primary', 'relationship']
    search_fields = ['name', 'user__alias']


@admin.register(CrisisHotline)
class CrisisHotlineAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization', 'phone', 'is_24_7', 'is_active', 'display_order']
    list_filter = ['is_24_7', 'is_active']
    search_fields = ['name', 'organization']
    list_editable = ['display_order', 'is_active']