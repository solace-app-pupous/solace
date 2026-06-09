import { Component, OnInit, OnDestroy, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, ActivatedRoute } from '@angular/router';
import { BreathingService, BreathingTechnique } from '../../services/breathing.service';

type Phase = 'inhale' | 'hold' | 'exhale' | 'hold_after';
type SessionState = 'setup' | 'countdown' | 'breathing' | 'complete';

@Component({
  selector: 'app-breathing-session',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './breathing-session.html',
  styleUrl: './breathing-session.scss',
})
export class BreathingSessionComponent implements OnInit, OnDestroy {
  private breathingService = inject(BreathingService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);

  // Technique
  technique = signal<BreathingTechnique | null>(null);
  loading = signal(true);

  // Session state
  state = signal<SessionState>('setup');
  currentPhase = signal<Phase>('inhale');
  phaseTimeLeft = signal(0);
  phaseDuration = signal(0);
  currentCycle = signal(1);
  totalCycles = signal(4);
  countdownValue = signal(3);

  // Timer
  private timerInterval: any = null;
  private sessionStartTime = 0;
  totalElapsed = signal(0);

  // Mood
  moodBefore = signal<string | null>(null);
  moodAfter = signal<string | null>(null);
  sessionNotes = signal('');

  // Animation
  circleScale = signal(0.4);
  circleOpacity = signal(0.6);

  // Modal
  showConfirmModal = signal(false);

  moodOptions = [
    { value: 'happy', emoji: '😊' },
    { value: 'calm', emoji: '😌' },
    { value: 'energetic', emoji: '⚡' },
    { value: 'tired', emoji: '😴' },
    { value: 'anxious', emoji: '😰' },
    { value: 'stressed', emoji: '🤯' },
    { value: 'sad', emoji: '😢' },
  ];

  // Computed
  phaseLabel = computed(() => {
    switch (this.currentPhase()) {
      case 'inhale': return 'Breathe In';
      case 'hold': return 'Hold';
      case 'exhale': return 'Breathe Out';
      case 'hold_after': return 'Hold';
    }
  });

  phaseColor = computed(() => {
    switch (this.currentPhase()) {
      case 'inhale': return '#4CAF50';
      case 'hold': return '#42A5F5';
      case 'exhale': return '#FF8F00';
      case 'hold_after': return '#42A5F5';
    }
  });

  phaseProgress = computed(() => {
    const duration = this.phaseDuration();
    if (!duration) return 0;
    return ((duration - this.phaseTimeLeft()) / duration) * 100;
  });

  overallProgress = computed(() => {
    const total = this.totalCycles();
    const current = this.currentCycle();
    return ((current - 1) / total) * 100;
  });

  elapsedDisplay = computed(() => {
    const secs = this.totalElapsed();
    const m = Math.floor(secs / 60);
    const s = secs % 60;
    return `${m}:${String(s).padStart(2, '0')}`;
  });

  ngOnInit() {
    const id = this.route.snapshot.paramMap.get('id');
    if (id) {
      this.breathingService.getTechnique(+id).subscribe({
        next: (tech) => {
          this.technique.set(tech);
          this.totalCycles.set(tech.recommended_cycles);
          this.loading.set(false);
        },
        error: () => {
          this.loading.set(false);
          this.router.navigate(['/breathe']);
        },
      });
    }
  }

  ngOnDestroy() {
    this.stopTimer();
  }

  // ── MOOD SELECTION ──
  selectMoodBefore(mood: string) {
    this.moodBefore.set(this.moodBefore() === mood ? null : mood);
  }

  selectMoodAfter(mood: string) {
    this.moodAfter.set(this.moodAfter() === mood ? null : mood);
  }

  // ── START SESSION ──
  startSession() {
    this.state.set('countdown');
    this.countdownValue.set(3);

    const countdownInterval = setInterval(() => {
      this.countdownValue.update((v) => v - 1);
      if (this.countdownValue() <= 0) {
        clearInterval(countdownInterval);
        this.beginBreathing();
      }
    }, 1000);
  }

