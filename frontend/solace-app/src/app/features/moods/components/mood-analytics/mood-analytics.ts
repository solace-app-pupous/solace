import { Component, OnInit, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import {
  MoodAnalyticsService,
  CalendarResponse,
  CalendarDay,
  PatternResponse,
  MoodSummary,
  WeeklyTrend,
} from '../../services/mood-analytics.service';

@Component({
  selector: 'app-mood-analytics',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './mood-analytics.html',
  styleUrl: './mood-analytics.scss',
})
export class MoodAnalyticsComponent implements OnInit {
  private analyticsService = inject(MoodAnalyticsService);
  private router = inject(Router);

  // State
  loading = signal(true);
  activeTab = signal<'overview' | 'calendar' | 'insights'>('overview');

  // Data
  calendar = signal<CalendarResponse | null>(null);
  patterns = signal<PatternResponse | null>(null);
  summary = signal<MoodSummary | null>(null);
  weeklyTrends = signal<WeeklyTrend[]>([]);

  // Calendar navigation
  currentMonth = signal(new Date().getMonth() + 1); // 1-12
  currentYear = signal(new Date().getFullYear());

  // Computed
  monthName = computed(() => {
    const date = new Date(this.currentYear(), this.currentMonth() - 1);
    return date.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
  });

  calendarGrid = computed(() => {
    const cal = this.calendar();
    if (!cal) return [];

    const firstDay = new Date(cal.year, cal.month - 1, 1).getDay(); // 0=Sun
    const grid: (CalendarDay | null)[] = [];

    // Pad start
    for (let i = 0; i < firstDay; i++) {
      grid.push(null);
    }

    // Fill days
    for (let d = 1; d <= cal.days_in_month; d++) {
      const dayData = cal.calendar.find((c) => {
        const date = new Date(c.date);
        return date.getDate() === d;
      });
      grid.push(
        dayData || {
          date: `${cal.year}-${String(cal.month).padStart(2, '0')}-${String(d).padStart(2, '0')}`,
          dominant_mood: null,
          dominant_emoji: null,
          avg_intensity: null,
          entry_count: 0,
        }
      );
    }

    return grid;
  });

  // Max value for weekly chart scaling
  maxWeeklyIntensity = computed(() => {
    const trends = this.weeklyTrends();
    if (!trends.length) return 5;
    return Math.max(...trends.map((t) => t.avg_intensity || 0), 5);
  });

  ngOnInit() {
    this.loadAllData();
  }

  loadAllData() {
    this.loading.set(true);

    // Load all in parallel
    this.analyticsService.getCalendar(this.currentMonth(), this.currentYear()).subscribe({
      next: (data) => this.calendar.set(data),
      error: () => this.calendar.set(null),
    });

    this.analyticsService.getPatterns().subscribe({
      next: (data) => this.patterns.set(data),
      error: () => this.patterns.set(null),
    });

    this.analyticsService.getSummary(30).subscribe({
      next: (data) => {
        this.summary.set(data);
        this.loading.set(false);
      },
      error: () => {
        this.summary.set(null);
        this.loading.set(false);
      },
    });

    this.analyticsService.getWeeklyTrends().subscribe({
      next: (data) => this.weeklyTrends.set(data.weeks || []),
      error: () => this.weeklyTrends.set([]),
    });
  }

  // Calendar navigation
  prevMonth() {
    if (this.currentMonth() === 1) {
      this.currentMonth.set(12);
      this.currentYear.update((y) => y - 1);
    } else {
      this.currentMonth.update((m) => m - 1);
    }
    this.analyticsService
      .getCalendar(this.currentMonth(), this.currentYear())
      .subscribe((data) => this.calendar.set(data));
  }

  nextMonth() {
    const now = new Date();
    const current = new Date(this.currentYear(), this.currentMonth() - 1);
    if (current >= new Date(now.getFullYear(), now.getMonth())) return; // can't go future

    if (this.currentMonth() === 12) {
      this.currentMonth.set(1);
      this.currentYear.update((y) => y + 1);
    } else {
      this.currentMonth.update((m) => m + 1);
    }
    this.analyticsService
      .getCalendar(this.currentMonth(), this.currentYear())
      .subscribe((data) => this.calendar.set(data));
  }

  canGoNext(): boolean {
    const now = new Date();
    const current = new Date(this.currentYear(), this.currentMonth() - 1);
    return current < new Date(now.getFullYear(), now.getMonth());
  }

  isToday(day: CalendarDay | null): boolean {
    if (!day) return false;
    const today = new Date().toISOString().split('T')[0];
    return day.date === today;
  }

  setTab(tab: 'overview' | 'calendar' | 'insights') {
    this.activeTab.set(tab);
  }

  getMoodColor(mood: string | null): string {
    const colors: Record<string, string> = {
      happy: '#FFD93D',
      grateful: '#81C784',
      calm: '#90CAF9',
      hopeful: '#FFF176',
      energetic: '#FFB74D',
      loved: '#F48FB1',
      tired: '#B0BEC5',
      anxious: '#CE93D8',
      sad: '#90CAF9',
      stressed: '#EF9A9A',
      angry: '#EF5350',
      lonely: '#B39DDB',
    };
    return mood ? colors[mood] || 'var(--border)' : 'transparent';
  }

  getBarHeight(intensity: number | null): string {
    if (!intensity) return '0%';
    return `${(intensity / 5) * 100}%`;
  }

  getTrendIcon(trend: string): string {
    switch (trend) {
      case 'improving': return '📈';
      case 'increasing': return '📉';
      default: return '➡️';
    }
  }

  getTrendLabel(trend: string): string {
    switch (trend) {
      case 'improving': return 'Improving — your intensity is going down';
      case 'increasing': return 'Increasing — consider a breathing session';
      default: return 'Stable — you\'re maintaining balance';
    }
  }

  goToCheckin() {
    this.router.navigate(['/mood']);
  }

  goBack() {
    this.router.navigate(['/dashboard']);
  }
}