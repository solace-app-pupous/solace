"""
SOLACE — Accounts URL Routes
Auth + Profile + Settings + Preferences
"""
from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from . import views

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

    # --- Choices (for frontend dropdowns) ---
    path('avatars/', views.avatar_choices, name='avatar-choices'),
    path('statuses/', views.status_choices, name='status-choices'),
    path('themes/', views.theme_choices, name='theme-choices'),

    # --- Consent & Account ---
    path('consent/', views.ConsentView.as_view(), name='consent'),
    path('delete-account/', views.delete_account, name='delete-account'),
]