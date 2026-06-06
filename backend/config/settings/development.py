"""
SOLACE - Development Settings
Dev PC: C:\Users\Admin (192.168.30.211)
"""
from .base import *

DEBUG = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '192.168.30.211']

CORS_ALLOW_ALL_ORIGINS = True

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

print("🌿 Solace — Development Mode (192.168.30.211)")