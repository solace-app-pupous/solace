import { Component, OnInit, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import {
  SelfcareService,
  SelfCareToday,
  SelfCareItem,
  SelfCareWeekly,
  SelfCareStats,
} from '../../services/selfcare.service';

@Component({
  selector: 'app-selfcare-tracker',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './selfcare-tracker.html',
  styleUrl: './selfcare-tracker.scss',
})
export class SelfcareTrackerComponent implements OnInit {
  private selfcareService = inject(SelfcareService);
  private router = inject(Router);

  loading = signal(true);
  saving = signal(false);
  saved = signal(false);
  activeView = signal<'today' | 'week' | 'stats'>('today');

  today = signal<SelfCareToday | null>(null);
  weekly = signal<SelfCareWeekly | null>(null);
  stats = signal<SelfCareStats | null>(null);
  notes = signal('');

  score = computed(() => {
    const t = this.today();
    if (!t || !t.items) return 0;
    return t.items.filter((i) => i.checked).length;
  });

  total = computed(() => {
    const t = this.today();
    return t?.items?.length || 7;
  });

  percentage = computed(() => {
    const t = this.total();
    return t > 0 ? Math.round((this.score() / t) * 100) : 0;
  });

  encouragement = computed(() => {
    const s = this.score();
    if (s === 0) return 'How are you taking care of yourself today?';
    if (s <= 2) return 'Small steps matter. Keep going!';
    if (s <= 4) return 'Good effort! Every small step counts.';
    if (s <= 5) return 'Great job! You are doing really well today.';
    if (s <= 6) return 'Amazing! You are taking great care of yourself!';
    return 'Perfect day! You are glowing!';
  });

  ringCircumference = 2 * Math.PI * 54;
  ringOffset = computed(() => {
    const pct = this.percentage();
    return this.ringCircumference - (pct / 100) * this.ringCircumference;
  });

  ngOnInit() { this.loadToday(); }

  loadToday() {
    this.loading.set(true);
    this.selfcareService.getToday().subscribe({
      next: (data) => {
        this.today.set(data);
        this.notes.set(data.notes || '');
        this.loading.set(false);
      },
      error: () => this.loading.set(false),
    });
  }

  loadWeekly() {
    this.selfcareService.getWeekly().subscribe({
      next: (data: any) => this.weekly.set(data),
      error: () => this.weekly.set(null),
    });
  }

  loadStats() {
    this.selfcareService.getStats().subscribe({
      next: (data: any) => this.stats.set(data),
      error: () => this.stats.set(null),
    });
  }

  setView(view: 'today' | 'week' | 'stats') {
    this.activeView.set(view);
    if (view === 'week') this.loadWeekly();
    if (view === 'stats') this.loadStats();
  }

  toggleItem(item: SelfCareItem) {
    item.checked = !item.checked;
    this.today.update((t) => (t ? { ...t, items: [...t.items] } : t));
    this.saved.set(false);
    this.autoSave();
  }

  private saveTimeout: any = null;

  autoSave() {
    if (this.saveTimeout) clearTimeout(this.saveTimeout);
    this.saveTimeout = setTimeout(() => this.save(), 800);
  }

  save() {
    const t = this.today();
    if (!t) return;
    this.saving.set(true);
    const items: Record<string, boolean> = {};
    t.items.forEach((i) => (items[i.key] = i.checked));
    const request = t.hasLogged
      ? this.selfcareService.updateToday(items, this.notes() || undefined)
      : this.selfcareService.saveToday(items, this.notes() || undefined);
    request.subscribe({
      next: (result) => {
        this.today.set(result);
        this.saving.set(false);
        this.saved.set(true);
        setTimeout(() => this.saved.set(false), 2000);
      },
      error: () => this.saving.set(false),
    });
  }

  onNotesChange(value: string) {
    this.notes.set(value);
    this.saved.set(false);
    this.autoSave();
  }

  getScoreColor(): string {
    const pct = this.percentage();
    if (pct >= 80) return '#4CAF50';
    if (pct >= 50) return '#FF8F00';
    return '#EF5350';
  }

  getWeekBarHeight(score: number | null): string {
    if (!score) return '0%';
    return `${(score / 7) * 100}%`;
  }

  getWeekBarColor(score: number | null): string {
    if (!score) return 'var(--border)';
    if (score >= 5) return '#4CAF50';
    if (score >= 3) return '#FF8F00';
    return '#EF5350';
  }

  goBack() { this.router.navigate(['/dashboard']); }
}
