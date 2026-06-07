"""
SOLACE — Accounts URL Routes
Auth + Profile + Settings + Privacy
"""
from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from . import views
from . import privacy_views

app_name = 'accounts'

urlpatterns = [
    # --- JWT Authentication ---
    path('login/', TokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('register/', views.RegisterView.as_view(), name='register'),

    # --- Profile ---
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/update/', views.UpdateProfileView.as_view(), name='profile-update'),

    # --- Settings ---
    path('change-password/', views.change_password, name='change-password'),
    path('notifications/', views.NotificationSettingsView.as_view(), name='notifications'),

    # --- Choices ---
    path('avatars/', views.avatar_choices, name='avatar-choices'),
    path('statuses/', views.status_choices, name='status-choices'),
    path('themes/', views.theme_choices, name='theme-choices'),

    # --- Privacy & Consent (Ch 1.12) ---
    path('privacy/', privacy_views.privacy_dashboard, name='privacy-dashboard'),
    path('privacy/consent/', privacy_views.update_consent, name='update-consent'),
    path('privacy/export/', privacy_views.export_my_data, name='export-data'),
    path('privacy/history/', privacy_views.consent_history, name='consent-history'),
    path('privacy/delete-all/', privacy_views.delete_all_data, name='delete-all-data'),

    # --- Account Deletion ---
    path('consent/', views.ConsentView.as_view(), name='consent'),
    path('delete-account/', views.delete_account, name='delete-account'),
]