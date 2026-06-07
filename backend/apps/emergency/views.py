"""
SOLACE — Emergency & Safety Views
Crisis hotlines, personal contacts, and panic button
"""
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import CrisisHotline, PersonalEmergencyContact
from .serializers import CrisisHotlineSerializer, EmergencyContactSerializer


# ============================================================
# CRISIS HOTLINES (Public — no auth required)
# ============================================================

class CrisisHotlineListView(generics.ListAPIView):
    """
    GET /api/emergency/hotlines/
    List all active Philippine crisis hotlines.
    No authentication required — anyone in crisis can access this.
    """
    serializer_class = CrisisHotlineSerializer
    permission_classes = [permissions.AllowAny]
    queryset = CrisisHotline.objects.filter(is_active=True)
    pagination_class = None  # No pagination — show all hotlines


# ============================================================
# PERSONAL EMERGENCY CONTACTS (Auth required)
# ============================================================

class EmergencyContactListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/emergency/contacts/ — List my emergency contacts
    POST /api/emergency/contacts/ — Add a new emergency contact
    Max 5 contacts per user.
    """
    serializer_class = EmergencyContactSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return PersonalEmergencyContact.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        contact = serializer.save()
        return Response(
            {
                "message": f"{contact.name} has been added as your emergency contact.",
                "contact": EmergencyContactSerializer(contact).data,
            },
            status=status.HTTP_201_CREATED,
        )


class EmergencyContactDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/emergency/contacts/<id>/ — View contact
    PATCH  /api/emergency/contacts/<id>/ — Update contact
    DELETE /api/emergency/contacts/<id>/ — Remove contact
    """
    serializer_class = EmergencyContactSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PersonalEmergencyContact.objects.filter(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        contact = self.get_object()
        name = contact.name
        contact.delete()
        return Response(
            {"message": f"{name} has been removed from your emergency contacts."},
            status=status.HTTP_200_OK,
        )


# ============================================================
# PANIC BUTTON
# ============================================================

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def panic_button(request):
    """
    GET /api/emergency/panic/
    The panic button — returns ALL emergency resources immediately.
    No authentication required. No delays. No barriers.

    When someone hits this, they need help NOW.
    """
    # Get all active hotlines
    hotlines = CrisisHotline.objects.filter(is_active=True)
    hotline_data = CrisisHotlineSerializer(hotlines, many=True).data

    # Get personal contacts if user is authenticated
    personal_contacts = []
    if request.user.is_authenticated:
        contacts = PersonalEmergencyContact.objects.filter(
            user=request.user
        ).order_by('-is_primary', 'name')
        personal_contacts = EmergencyContactSerializer(contacts, many=True).data

    # Priority contact (primary personal or first hotline)
    priority = None
    if personal_contacts:
        primary = next(
            (c for c in personal_contacts if c['is_primary']),
            personal_contacts[0]
        )
        priority = {
            "type": "personal",
            "name": primary['name'],
            "phone": primary['phone'],
            "relationship": primary['relationship'],
        }
    elif hotline_data:
        priority = {
            "type": "hotline",
            "name": hotline_data[0]['name'],
            "phone": hotline_data[0]['phone'],
            "organization": hotline_data[0]['organization'],
        }

    return Response({
        "message": "You are not alone. Help is available right now.",
        "priority_contact": priority,
        "crisis_hotlines": hotline_data,
        "personal_contacts": personal_contacts,
        "reminders": [
            "Breathe slowly. In for 4, out for 8.",
            "You have survived every bad day so far.",
            "It is okay to ask for help.",
            "This feeling is temporary. You are not.",
            "Someone cares about you right now.",
        ],
    })