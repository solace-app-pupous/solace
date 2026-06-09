// ============================================================
// 🌿 SOLACE — Mood Check-In Component
// Chapter 2.6: "How are you feeling?"
// ============================================================

import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { MoodService } from '../../../../core/services/mood.service';
import {
  MoodType, MoodCheckinRequest, MoodEntry,
  MOOD_TYPES, TRIGGER_OPTIONS, INTENSITY_LABELS
} from '../../../../core/models/mood.model';

type CheckinStep = 'select' | 'details' | 'submitting' | 'success';

@Component({
  selector: 'app-mood-checkin',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './mood-checkin.html',
  styleUrls: ['./mood-checkin.scss']
})
export class MoodCheckinComponent implements OnInit {
  private moodService = inject(MoodService);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);

  // Data
  moods = MOOD_TYPES;
  triggers = TRIGGER_OPTIONS;
  intensityLabels = INTENSITY_LABELS;
  todayEntries: MoodEntry[] = [];

  // State
  step: CheckinStep = 'select';
  selectedMood: MoodType | null = null;
  intensity = 3;
  note = '';
  selectedTriggers: Set<string> = new Set();
  successMessage = '';
  successEmoji = '';
  isLoadingToday = true;

  // Computed
  get intensityLabel(): string {
    return this.intensityLabels[this.intensity] || '';
  }

  get intensityPercent(): number {
    return (this.intensity / 5) * 100;
  }

  get selectedTriggersArray(): string[] {
    return Array.from(this.selectedTriggers);
  }

  get todayCount(): number {
    return this.todayEntries.length;
  }

  ngOnInit(): void {
    this.loadTodayMoods();
  }

  // ── STEP 1: Select Mood ──
  selectMood(mood: MoodType): void {
    this.selectedMood = mood;
    this.step = 'details';
    this.cdr.detectChanges();
  }

  // ── STEP 2: Details ──
  toggleTrigger(trigger: string): void {
    if (this.selectedTriggers.has(trigger)) {
      this.selectedTriggers.delete(trigger);
    } else {
      this.selectedTriggers.add(trigger);
    }
  }

  isTriggerSelected(trigger: string): boolean {
    return this.selectedTriggers.has(trigger);
  }

  goBack(): void {
    if (this.step === 'details') {
      this.step = 'select';
    }
    this.cdr.detectChanges();
  }

  // ── STEP 3: Submit ──
  submitMood(): void {
    if (!this.selectedMood) return;

    this.step = 'submitting';
    this.cdr.detectChanges();

    const request: MoodCheckinRequest = {
      mood_type: this.selectedMood.key,
      intensity: this.intensity,
      note: this.note.trim() || undefined,
      triggers: this.selectedTriggersArray.length > 0 ? this.selectedTriggersArray : undefined
    };

    this.moodService.checkin(request).subscribe({
      next: (response) => {
        this.successMessage = response.message || 'Every feeling is valid. 💚';
        this.successEmoji = this.selectedMood?.emoji || '💚';
        this.step = 'success';
        this.cdr.detectChanges();

        // Auto-redirect after 3 seconds
        setTimeout(() => {
          this.router.navigate(['/dashboard']);
        }, 3000);
      },
      error: (err) => {
        console.error('Mood check-in failed:', err);
        this.step = 'details';
        this.cdr.detectChanges();
      }
    });
  }

  // ── Load Today's Moods ──
  loadTodayMoods(): void {
    this.isLoadingToday = true;
    this.moodService.getToday().subscribe({
      next: (data: any) => {
        this.todayEntries = data.entries || data || [];
        this.isLoadingToday = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.todayEntries = [];
        this.isLoadingToday = false;
        this.cdr.detectChanges();
      }
    });
  }

  // ── Navigation ──
  goToDashboard(): void {
    this.router.navigate(['/dashboard']);
  }

  checkInAgain(): void {
    this.selectedMood = null;
    this.intensity = 3;
    this.note = '';
    this.selectedTriggers.clear();
    this.step = 'select';
    this.loadTodayMoods();
    this.cdr.detectChanges();
  }

  // ── Helpers ──
  getMoodBgStyle(mood: MoodType): { [key: string]: string } {
    return { 'background-color': mood.color + '20', 'border-color': mood.color };
  }

  getMoodBgActiveStyle(mood: MoodType): { [key: string]: string } {
    return { 'background-color': mood.color + '40', 'border-color': mood.color };
  }
}