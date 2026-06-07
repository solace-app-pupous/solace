"""
SOLACE — Journal & Diary Views
Full CRUD with search, filter, favorites, and stats
"""
from rest_framework import generics, permissions, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Avg, Sum

from .models import JournalEntry
from .serializers import (
    JournalCreateSerializer,
    JournalListSerializer,
    JournalDetailSerializer,
    JournalUpdateSerializer,
)


class JournalCreateView(generics.CreateAPIView):
    """
    POST /api/journals/
    Create a new journal entry.
    "Your thoughts are safe here."
    """
    serializer_class = JournalCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entry = serializer.save()
        return Response(
            {
                "message": "Journal entry saved. Your thoughts are safe here.",
                "id": entry.id,
                "title": entry.title,
                "word_count": entry.word_count,
            },
            status=status.HTTP_201_CREATED,
        )


class JournalListView(generics.ListAPIView):
    """
    GET /api/journals/
    List all journal entries (paginated, newest first).
    Supports search and filtering.

    Query params:
        ?search=keyword        — search in title and content
        ?mood_tag=happy         — filter by mood tag
        ?is_favorite=true       — filter favorites only
        ?ordering=-created_at   — sort order (default: newest)
    """
    serializer_class = JournalListSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter, DjangoFilterBackend]
    search_fields = ['title', 'content']
    filterset_fields = ['mood_tag', 'is_favorite']
    ordering_fields = ['created_at', 'updated_at', 'word_count']
    ordering = ['-created_at']

    def get_queryset(self):
        return JournalEntry.objects.filter(user=self.request.user)


class JournalDetailView(generics.RetrieveAPIView):
    """
    GET /api/journals/<id>/
    Read a single journal entry (full content).
    Users can ONLY access their own entries.
    """
    serializer_class = JournalDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return JournalEntry.objects.filter(user=self.request.user)


class JournalUpdateView(generics.UpdateAPIView):
    """
    PATCH /api/journals/<id>/update/
    Update a journal entry.
    """
    serializer_class = JournalUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return JournalEntry.objects.filter(user=self.request.user)

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        entry = self.get_object()
        return Response({
            "message": "Journal entry updated.",
            "id": entry.id,
            "word_count": entry.word_count,
        })


class JournalDeleteView(generics.DestroyAPIView):
    """
    DELETE /api/journals/<id>/delete/
    Permanently delete a journal entry.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return JournalEntry.objects.filter(user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        entry = self.get_object()
        title = entry.title
        entry.delete()
        return Response(
            {"message": f"Journal entry '{title}' has been deleted."},
            status=status.HTTP_200_OK,
        )


class JournalFavoritesView(generics.ListAPIView):
    """
    GET /api/journals/favorites/
    List only favorited/bookmarked entries.
    """
    serializer_class = JournalListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return JournalEntry.objects.filter(
            user=self.request.user,
            is_favorite=True,
        )


@api_view(['PATCH'])
@permission_classes([permissions.IsAuthenticated])
def toggle_favorite(request, pk):
    """
    PATCH /api/journals/<id>/favorite/
    Toggle favorite status on a journal entry.
    """
    try:
        entry = JournalEntry.objects.get(pk=pk, user=request.user)
    except JournalEntry.DoesNotExist:
        return Response(
            {"error": "Journal entry not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    entry.is_favorite = not entry.is_favorite
    entry.save(update_fields=['is_favorite'])

    action = "added to" if entry.is_favorite else "removed from"
    return Response({
        "message": f"'{entry.title}' {action} favorites.",
        "is_favorite": entry.is_favorite,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def journal_stats(request):
    """
    GET /api/journals/stats/
    Journal statistics for the current user.
    """
    entries = JournalEntry.objects.filter(user=request.user)
    total = entries.count()

    if total == 0:
        return Response({
            "total_entries": 0,
            "message": "You haven't written any journal entries yet. Start whenever you're ready.",
        })

    stats = entries.aggregate(
        total_words=Sum('word_count'),
        avg_words=Avg('word_count'),
    )

    # Most used mood tags
    mood_tags = (
        entries.exclude(mood_tag='')
        .values('mood_tag')
        .annotate(count=Count('mood_tag'))
        .order_by('-count')[:5]
    )

    favorites_count = entries.filter(is_favorite=True).count()

    return Response({
        "total_entries": total,
        "total_words": stats['total_words'] or 0,
        "average_words_per_entry": round(stats['avg_words'] or 0, 1),
        "favorites_count": favorites_count,
        "top_mood_tags": list(mood_tags),
    })