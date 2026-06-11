// ============================================
// 🪙 Coin Collector — Solace Chapter 3.3
// ONE big emoji — tap, collect, evolve!
// ============================================

import { Component, signal, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { SoundService } from '../../services/sound.service';

interface FlyingCoin {
  id: number;
  x: number;
  y: number;
  rotation: number;
  delay: number;
}

interface BackgroundTheme {
  name: string;
  gradient: string;
  emoji: string;
  minTaps: number;
}

@Component({
  selector: 'app-coin-collector',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './coin-collector.html',
  styleUrls: ['./coin-collector.scss']
})
export class CoinCollectorComponent {
  private sound = inject(SoundService);
  private router = inject(Router);

  // ── Emoji Pool ──
  private emojis = [
    '😊', '😄', '🥳', '😎', '🤩', '😁', '🫡', '🤗',
    '🌟', '⭐', '✨', '💫', '🔥', '💎', '🌈', '🦋',
    '🌸', '🌻', '🍀', '🎵', '🎯', '💚', '🫧', '🧸',
    '🐱', '🐶', '🦊', '🐼', '🦄', '🐝', '🌺', '🎪',
    '🎀', '🌙', '☀️', '🍄', '🫶', '🪻', '🩵', '🩷'
  ];

  // ── Background Themes — evolve with taps! ──
 themes: BackgroundTheme[] = [
    { name: 'Sunrise', gradient: 'linear-gradient(135deg, #FFF8E1 0%, #FFE0B2 50%, #FFCC80 100%)', emoji: '🌅', minTaps: 0 },
    { name: 'Garden', gradient: 'linear-gradient(135deg, #E8F5E9 0%, #C8E6C9 50%, #A5D6A7 100%)', emoji: '🌿', minTaps: 10 },
    { name: 'Ocean', gradient: 'linear-gradient(135deg, #E0F7FA 0%, #B2EBF2 50%, #80DEEA 100%)', emoji: '🌊', minTaps: 25 },
    { name: 'Sunset', gradient: 'linear-gradient(135deg, #FCE4EC 0%, #F8BBD0 50%, #F48FB1 100%)', emoji: '🌇', minTaps: 50 },
    { name: 'Aurora', gradient: 'linear-gradient(135deg, #E8EAF6 0%, #C5CAE9 50%, #9FA8DA 100%)', emoji: '🌌', minTaps: 100 },
    { name: 'Galaxy', gradient: 'linear-gradient(135deg, #EDE7F6 0%, #D1C4E9 50%, #B39DDB 100%)', emoji: '🪐', minTaps: 200 },
    { name: 'Golden', gradient: 'linear-gradient(135deg, #FFF3E0 0%, #FFE0B2 30%, #FFD54F 60%, #FFB300 100%)', emoji: '👑', minTaps: 500 },
  ];

  // ── State ──
  currentEmoji = signal('🪙');
  totalCoins = signal(0);
  bouncing = signal(false);
  currentTheme = signal(this.themes[0]);

  // ── Flying Coins ──
  flyingCoins = signal<FlyingCoin[]>([]);
  private flyingId = 0;

  // ── Coin Jar ──
  coinJar = signal<string[]>([]);

  // ── Milestones ──
  lastMilestone = signal(0);
  showMilestone = signal(false);
  milestoneText = signal('');

  // ── TAP THE EMOJI! ──
  tapEmoji(): void {
    // Play cha-ching!
    this.sound.playCoin();

    // Haptic
    if (navigator.vibrate) {
      navigator.vibrate(15);
    }

    // Change emoji
    this.currentEmoji.set(this.randomEmoji(this.currentEmoji()));

    // Bounce animation
    this.bouncing.set(true);
    setTimeout(() => this.bouncing.set(false), 400);

    // Add coin
    this.totalCoins.update(c => c + 1);

    // Spawn flying coins (3-6 random coins spill out)
    const coinCount = 3 + Math.floor(Math.random() * 4);
    for (let i = 0; i < coinCount; i++) {
      this.spawnFlyingCoin(i * 50);
    }

    // Add to jar
    this.coinJar.update(jar => {
      const newJar = [...jar, '🪙'];
      return newJar.length > 80 ? newJar.slice(-80) : newJar;
    });

    // Check background theme change
    this.updateTheme();

    // Check milestones
    this.checkMilestone();
  }

  // ── Spawn Flying Coin ──
  spawnFlyingCoin(delay: number): void {
    const id = this.flyingId++;
    const coin: FlyingCoin = {
      id,
      x: -60 + Math.random() * 120,   // spread left/right
      y: -80 - Math.random() * 60,     // fly upward
      rotation: -180 + Math.random() * 360,
      delay
    };

    setTimeout(() => {
      this.flyingCoins.update(coins => [...coins, coin]);

      // Remove after animation
      setTimeout(() => {
        this.flyingCoins.update(coins => coins.filter(c => c.id !== id));
      }, 800);
    }, delay);
  }

  // ── Update Background Theme ──
  updateTheme(): void {
    const taps = this.totalCoins();
    let newTheme = this.themes[0];

    for (const theme of this.themes) {
      if (taps >= theme.minTaps) {
        newTheme = theme;
      }
    }

    if (newTheme.name !== this.currentTheme().name) {
      this.currentTheme.set(newTheme);
    }
  }

  // ── Check Milestones ──
  checkMilestone(): void {
    const taps = this.totalCoins();
    const milestones = [10, 25, 50, 100, 200, 500, 1000];

    for (const m of milestones) {
      if (taps === m && this.lastMilestone() < m) {
        this.lastMilestone.set(m);
        this.milestoneText.set(this.getMilestoneMessage(m));
        this.showMilestone.set(true);
        this.sound.playVictory();

        if (navigator.vibrate) {
          navigator.vibrate([30, 20, 30, 20, 60]);
        }

        setTimeout(() => this.showMilestone.set(false), 2000);
        break;
      }
    }
  }

  // ── Milestone Messages ──
  getMilestoneMessage(taps: number): string {
    switch (taps) {
      case 10: return '🌿 Garden unlocked!';
      case 25: return '🌊 Ocean vibes!';
      case 50: return '🌇 Beautiful sunset!';
      case 100: return '🌌 Aurora borealis!';
      case 200: return '🪐 Galaxy explorer!';
      case 500: return '👑 Golden royalty!';
      case 1000: return '🏆 LEGENDARY TAPPER!';
      default: return '🎉 Amazing!';
    }
  }

  // ── Random Emoji ──
  randomEmoji(exclude: string): string {
    let emoji = this.emojis[Math.floor(Math.random() * this.emojis.length)];
    while (emoji === exclude) {
      emoji = this.emojis[Math.floor(Math.random() * this.emojis.length)];
    }
    return emoji;
  }

  // ── Get Progress to Next Theme ──
  getNextTheme(): BackgroundTheme | null {
    const taps = this.totalCoins();
    for (const theme of this.themes) {
      if (taps < theme.minTaps) {
        return theme;
      }
    }
    return null;
  }

  getProgressToNext(): number {
    const taps = this.totalCoins();
    const current = this.currentTheme();
    const next = this.getNextTheme();
    if (!next) return 100;
    const range = next.minTaps - current.minTaps;
    const progress = taps - current.minTaps;
    return Math.min(Math.round((progress / range) * 100), 100);
  }

  // ── Reset ──
  resetGame(): void {
    this.totalCoins.set(0);
    this.coinJar.set([]);
    this.currentEmoji.set('🪙');
    this.currentTheme.set(this.themes[0]);
    this.lastMilestone.set(0);
    this.flyingCoins.set([]);
    this.sound.playClick();
  }

  // ── Wave Colors per Theme ──
  getWaveColors(): { wave1: string; wave2: string; wave3: string } {
    const name = this.currentTheme().name;
    switch (name) {
      case 'Sunrise': return { wave1: '#FFE0B2', wave2: '#FFCC80', wave3: '#FFB74D' };
      case 'Garden':  return { wave1: '#C8E6C9', wave2: '#A5D6A7', wave3: '#81C784' };
      case 'Ocean':   return { wave1: '#B2EBF2', wave2: '#80DEEA', wave3: '#4DD0E1' };
      case 'Sunset':  return { wave1: '#F8BBD0', wave2: '#F48FB1', wave3: '#EC407A' };
      case 'Aurora':  return { wave1: '#C5CAE9', wave2: '#9FA8DA', wave3: '#7986CB' };
      case 'Galaxy':  return { wave1: '#D1C4E9', wave2: '#B39DDB', wave3: '#9575CD' };
      case 'Golden':  return { wave1: '#FFE082', wave2: '#FFD54F', wave3: '#FFCA28' };
      default:        return { wave1: '#FFE0B2', wave2: '#FFCC80', wave3: '#FFB74D' };
    }
  }

  // ── Back ──
  goBack(): void {
    this.router.navigate(['/games']);
  }
}