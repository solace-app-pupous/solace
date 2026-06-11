// ============================================
// 🫧 Bubble Wrap Pop — Solace Chapter 3.2
// Satisfying bubble popping stress relief
// ============================================

import { Component, OnInit, signal, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { SoundService } from '../../services/sound.service';

interface Bubble {
  id: number;
  popped: boolean;
  size: number;
  popAnimation: boolean;
}

@Component({
  selector: 'app-bubble-wrap',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './bubble-wrap.html',
  styleUrls: ['./bubble-wrap.scss']
})
export class BubbleWrapComponent implements OnInit {
  private sound = inject(SoundService);
  private router = inject(Router);

  // ── State ──
  bubbles = signal<Bubble[]>([]);
  poppedCount = signal(0);
  totalBubbles = signal(48);
  allPopped = signal(false);
  comboCount = signal(0);
  bestCombo = signal(0);
  showCelebration = signal(false);

  // ── Grid sizes ──
  gridOptions = [
    { label: '4×4', cols: 4, total: 16 },
    { label: '6×6', cols: 6, total: 36 },
    { label: '8×6', cols: 8, total: 48 },
    { label: '10×8', cols: 10, total: 80 },
  ];
  activeGrid = signal(2); // default 8×6
  gridCols = signal(8);

  // ── Timer for combo ──
  private comboTimer: any = null;

  ngOnInit(): void {
    this.generateBubbles();
  }

  // ── Generate Bubble Grid ──
  generateBubbles(): void {
    const total = this.gridOptions[this.activeGrid()].total;
    this.totalBubbles.set(total);
    this.gridCols.set(this.gridOptions[this.activeGrid()].cols);

    const newBubbles: Bubble[] = [];
    for (let i = 0; i < total; i++) {
      newBubbles.push({
        id: i,
        popped: false,
        size: 0.9 + Math.random() * 0.2, // slight size variation
        popAnimation: false
      });
    }
    this.bubbles.set(newBubbles);
    this.poppedCount.set(0);
    this.allPopped.set(false);
    this.comboCount.set(0);
    this.bestCombo.set(0);
    this.showCelebration.set(false);
  }

  // ── Pop a Bubble! ──
  popBubble(bubble: Bubble): void {
    if (bubble.popped) return;

    // Play sound
    this.sound.playPop();

    // Haptic feedback on mobile
    if (navigator.vibrate) {
      navigator.vibrate(15);
    }

    // Update bubble state
    const updated = this.bubbles().map(b =>
      b.id === bubble.id ? { ...b, popped: true, popAnimation: true } : b
    );
    this.bubbles.set(updated);

    // Update count
    const newCount = this.poppedCount() + 1;
    this.poppedCount.set(newCount);

    // Combo tracking
    const newCombo = this.comboCount() + 1;
    this.comboCount.set(newCombo);
    if (newCombo > this.bestCombo()) {
      this.bestCombo.set(newCombo);
    }

    // Reset combo after 800ms of no popping
    if (this.comboTimer) clearTimeout(this.comboTimer);
    this.comboTimer = setTimeout(() => {
      this.comboCount.set(0);
    }, 800);

    // Check if all popped
    if (newCount === this.totalBubbles()) {
      this.allPopped.set(true);
      this.showCelebration.set(true);
      this.sound.playVictory();
      if (navigator.vibrate) {
        navigator.vibrate([50, 30, 50, 30, 100]);
      }
    }
  }

  // ── Pop All Remaining ──
  popAll(): void {
    const unpopped = this.bubbles().filter(b => !b.popped);
    let delay = 0;

    unpopped.forEach(bubble => {
      setTimeout(() => this.popBubble(bubble), delay);
      delay += 40;
    });
  }

  // ── Change Grid Size ──
  setGrid(index: number): void {
    this.activeGrid.set(index);
    this.generateBubbles();
    this.sound.playClick();
  }

  // ── New Sheet ──
  resetSheet(): void {
    this.generateBubbles();
    this.sound.playClick();
  }

  // ── Progress ──
  getProgress(): number {
    if (this.totalBubbles() === 0) return 0;
    return Math.round((this.poppedCount() / this.totalBubbles()) * 100);
  }

  // ── Back to Games Hub ──
  goBack(): void {
    this.router.navigate(['/games']);
  }
}