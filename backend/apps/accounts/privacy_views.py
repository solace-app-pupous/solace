"""
SOLACE — Privacy & Consent Views
Consent management, data export, data deletion, audit trail
RA 10173 (Data Privacy Act of the Philippines) compliant
"""
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone

from .models import User, ConsentLog, DataExportRequest


def _get_client_ip(request):
    """Extract client IP from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def _log_consent_change(user, consent_type, old_value, new_value, request):
    """Create an audit log entry for consent changes."""
    if old_value != new_value:
        action = 'granted' if new_value else 'revoked'
        ConsentLog.objects.create(
            user=user,
            action=action,
            consent_type=consent_type,
            previous_value=old_value,
            new_value=new_value,
            ip_address=_get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def privacy_dashboard(request):
    """
    GET /api/auth/privacy/
    Privacy dashboard — shows all consent states and data summary.
    """
    user = request.user

    # Count user's data
    from apps.moods.models import MoodEntry
    from apps.journals.models import JournalEntry
    from apps.wellness.models import BreathingSession, SelfCareLog
    from apps.emergency.models import PersonalEmergencyContact

    data_summary = {
        'mood_entries': MoodEntry.objects.filter(user=user).count(),
        'journal_entries': JournalEntry.objects.filter(user=user).count(),
        'breathing_sessions': BreathingSession.objects.filter(user=user).count(),
        'selfcare_logs': SelfCareLog.objects.filter(user=user).count(),
        'emergency_contacts': PersonalEmergencyContact.objects.filter(user=user).count(),
    }

    consent_states = {
        'terms_accepted': user.consent_given,
        'consent_date': user.consent_date,
        'mood_data_sharing': user.data_sharing_mood,
        'journal_data_sharing': user.data_sharing_journal,
    }

    # Recent consent changes
    recent_logs = ConsentLog.objects.filter(user=user).order_by('-created_at')[:5]
    consent_history = [
        {
            'action': log.get_action_display(),
            'consent_type': log.consent_type,
            'new_value': log.new_value,
            'date': log.created_at,
        }
        for log in recent_logs
    ]

    # Pending export requests
    pending_exports = DataExportRequest.objects.filter(
        user=user, status__in=['pending', 'processing']
    ).count()

    return Response({
        'alias': user.alias,
        'consent': consent_states,
        'data_summary': data_summary,
        'total_data_points': sum(data_summary.values()),
        'consent_history': consent_history,
        'pending_exports': pending_exports,
        'your_rights': [
            'You can view all your data at any time.',
            'You can export (download) all your data.',
            'You can delete your account and ALL data permanently.',
            'You can revoke any consent at any time.',
            'Your journal entries are private — only you can see them.',
            'Your real name is never shown to other users.',
        ],
    })


@api_view(['PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_consent(request):
    """
    PATCH /api/auth/privacy/consent/
    Update privacy consent settings with full audit logging.

    Body: {
        "consent_given": true,
        "data_sharing_mood": false,
        "data_sharing_journal": false
    }
    """
    user = request.user
    data = request.data

    changes = []

    # Track each consent change
    if 'consent_given' in data:
        old = user.consent_given
        new = data['consent_given']
        _log_consent_change(user, 'terms_and_conditions', old, new, request)
        user.consent_given = new
        if new and not old:
            user.consent_date = timezone.now()
        changes.append(f"Terms: {'accepted' if new else 'revoked'}")

    if 'data_sharing_mood' in data:
        old = user.data_sharing_mood
        new = data['data_sharing_mood']
        _log_consent_change(user, 'mood_data_sharing', old, new, request)
        user.data_sharing_mood = new
        changes.append(f"Mood sharing: {'enabled' if new else 'disabled'}")

    if 'data_sharing_journal' in data:
        old = user.data_sharing_journal
        new = data['data_sharing_journal']
        _log_consent_change(user, 'journal_data_sharing', old, new, request)
        user.data_sharing_journal = new
        changes.append(f"Journal sharing: {'enabled' if new else 'disabled'}")

    user.save()

    return Response({
        'message': 'Privacy settings updated.',
        'changes': changes,
        'consent': {
            'terms_accepted': user.consent_given,
            'consent_date': user.consent_date,
            'mood_data_sharing': user.data_sharing_mood,
            'journal_data_sharing': user.data_sharing_journal,
        },
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def export_my_data(request):
    """
    POST /api/auth/privacy/export/
    Request a data export (Download My Data).
    Returns all user data immediately as JSON.
    """
    user = request.user

    from apps.moods.models import MoodEntry
    from apps.journals.models import JournalEntry
    from apps.wellness.models import BreathingSession, SelfCareLog
    from apps.emergency.models import PersonalEmergencyContact

    # Build the export
    export_data = {
        'export_info': {
            'alias': user.alias,
            'exported_at': timezone.now().isoformat(),
            'format': 'JSON',
            'note': 'This is all the data Solace has about you.',
        },
        'profile': {
            'alias': user.alias,
            'user_type': user.get_user_type_display(),
            'status': user.status,
            'bio': user.bio,
            'theme': user.theme,
            'consent_given': user.consent_given,
            'consent_date': user.consent_date.isoformat() if user.consent_date else None,
            'data_sharing_mood': user.data_sharing_mood,
            'data_sharing_journal': user.data_sharing_journal,
            'created_at': user.created_at.isoformat(),
        },
        'mood_entries': list(
            MoodEntry.objects.filter(user=user).values(
                'mood', 'intensity', 'note', 'triggers', 'created_at'
            )
        ),
        'journal_entries': list(
            JournalEntry.objects.filter(user=user).values(
                'title', 'content', 'mood_tag', 'word_count',
                'is_favorite', 'created_at', 'updated_at'
            )
        ),
        'breathing_sessions': list(
            BreathingSession.objects.filter(user=user).values(
                'technique__name', 'cycles_completed', 'duration_seconds',
                'mood_before', 'mood_after', 'notes', 'completed_at'
            )
        ),
        'selfcare_logs': list(
            SelfCareLog.objects.filter(user=user).values(
                'date', 'ate_meals', 'took_vitamins', 'hydrated',
                'enough_sleep', 'exercised', 'went_outside',
                'connected_with_someone', 'completion_score', 'notes'
            )
        ),
        'emergency_contacts': list(
            PersonalEmergencyContact.objects.filter(user=user).values(
                'name', 'relationship', 'phone', 'email', 'is_primary'
            )
        ),
    }

    # Log the export request
    DataExportRequest.objects.create(
        user=user,
        status='completed',
        completed_at=timezone.now(),
    )

    # Log consent action
    ConsentLog.objects.create(
        user=user,
        action='updated',
        consent_type='data_export',
        previous_value=False,
        new_value=True,
        ip_address=_get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
    )

    return Response(export_data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def consent_history(request):
    """
    GET /api/auth/privacy/history/
    Full consent audit trail for the current user.
    """
    logs = ConsentLog.objects.filter(user=request.user)
    data = [
        {
            'action': log.get_action_display(),
            'consent_type': log.consent_type,
            'previous_value': log.previous_value,
            'new_value': log.new_value,
            'date': log.created_at,
            'ip_address': log.ip_address,
        }
        for log in logs
    ]

    return Response({
        'alias': request.user.alias,
        'total_events': len(data),
        'history': data,
    })


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_all_data(request):
    """
    DELETE /api/auth/privacy/delete-all/
    Nuclear option — delete ALL user data but keep account.
    Different from delete-account (which deletes everything including the account).
    """
    user = request.user

    from apps.moods.models import MoodEntry
    from apps.journals.models import JournalEntry
    from apps.wellness.models import BreathingSession, SelfCareLog
    from apps.emergency.models import PersonalEmergencyContact

    deleted = {
        'mood_entries': MoodEntry.objects.filter(user=user).delete()[0],
        'journal_entries': JournalEntry.objects.filter(user=user).delete()[0],
        'breathing_sessions': BreathingSession.objects.filter(user=user).delete()[0],
        'selfcare_logs': SelfCareLog.objects.filter(user=user).delete()[0],
        'emergency_contacts': PersonalEmergencyContact.objects.filter(user=user).delete()[0],
    }

    # Log this significant action
    ConsentLog.objects.create(
        user=user,
        action='updated',
        consent_type='data_deletion_all',
        previous_value=True,
        new_value=False,
        ip_address=_get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
    )

    return Response({
        'message': 'All your data has been permanently deleted. Your account remains active.',
        'deleted': deleted,
        'total_deleted': sum(deleted.values()),
    })