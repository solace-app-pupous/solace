// ============================================================
// 🌿 SOLACE — Dashboard Component
// Chapter 2.5: "Welcome home."
// ============================================================

import { Component, OnInit, OnDestroy, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';
import { Subject, takeUntil } from 'rxjs';
import { DashboardService } from '../../core/services/dashboard.service';
import { DashboardResponse } from '../../core/models/dashboard.model';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss']
})
export class DashboardComponent implements OnInit, OnDestroy {
  private dashboardService = inject(DashboardService);
  private router = inject(Router);
  private destroy$ = new Subject<void>();

  dashboard: DashboardResponse | null = null;
  isLoading = true;
  hasError = false;
  currentTime = new Date();

  // Self-care progress percentage
  get selfCarePercent(): number {
    if (!this.dashboard?.selfcare) return 0;
    return Math.round((this.dashboard.selfcare.today_score / this.dashboard.selfcare.total_items) * 100);
  }

  // Self-care ring stroke offset (for SVG circle)
  get selfCareOffset(): number {
    const circumference = 2 * Math.PI * 54; // radius = 54
    return circumference - (this.selfCarePercent / 100) * circumference;
  }

  // Mood intensity bar width
  get moodIntensityPercent(): number {
    if (!this.dashboard?.mood?.latest) return 0;
    return (this.dashboard.mood.latest.intensity / 5) * 100;
  }

  // Stats for the quick stats bar
  get weeklyStats() {
    if (!this.dashboard) return [];
    return [
      {
        label: 'Moods',
        value: this.dashboard.mood.today_count,
        emoji: '😊',
        sublabel: 'today'
      },
      {
        label: 'Journal',
        value: this.dashboard.journal.total_entries,
        emoji: '📓',
        sublabel: 'entries'
      },
      {
        label: 'Breathe',
        value: this.dashboard.breathing.total_sessions,
        emoji: '🧘',
        sublabel: 'sessions'
      },
      {
        label: 'Self-Care',
        value: this.dashboard.selfcare.today_score,
        emoji: '✅',
        sublabel: `/ ${this.dashboard.selfcare.total_items}`
      }
    ];
  }

  ngOnInit(): void {
    this.loadDashboard();

    // Update time every minute
    setInterval(() => {
      this.currentTime = new Date();
    }, 60000);
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadDashboard(): void {
    this.isLoading = true;
    this.hasError = false;

    this.dashboardService.getDashboard()
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (data) => {
          this.dashboard = data;
          this.isLoading = false;
        },
        error: (err) => {
          console.error('Dashboard error:', err);
          this.hasError = true;
          this.isLoading = false;
        }
      });
  }

  // Navigation helpers
  navigateTo(route: string): void {
    this.router.navigate([route]);
  }

  goToMoodCheckin(): void {
    this.router.navigate(['/mood-checkin']);
  }

  goToJournal(): void {
    this.router.navigate(['/journal']);
  }

  goToBreathing(): void {
    this.router.navigate(['/breathe']);
  }

  goToSelfCare(): void {
    this.router.navigate(['/self-care']);
  }

  goToEmergency(): void {
    this.router.navigate(['/emergency']);
  }

  goToProgress(): void {
    this.router.navigate(['/progress']);
  }

  goToProfile(): void {
    this.router.navigate(['/profile']);
  }

  // Quick action handler
  onQuickAction(action: { route: string }): void {
    if (action.route) {
      this.router.navigate([action.route]);
    }
  }

  // Retry on error
  retry(): void {
    this.loadDashboard();
  }
}