// ============================================
// 🎮 Games Hub — Solace Chapter 3.1
// Wellness Games selection menu
// ============================================

import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { SoundService } from '../../services/sound.service';
import { GameCard } from '../../models/games.model';

@Component({
  selector: 'app-games-hub',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './games-hub.html',
  styleUrls: ['./games-hub.scss']
})
export class GamesHubComponent {
  private router = inject(Router);
  private sound = inject(SoundService);

  games: GameCard[] = [
    {
      id: 'bubble-wrap',
      name: 'Bubble Wrap Pop',
      icon: '🫧',
      description: 'Pop virtual bubbles with satisfying sounds. Simple, calming, and oddly therapeutic.',
      color: '#7E57C2',
      route: '/games/bubble-wrap',
      difficulty: 'Chill',
      tag: 'Stress Relief'
    },
    {
      id: 'coin-collector',
      name: 'Coin Collector',
      icon: '🪙',
      description: 'Catch falling coins with that classic cha-ching! Quick reflexes, instant dopamine.',
      color: '#FF8F00',
      route: '/games/coin-collector',
      difficulty: 'Easy',
      tag: 'Focus & Fun'
    },
    {
      id: 'zen-coloring',
      name: 'Zen Coloring',
      icon: '🎨',
      description: 'Color beautiful patterns with calming pastel shades. No rules, just art.',
      color: '#26A69A',
      route: '/games/zen-coloring',
      difficulty: 'Chill',
      tag: 'Mindfulness'
    },
    {
      id: 'slide-puzzle',
      name: 'Slide Puzzle',
      icon: '🧩',
      description: 'Slide tiles into place to complete the picture. A gentle brain workout.',
      color: '#42A5F5',
      route: '/games/slide-puzzle',
      difficulty: 'Medium',
      tag: 'Brain Exercise'
    }
  ];

  navigateToGame(game: GameCard): void {
    this.sound.playClick();
    this.router.navigate([game.route]);
  }

  previewSound(game: GameCard, event: Event): void {
    event.stopPropagation();
    switch (game.id) {
      case 'bubble-wrap':
        this.sound.playPop();
        break;
      case 'coin-collector':
        this.sound.playCoin();
        break;
      case 'zen-coloring':
        this.sound.playPaint();
        break;
      case 'slide-puzzle':
        this.sound.playSlide();
        break;
    }
  }
}