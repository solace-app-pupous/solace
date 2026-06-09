import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import {
  BreathingService,
  BreathingTechnique,
  BreathingSession,
  BreathingStats,
} from '../../services/breathing.service';

@Component({
  selector: 'app-breathing-list',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './breathing-list.html',
  styleUrl: './breathing-list.scss',
})
export class BreathingListComponent implements OnInit {
  private breathingService = inject(BreathingService);
  private router = inject(Router);

  loading = signal(true);
  techniques = signal<BreathingTechnique[]>([]);
  sessions = signal<BreathingSession[]>([]);
  stats = signal<BreathingStats | null>(null);
  activeFilter = signal<string | null>(null);
  activeView = signal<'techniques' | 'history' | 'stats'>('techniques');

  categories = [
  { value: 'calming', label: '🍃 Calming' },
  { value: 'focus', label: '🎯 Focus' },
  { value: 'sleep', label: '🌙 Sleep' },
  { value: 'anxiety', label: '🫧 Anxiety' },
  { value: 'energizing', label: '⚡ Energy' },
];

  ngOnInit() {
    this.loadTechniques();
    this.loadStats();
  }

  loadTechniques() {
  this.loading.set(true);
  this.breathingService
    .getTechniques(this.activeFilter() || undefined)
    .subscribe({
      next: (data: any) => {
        // Handle both array and paginated response
        const techniques = Array.isArray(data) ? data : (data.results || []);
        this.techniques.set(techniques);
        this.loading.set(false);
      },
      error: () => {
        this.techniques.set([]);
        this.loading.set(false);
      },
    });
}

loadSessions() {
  this.breathingService.getSessions().subscribe({
    next: (data: any) => {
      const sessions = Array.isArray(data) ? data : (data.results || []);
      this.sessions.set(sessions);
    },
    error: () => this.sessions.set([]),
  });
}

loadStats() {
  this.breathingService.getStats().subscribe({
    next: (data: any) => this.stats.set(data),
    error: () => this.stats.set(null),
  });
}

  filterByCategory(category: string | null) {
    this.activeFilter.set(this.activeFilter() === category ? null : category);
    this.loadTechniques();
  }

  setView(view: 'techniques' | 'history' | 'stats') {
    this.activeView.set(view);
    if (view === 'history') this.loadSessions();
  }

  startSession(technique: BreathingTechnique) {
    this.router.navigate(['/breathe/session', technique.id]);
  }

  getDifficultyColor(difficulty: string): string {
    switch (difficulty) {
      case 'beginner': return 'var(--primary)';
      case 'intermediate': return 'var(--accent)';
      case 'advanced': return 'var(--danger)';
      default: return 'var(--text-secondary)';
    }
  }

  goBack() {
    this.router.navigate(['/dashboard']);
  }
}