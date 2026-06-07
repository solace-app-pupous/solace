"""
SOLACE — Content Moderation Views
Profanity checking and filter management
"""
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .services import content_filter
from .serializers import TextCheckSerializer
from .models import FilteredWord, ModerationLog


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def check_text(request):
    """
    POST /api/moderation/check/
    Check text for profanity before submitting.
    Returns whether the text is clean and provides a censored version.

    Body: { "text": "some text to check", "content_type": "chat" }
    """
    serializer = TextCheckSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    text = serializer.validated_data['text']
    content_type = serializer.validated_data['content_type']

    result = content_filter.check_text(text)

    # Log if not clean
    if not result['is_clean']:
        content_filter.log_violation(
            user=request.user,
            content_type=content_type,
            original_text=text,
            result=result,
            action='warned',
        )

    response_data = {
        'is_clean': result['is_clean'],
        'cleaned_text': result['cleaned_text'],
    }

    if not result['is_clean']:
        response_data['warning'] = 'Your message contains words that may be hurtful. Solace is a safe space for everyone.'
        response_data['severity'] = result['severity']
        response_data['flagged_count'] = len(result['flagged_words'])

    return Response(response_data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def clean_text(request):
    """
    POST /api/moderation/clean/
    Returns only the cleaned/censored version of the text.
    Useful for auto-cleaning before saving.

    Body: { "text": "some text to clean" }
    """
    text = request.data.get('text', '')
    if not text:
        return Response(
            {'error': 'No text provided.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    result = content_filter.check_text(text)
    return Response({
        'original_length': len(text),
        'cleaned_text': result['cleaned_text'],
        'was_modified': text != result['cleaned_text'],
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def filter_stats(request):
    """
    GET /api/moderation/stats/
    Moderation statistics (admin/moderator use).
    """
    total_words = FilteredWord.objects.filter(is_active=True).count()
    total_logs = ModerationLog.objects.count()

    by_language = {}
    for lang_code, lang_name in FilteredWord.LanguageChoice.choices:
        count = FilteredWord.objects.filter(language=lang_code, is_active=True).count()
        if count > 0:
            by_language[lang_name] = count

    by_severity = {}
    for sev_code, sev_name in FilteredWord.SeverityChoice.choices:
        count = FilteredWord.objects.filter(severity=sev_code, is_active=True).count()
        if count > 0:
            by_severity[sev_name] = count

    # Recent violations
    recent = ModerationLog.objects.count()

    return Response({
        'total_filtered_words': total_words,
        'by_language': by_language,
        'by_severity': by_severity,
        'total_violations_logged': total_logs,
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def reload_filter(request):
    """
    POST /api/moderation/reload/
    Reload the filter word cache after admin changes.
    """
    content_filter.reload()
    total = FilteredWord.objects.filter(is_active=True).count()
    return Response({
        'message': f'Filter reloaded successfully. {total} active words loaded.',
    })