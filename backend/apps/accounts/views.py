"""
SOLACE — Accounts Views
Registration, profile management, and consent
"""
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.utils import timezone

from .serializers import (
    RegisterSerializer,
    UserProfileSerializer,
    UpdateProfileSerializer,
    ConsentSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    POST /api/auth/register/
    Register a new PUP-OUS student.
    Auto-generates an anonymous alias.
    """
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "message": "Welcome to Solace! Your anonymous alias has been generated.",
                "alias": user.alias,
                "user_type": user.get_user_type_display(),
            },
            status=status.HTTP_201_CREATED,
        )


class ProfileView(generics.RetrieveAPIView):
    """
    GET /api/auth/profile/
    Get the current user's profile (their own data).
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UpdateProfileView(generics.UpdateAPIView):
    """
    PATCH /api/auth/profile/update/
    Update profile settings (avatar, status, bio, theme).
    """
    serializer_class = UpdateProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class ConsentView(generics.UpdateAPIView):
    """
    PATCH /api/auth/consent/
    Update privacy consent settings.
    """
    serializer_class = ConsentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def perform_update(self, serializer):
        if serializer.validated_data.get('consent_given'):
            serializer.save(consent_date=timezone.now())
        else:
            serializer.save()


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_account(request):
    """
    DELETE /api/auth/delete-account/
    Permanently delete user account and ALL associated data.
    "Delete My Account" = permanent wipe (Tester Zy's request).
    """
    user = request.user
    alias = user.alias
    user.delete()
    return Response(
        {"message": f"Account '{alias}' has been permanently deleted. All data wiped."},
        status=status.HTTP_200_OK,
    )