// ============================================================
// 🌿 SOLACE — Dashboard Component
// Chapter 2.5: "Welcome home."
// ============================================================

import { Component, OnInit, OnDestroy, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';
import { Subject, takeUntil } from 'rxjs';
import { DashboardService } from '../../../../core/services/dashboard.service';
import { DashboardResponse } from '../../../../core/models/dashboard.model';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './dashboard.html',
  styleUrls: ['./dashboard.scss']
})
export class DashboardComponent implements OnInit, OnDestroy {
  private dashboardService = inject(DashboardService);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);
  private destroy$ = new Subject<void>();

  dashboard: DashboardResponse | null = null;
  isLoading = true;
  hasError = false;

  get selfCarePercent(): number {
    if (!this.dashboard?.selfcare) return 0;
    const total = this.dashboard.selfcare.total_items || 7;
    return Math.round((this.dashboard.selfcare.today_score / total) * 100);
  }

  get selfCareOffset(): number {
    const circumference = 2 * Math.PI * 54;
    return circumference - (this.selfCarePercent / 100) * circumference;
  }

  get moodIntensityPercent(): number {
    if (!this.dashboard?.mood?.latest) return 0;
    return (this.dashboard.mood.latest.intensity / 5) * 100;
  }

  get weeklyStats() {
    if (!this.dashboard) return [];
    return [
      { emoji: '😊', value: this.dashboard.mood.today_count || 0, sublabel: 'today' },
      { emoji: '📓', value: this.dashboard.journal.total_entries || 0, sublabel: 'entries' },
      { emoji: '🧘', value: this.dashboard.breathing.total_sessions || 0, sublabel: 'sessions' },
      { emoji: '✅', value: this.dashboard.selfcare.today_score || 0, sublabel: `/ ${this.dashboard.selfcare.total_items || 7}` }
    ];
  }

  ngOnInit(): void {
    this.loadDashboard();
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
        next: (data: any) => {
          this.dashboard = this.mapResponse(data);
          this.isLoading = false;
          this.cdr.detectChanges();
        },
        error: () => {
          this.hasError = true;
          this.isLoading = false;
          this.cdr.detectChanges();
        }
      });
  }

  /**
   * Maps the raw API response to our DashboardResponse interface.
   * The backend returns greeting/affirmation as plain strings,
   * but our template expects structured objects.
   */
  private mapResponse(data: any): DashboardResponse {
    return {
      greeting: {
        message: typeof data.greeting === 'string' ? data.greeting : data.greeting?.message || '',
        emoji: data.greeting?.emoji || this.getTimeEmoji(data.time_of_day),
        time_of_day: data.time_of_day || data.greeting?.time_of_day || ''
      },
      affirmation: {
        message: typeof data.affirmation === 'string' ? data.affirmation : data.affirmation?.message || '',
        category: data.affirmation?.category || 'general'
      },
      quote: data.quote || null,
      nudge: data.nudge || null,
      encouragement: data.encouragement || null,
      profile: {
        alias: data.profile?.alias || '',
        avatar: data.profile?.avatar || '',
        avatar_emoji: data.profile?.avatar_emoji || '🙂',
        display_name: data.profile?.display_name || data.profile?.alias || '',
        status: data.profile?.status || 'available',
        custom_status: data.profile?.custom_status || '',
        theme_preference: data.profile?.theme_preference || 'light',
        member_since: data.profile?.member_since || '',
        consent_given: data.profile?.consent_given ?? false
      },
      mood: {
        latest: data.mood?.latest || null,
        today_count: data.mood?.today_count || 0,
        streak: data.mood?.streak || 0,
        total_entries: data.mood?.total_entries || 0
      },
      journal: {
        latest: data.journal?.latest || null,
        total_entries: data.journal?.total_entries || 0,
        total_words: data.journal?.total_words || 0,
        favorites_count: data.journal?.favorites_count || 0
      },
      selfcare: {
        today_score: data.selfcare?.today_score ?? data.selfcare?.score ?? 0,
        total_items: data.selfcare?.total_items ?? data.selfcare?.total ?? 7,
        items_completed: data.selfcare?.items_completed || [],
        items_remaining: data.selfcare?.items_remaining || [],
        encouragement: data.selfcare?.encouragement || data.selfcare?.message || 'How are you taking care of yourself today?',
        streak: data.selfcare?.streak || 0,
        logged_today: data.selfcare?.logged_today ?? false
      },
      breathing: {
        last_session: data.breathing?.last_session || null,
        total_sessions: data.breathing?.total_sessions || 0,
        total_minutes: data.breathing?.total_minutes || 0,
        favorite_technique: data.breathing?.favorite_technique || null
      },
      emergency: {
        primary_contact: data.emergency?.primary_contact || null,
        primary_contact_phone: data.emergency?.primary_contact_phone || null,
        personal_contacts_count: data.emergency?.personal_contacts_count ?? data.emergency?.contacts_count ?? 0,
        hotlines_count: data.emergency?.hotlines_count ?? data.emergency?.hotlines?.length ?? 5
      },
      quick_actions: (data.quick_actions || []).map((a: any) => ({
        label: a.label || a.text || '',
        icon: a.icon || a.emoji || '',
        route: a.route || a.url || a.action || ''
      })),
      closing: data.closing || data.message || 'If ever you need help, we are just right here.'
    };
  }

  private getTimeEmoji(timeOfDay: string): string {
    switch (timeOfDay) {
      case 'morning':   return '☀️';
      case 'afternoon': return '🌤️';
      case 'evening':   return '🌅';
      case 'night':     return '🌙';
      default:          return '🌿';
    }
  }

  navigateTo(route: string): void { this.router.navigate([route]); }
  goToMoodCheckin(): void { this.router.navigate(['/mood']); }
  goToJournal(): void { this.router.navigate(['/journal']); }
  goToBreathing(): void { this.router.navigate(['/breathe']); }
  goToSelfCare(): void { this.router.navigate(['/selfcare']); }
  goToEmergency(): void { this.router.navigate(['/emergency']); }
  goToProgress(): void { this.router.navigate(['/progress']); }
  goToProfile(): void { this.router.navigate(['/profile']); }

  onQuickAction(action: { route: string }): void {
    if (action.route) this.router.navigate([action.route]);
  }

  retry(): void { this.loadDashboard(); }
}