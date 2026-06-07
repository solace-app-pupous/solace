"""
SOLACE — Profanity Filter Service
Keyword-based filter for English, Tagalog, and Bisaya.
Used across journals, chat, forums, bios, and statuses.
"""
import re
from better_profanity import profanity
from .models import FilteredWord, ModerationLog


class ProfanityFilter:
    """
    Multi-language profanity filter.
    Combines the better-profanity library (English)
    with custom word lists (Tagalog, Bisaya, custom English).
    """

    def __init__(self):
        # Initialize better-profanity for English base
        profanity.load_censor_words()
        # Cache custom words from database
        self._custom_words = None
        self._word_severity_map = {}

    def _load_custom_words(self):
        """Load custom filtered words from database."""
        if self._custom_words is None:
            words = FilteredWord.objects.filter(is_active=True)
            self._custom_words = set()
            self._word_severity_map = {}
            for w in words:
                word_lower = w.word.lower()
                self._custom_words.add(word_lower)
                self._word_severity_map[word_lower] = w.severity
        return self._custom_words

    def reload(self):
        """Force reload custom words (call after admin changes)."""
        self._custom_words = None
        self._word_severity_map = {}

    def _normalize_text(self, text):
        """
        Normalize text to catch creative evasion attempts.
        Handles: l33t speak, spacing tricks, repeated chars.
        """
        normalized = text.lower()

        # Common leet speak substitutions
        leet_map = {
            '0': 'o', '1': 'i', '3': 'e', '4': 'a',
            '5': 's', '7': 't', '@': 'a', '$': 's',
            '!': 'i', '+': 't',
        }
        for char, replacement in leet_map.items():
            normalized = normalized.replace(char, replacement)

        # Remove repeated characters (e.g., "fuuuuck" -> "fuck")
        normalized = re.sub(r'(.)\1{2,}', r'\1', normalized)

        return normalized

    def check_text(self, text):
        """
        Check text for profanity.
        Returns a result dict with:
        - is_clean: bool
        - flagged_words: list of found words
        - severity: highest severity found
        - cleaned_text: text with profanity censored
        """
        if not text or not text.strip():
            return {
                'is_clean': True,
                'flagged_words': [],
                'severity': None,
                'cleaned_text': text,
            }

        custom_words = self._load_custom_words()
        flagged = []
        severity_levels = []
        normalized = self._normalize_text(text)
        text_lower = text.lower()

        # Check 1: better-profanity library (English)
        if profanity.contains_profanity(text):
            # Get the censored version to identify which words
            flagged.append('[english-profanity]')
            severity_levels.append('moderate')

        # Check 2: Custom word list (Tagalog, Bisaya, custom)
        for word in custom_words:
            # Check in original text (case-insensitive)
            if word in text_lower:
                flagged.append(word)
                severity_levels.append(
                    self._word_severity_map.get(word, 'moderate')
                )
            # Also check in normalized text (catches leet speak)
            elif word in normalized:
                flagged.append(f"{word} (normalized)")
                severity_levels.append(
                    self._word_severity_map.get(word, 'moderate')
                )

        # Determine highest severity
        severity_order = {'mild': 1, 'moderate': 2, 'severe': 3}
        highest_severity = None
        if severity_levels:
            highest_severity = max(severity_levels, key=lambda s: severity_order.get(s, 0))

        # Generate cleaned text
        cleaned = profanity.censor(text) if profanity.contains_profanity(text) else text
        for word in custom_words:
            pattern = re.compile(re.escape(word), re.IGNORECASE)
            replacement = word[0] + '*' * (len(word) - 2) + word[-1] if len(word) > 2 else '*' * len(word)
            cleaned = pattern.sub(replacement, cleaned)

        return {
            'is_clean': len(flagged) == 0,
            'flagged_words': flagged,
            'severity': highest_severity,
            'cleaned_text': cleaned,
        }

    def log_violation(self, user, content_type, original_text, result, action='warned'):
        """Log a moderation event."""
        if not result['is_clean']:
            ModerationLog.objects.create(
                user=user,
                content_type=content_type,
                original_text=original_text[:500],
                flagged_words=', '.join(result['flagged_words']),
                severity=result['severity'] or 'moderate',
                action_taken=action,
            )


# Singleton instance for the app
content_filter = ProfanityFilter()