import { Component, OnInit, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { JournalService, JournalEntry, JournalStats } from '../../services/journal.service';

@Component({
  selector: 'app-journal-list',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './journal-list.html',
  styleUrl: './journal-list.scss',
})
export class JournalListComponent implements OnInit {
  private journalService = inject(JournalService);
  private router = inject(Router);

  // State
  loading = signal(true);
  entries = signal<JournalEntry[]>([]);
  stats = signal<JournalStats | null>(null);
  totalCount = signal(0);
  hasNext = signal(false);
  currentPage = signal(1);

  // Filters
  searchQuery = signal('');
  selectedMood = signal<string | null>(null);
  showFavoritesOnly = signal(false);
  activeView = signal<'all' | 'favorites' | 'stats'>('all');

  // Mood options for filter
  moodOptions = [
    { value: 'happy', emoji: '😊' },
    { value: 'grateful', emoji: '🙏' },
    { value: 'calm', emoji: '😌' },
    { value: 'hopeful', emoji: '🌟' },
    { value: 'energetic', emoji: '⚡' },
    { value: 'loved', emoji: '🥰' },
    { value: 'tired', emoji: '😴' },
    { value: 'anxious', emoji: '😰' },
    { value: 'sad', emoji: '😢' },
    { value: 'stressed', emoji: '🤯' },
    { value: 'angry', emoji: '😡' },
    { value: 'lonely', emoji: '🥺' },
  ];

  ngOnInit() {
    this.loadEntries();
    this.loadStats();
  }

  loadEntries() {
    this.loading.set(true);
    this.journalService
      .list({
        search: this.searchQuery() || undefined,
        mood_tag: this.selectedMood() || undefined,
        is_favorite: this.showFavoritesOnly() || undefined,
        page: this.currentPage(),
      })
      .subscribe({
        next: (res) => {
          this.entries.set(res.results);
          this.totalCount.set(res.count);
          this.hasNext.set(!!res.next);
          this.loading.set(false);
        },
        error: () => {
          this.entries.set([]);
          this.loading.set(false);
        },
      });
  }

  loadStats() {
    this.journalService.stats().subscribe({
      next: (s) => this.stats.set(s),
      error: () => this.stats.set(null),
    });
  }

  onSearch() {
    this.currentPage.set(1);
    this.loadEntries();
  }

  clearSearch() {
    this.searchQuery.set('');
    this.currentPage.set(1);
    this.loadEntries();
  }

  filterByMood(mood: string | null) {
    this.selectedMood.set(this.selectedMood() === mood ? null : mood);
    this.currentPage.set(1);
    this.loadEntries();
  }

  toggleFavoritesView() {
    this.showFavoritesOnly.update((v) => !v);
    this.currentPage.set(1);
    this.loadEntries();
  }

  setView(view: 'all' | 'favorites' | 'stats') {
    this.activeView.set(view);
    if (view === 'favorites') {
      this.showFavoritesOnly.set(true);
      this.loadEntries();
    } else if (view === 'all') {
      this.showFavoritesOnly.set(false);
      this.selectedMood.set(null);
      this.searchQuery.set('');
      this.currentPage.set(1);
      this.loadEntries();
    }
  }

  toggleFavorite(entry: JournalEntry, event: Event) {
    event.stopPropagation();
    this.journalService.toggleFavorite(entry.id).subscribe({
      next: () => {
        // Toggle locally
        const updated = this.entries().map((e) =>
          e.id === entry.id ? { ...e, is_favorite: !e.is_favorite } : e
        );
        this.entries.set(updated);
        this.loadStats();
      },
    });
  }

  deleteEntry(entry: JournalEntry, event: Event) {
    event.stopPropagation();
    if (confirm(`Delete "${entry.title}"? This cannot be undone.`)) {
      this.journalService.delete(entry.id).subscribe({
        next: () => {
          this.entries.update((list) => list.filter((e) => e.id !== entry.id));
          this.totalCount.update((c) => c - 1);
          this.loadStats();
        },
      });
    }
  }

  nextPage() {
    if (this.hasNext()) {
      this.currentPage.update((p) => p + 1);
      this.loadEntries();
    }
  }

  prevPage() {
    if (this.currentPage() > 1) {
      this.currentPage.update((p) => p - 1);
      this.loadEntries();
    }
  }

  goToEntry(id: number) {
    this.router.navigate(['/journal', id]);
  }

  goToWrite() {
    this.router.navigate(['/journal/write']);
  }

  goToEdit(id: number, event: Event) {
    event.stopPropagation();
    this.router.navigate(['/journal/write', id]);
  }

  getMoodEmoji(mood: string | null): string {
    const found = this.moodOptions.find((m) => m.value === mood);
    return found?.emoji || '';
  }

  goBack() {
    this.router.navigate(['/dashboard']);
  }
}