  beginBreathing() {
    this.state.set('breathing');
    this.sessionStartTime = Date.now();
    this.currentCycle.set(1);
    this.startPhase('inhale');

    // Elapsed timer
    this.timerInterval = setInterval(() => {
      this.totalElapsed.set(Math.floor((Date.now() - this.sessionStartTime) / 1000));
    }, 1000);
  }

  startPhase(phase: Phase) {
    const tech = this.technique();
    if (!tech) return;

    this.currentPhase.set(phase);

    let duration = 0;
    switch (phase) {
      case 'inhale':
        duration = tech.inhale_seconds;
        this.animateCircle(1, 1, duration);
        break;
      case 'hold':
        duration = tech.hold_seconds;
        this.animateCircle(1, 0.9, duration);
        break;
      case 'exhale':
        duration = tech.exhale_seconds;
        this.animateCircle(0.4, 0.6, duration);
        break;
      case 'hold_after':
        duration = tech.hold_after_exhale_seconds;
        this.animateCircle(0.4, 0.5, duration);
        break;
    }

    if (duration === 0) {
      this.nextPhase();
      return;
    }

    this.phaseDuration.set(duration);
    this.phaseTimeLeft.set(duration);

    const phaseInterval = setInterval(() => {
      this.phaseTimeLeft.update((t) => t - 1);
      if (this.phaseTimeLeft() <= 0) {
        clearInterval(phaseInterval);
        this.nextPhase();
      }
    }, 1000);
  }

  nextPhase() {
    const tech = this.technique();
    if (!tech) return;

    const current = this.currentPhase();

    if (current === 'inhale') {
      if (tech.hold_seconds > 0) {
        this.startPhase('hold');
      } else {
        this.startPhase('exhale');
      }
    } else if (current === 'hold') {
      this.startPhase('exhale');
    } else if (current === 'exhale') {
      if (tech.hold_after_exhale_seconds > 0) {
        this.startPhase('hold_after');
      } else {
        this.completeCycle();
      }
    } else if (current === 'hold_after') {
      this.completeCycle();
    }
  }

  completeCycle() {
    if (this.currentCycle() >= this.totalCycles()) {
      this.finishSession();
    } else {
      this.currentCycle.update((c) => c + 1);
      this.startPhase('inhale');
    }
  }

  finishSession() {
    this.stopTimer();
    this.state.set('complete');
    this.circleScale.set(0.6);
    this.circleOpacity.set(0.8);
  }

  // ── SAVE SESSION ──
  saveSession() {
    const tech = this.technique();
    if (!tech) return;

    this.breathingService
      .completeSession({
        technique: tech.id,
        cycles_completed: this.currentCycle(),
        duration_seconds: this.totalElapsed(),
        mood_before: this.moodBefore() || undefined,
        mood_after: this.moodAfter() || undefined,
        notes: this.sessionNotes() || undefined,
      })
      .subscribe({
        next: () => this.router.navigate(['/breathe']),
        error: () => this.router.navigate(['/breathe']),
      });
  }

  // ── ANIMATION ──
  animateCircle(targetScale: number, targetOpacity: number, duration: number) {
    this.circleScale.set(targetScale);
    this.circleOpacity.set(targetOpacity);
  }

  // ── CONTROLS ──
  stopSession() {
    this.showConfirmModal.set(true);
  }

  confirmStop() {
    this.showConfirmModal.set(false);
    this.finishSession();
  }

  cancelStop() {
    this.showConfirmModal.set(false);
  }

  adjustCycles(delta: number) {
    const newVal = this.totalCycles() + delta;
    if (newVal >= 1 && newVal <= 20) {
      this.totalCycles.set(newVal);
    }
  }

  private stopTimer() {
    if (this.timerInterval) {
      clearInterval(this.timerInterval);
      this.timerInterval = null;
    }
  }

  goBack() {
    this.router.navigate(['/breathe']);
  }
}