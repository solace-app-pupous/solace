"""Seed profanity filter word lists for Tagalog, Bisaya, and custom English."""
from django.core.management.base import BaseCommand
from apps.moderation.models import FilteredWord


class Command(BaseCommand):
    help = 'Seeds profanity filter word lists'

    def handle(self, *args, **options):
        words = [
            # === TAGALOG — Common ===
            {'word': 'gago', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'gaga', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'tanga', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'bobo', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'boba', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'tarantado', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'ulol', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'loko', 'language': 'tl', 'severity': 'mild'},
            {'word': 'loka', 'language': 'tl', 'severity': 'mild'},
            {'word': 'inutil', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'gunggong', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'hayop ka', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'peste', 'language': 'tl', 'severity': 'mild'},
            {'word': 'kupal', 'language': 'tl', 'severity': 'severe'},
            {'word': 'pakyu', 'language': 'tl', 'severity': 'severe'},
            {'word': 'tangina', 'language': 'tl', 'severity': 'severe'},
            {'word': 'putangina', 'language': 'tl', 'severity': 'severe'},
            {'word': 'puta', 'language': 'tl', 'severity': 'severe'},
            {'word': 'punyeta', 'language': 'tl', 'severity': 'severe'},
            {'word': 'leche', 'language': 'tl', 'severity': 'mild'},
            {'word': 'siraulo', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'bwisit', 'language': 'tl', 'severity': 'mild'},
            {'word': 'hudas', 'language': 'tl', 'severity': 'mild'},
            {'word': 'demonyo', 'language': 'tl', 'severity': 'mild'},

            # === BISAYA — Common ===
            {'word': 'buang', 'language': 'bs', 'severity': 'moderate'},
            {'word': 'buanga', 'language': 'bs', 'severity': 'moderate'},
            {'word': 'animal', 'language': 'bs', 'severity': 'moderate'},
            {'word': 'yawa', 'language': 'bs', 'severity': 'severe'},
            {'word': 'bilat', 'language': 'bs', 'severity': 'severe'},
            {'word': 'pisti', 'language': 'bs', 'severity': 'moderate'},
            {'word': 'atay', 'language': 'bs', 'severity': 'mild'},
            {'word': 'giatay', 'language': 'bs', 'severity': 'moderate'},
            {'word': 'pisteng yawa', 'language': 'bs', 'severity': 'severe'},

            # === ENGLISH — Additional (beyond better-profanity) ===
            {'word': 'kys', 'language': 'en', 'severity': 'severe'},
            {'word': 'kill yourself', 'language': 'en', 'severity': 'severe'},
            {'word': 'go die', 'language': 'en', 'severity': 'severe'},
            {'word': 'kms', 'language': 'en', 'severity': 'severe'},
            {'word': 'retard', 'language': 'en', 'severity': 'severe'},
            {'word': 'retarded', 'language': 'en', 'severity': 'severe'},

            # === UNIVERSAL — Harmful phrases ===
            {'word': 'mamatay ka', 'language': 'all', 'severity': 'severe'},
            {'word': 'patayin kita', 'language': 'all', 'severity': 'severe'},
            {'word': 'magpakamatay', 'language': 'all', 'severity': 'severe'},
            {'word': 'walang kwenta', 'language': 'tl', 'severity': 'moderate'},
            {'word': 'walang silbi', 'language': 'tl', 'severity': 'moderate'},
        ]

        created_count = 0
        for word_data in words:
            _, created = FilteredWord.objects.get_or_create(
                word=word_data['word'],
                defaults=word_data,
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully seeded {created_count} filter words! '
                f'(Tagalog, Bisaya, English, Universal)'
            )
        )