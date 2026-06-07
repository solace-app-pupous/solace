"""
SOLACE — Accounts URL Routes
JWT Authentication + Profile Management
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

    # --- Registration ---
    path('register/', views.RegisterView.as_view(), name='register'),

    # --- Profile ---
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/update/', views.UpdateProfileView.as_view(), name='profile-update'),

    # --- Consent ---
    path('consent/', views.ConsentView.as_view(), name='consent'),

    # --- Account Deletion ---
    path('delete-account/', views.delete_account, name='delete-account'),
]