"""
SOLACE — Emergency & Safety URL Routes
"""
from django.urls import path
from . import views

app_name = 'emergency'

urlpatterns = [
    # --- Crisis Hotlines (Public) ---
    path('hotlines/', views.CrisisHotlineListView.as_view(), name='hotlines'),

    # --- Personal Emergency Contacts ---
    path('contacts/', views.EmergencyContactListCreateView.as_view(), name='contacts'),
    path('contacts/<int:pk>/', views.EmergencyContactDetailView.as_view(), name='contact-detail'),

    # --- Panic Button ---
    path('panic/', views.panic_button, name='panic'),
]