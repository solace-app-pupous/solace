"""
SOLACE — Accounts Views
Registration, Profile, Settings, Password, Notifications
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
    NotificationSettingsSerializer,
    ChangePasswordSerializer,
    ConsentSerializer,
    AVATAR_CHOICES,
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
    Get the current user's full profile.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UpdateProfileView(generics.UpdateAPIView):
    """
    PATCH /api/auth/profile/update/
    Update avatar, status, bio, theme.
    """
    serializer_class = UpdateProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return Response({
            "message": "Profile updated successfully!",
            "profile": response.data,
        })


class NotificationSettingsView(generics.UpdateAPIView):
    """
    PATCH /api/auth/notifications/
    Update notification preferences.
    """
    serializer_class = NotificationSettingsSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return Response({
            "message": "Notification settings updated!",
            "notifications": response.data,
        })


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


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """
    POST /api/auth/change-password/
    Change password — requires current password.
    """
    serializer = ChangePasswordSerializer(
        data=request.data,
        context={'request': request},
    )
    serializer.is_valid(raise_exception=True)
    request.user.set_password(serializer.validated_data['new_password'])
    request.user.save()
    return Response(
        {"message": "Password changed successfully!"},
        status=status.HTTP_200_OK,
    )


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def avatar_choices(request):
    """
    GET /api/auth/avatars/
    List all available avatar choices.
    """
    return Response(AVATAR_CHOICES)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def status_choices(request):
    """
    GET /api/auth/statuses/
    List all available status choices.
    """
    return Response([
        {'id': choice[0], 'label': choice[1]}
        for choice in User.StatusChoice.choices
    ])


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def theme_choices(request):
    """
    GET /api/auth/themes/
    List all available theme choices.
    """
    return Response([
        {'id': choice[0], 'label': choice[1]}
        for choice in User.ThemeChoice.choices
    ])


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_account(request):
    """
    DELETE /api/auth/delete-account/
    Permanently delete user account and ALL associated data.
    """
    user = request.user
    alias = user.alias
    user.delete()
    return Response(
        {"message": f"Account '{alias}' has been permanently deleted. All data wiped."},
        status=status.HTTP_200_OK,
    )