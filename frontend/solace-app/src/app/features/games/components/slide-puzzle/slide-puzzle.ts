// ============================================
// 🧩 Slide Puzzle — Solace Chapter 3.5
// Classic tile sliding brain exercise
// ============================================

import { Component, signal, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { SoundService } from '../../services/sound.service';

interface Tile {
  value: number;
  isEmpty: boolean;
}

interface PuzzleTheme {
  name: string;
  icon: string;
  emojis: string[];
}

@Component({
  selector: 'app-slide-puzzle',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './slide-puzzle.html',
  styleUrls: ['./slide-puzzle.scss']
})
export class SlidePuzzleComponent {
  private sound = inject(SoundService);
  private router = inject(Router);

  // ── Grid Sizes ──
  gridSizes = [
    { label: '3×3', size: 3 },
    { label: '4×4', size: 4 },
    { label: '5×5', size: 5 },
  ];
  activeGridIndex = signal(0);
  gridSize = signal(3);

  // ── Themes (emoji sets) ──
  themes: PuzzleTheme[] = [
    {
      name: 'Numbers',
      icon: '🔢',
      emojis: [] // will use numbers
    },
    {
      name: 'Animals',
      icon: '🐾',
      emojis: ['🐶', '🐱', '🦊', '🐼', '🐨', '🐸', '🦋', '🐝',
               '🐙', '🦄', '🐬', '🐢', '🦜', '🐰', '🐮', '🐷',
               '🦁', '🐯', '🐻', '🐔', '🦉', '🐺', '🐴', '🐹']
    },
    {
      name: 'Nature',
      icon: '🌿',
      emojis: ['🌸', '🌻', '🌺', '🍀', '🌈', '⭐', '🌙', '☀️',
               '🔥', '💧', '🌊', '🍄', '🌵', '🪻', '🌷', '🌹',
               '🍁', '🌾', '💎', '🪨', '🌴', '🎋', '🌲', '🪷']
    },
    {
      name: 'Food',
      icon: '🍕',
      emojis: ['🍕', '🍔', '🌮', '🍩', '🍪', '🎂', '🍦', '🍫',
               '🍎', '🍓', '🍇', '🥑', '🍌', '🍉', '🧁', '🥐',
               '🍜', '🥤', '☕', '🍿', '🥞', '🍙', '🍣', '🥟']
    },
  ];
  activeTheme = signal(0);

  // ── Game State ──
  tiles = signal<Tile[]>([]);
  moves = signal(0);
  timer = signal(0);
  isPlaying = signal(false);
  isSolved = signal(false);
  bestMoves = signal<number | null>(null);
  bestTime = signal<number | null>(null);

  // ── Timer ──
  private timerInterval: any = null;

  constructor() {
    this.initPuzzle();
  }

  // ══════════════════════════════════════
  // PUZZLE INIT
  // ══════════════════════════════════════

  initPuzzle(): void {
    const size = this.gridSize();
    const total = size * size;
    const tiles: Tile[] = [];

    for (let i = 1; i < total; i++) {
      tiles.push({ value: i, isEmpty: false });
    }
    tiles.push({ value: 0, isEmpty: true });

    this.tiles.set(tiles);
    this.moves.set(0);
    this.timer.set(0);
    this.isPlaying.set(false);
    this.isSolved.set(false);
    this.stopTimer();
  }

  shufflePuzzle(): void {
    const size = this.gridSize();
    const total = size * size;
    let tiles = [...this.tiles()];

    // Fisher-Yates shuffle with solvability check
    let shuffled: number[];
    do {
      shuffled = Array.from({ length: total - 1 }, (_, i) => i + 1);
      for (let i = shuffled.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
      }
    } while (!this.isSolvable(shuffled, size));

    const newTiles: Tile[] = shuffled.map(v => ({ value: v, isEmpty: false }));
    newTiles.push({ value: 0, isEmpty: true });

    this.tiles.set(newTiles);
    this.moves.set(0);
    this.timer.set(0);
    this.isPlaying.set(true);
    this.isSolved.set(false);
    this.startTimer();
    this.sound.playClick();
  }

  // ── Check solvability ──
  private isSolvable(arr: number[], size: number): boolean {
    let inversions = 0;
    for (let i = 0; i < arr.length; i++) {
      for (let j = i + 1; j < arr.length; j++) {
        if (arr[i] > arr[j]) inversions++;
      }
    }

    if (size % 2 === 1) {
      return inversions % 2 === 0;
    } else {
      // For even grids, also consider empty tile row from bottom
      const emptyRow = size; // empty is always last after shuffle
      return (inversions + emptyRow) % 2 === 0;
    }
  }

  // ══════════════════════════════════════
  // TILE MOVEMENT
  // ══════════════════════════════════════

  moveTile(index: number): void {
    if (!this.isPlaying() || this.isSolved()) return;

    const tiles = [...this.tiles()];
    const size = this.gridSize();
    const emptyIndex = tiles.findIndex(t => t.isEmpty);

    // Check if adjacent to empty
    const row = Math.floor(index / size);
    const col = index % size;
    const emptyRow = Math.floor(emptyIndex / size);
    const emptyCol = emptyIndex % size;

    const isAdjacent =
      (Math.abs(row - emptyRow) === 1 && col === emptyCol) ||
      (Math.abs(col - emptyCol) === 1 && row === emptyRow);

    if (!isAdjacent) {
      this.sound.playError();
      return;
    }

    // Swap tiles
    [tiles[index], tiles[emptyIndex]] = [tiles[emptyIndex], tiles[index]];
    this.tiles.set(tiles);
    this.moves.update(m => m + 1);
    this.sound.playSlide();

    // Haptic
    if (navigator.vibrate) {
      navigator.vibrate(10);
    }

    // Check if solved
    if (this.checkSolved(tiles)) {
      this.isSolved.set(true);
      this.isPlaying.set(false);
      this.stopTimer();
      this.sound.playVictory();

      // Update best scores
      const currentMoves = this.moves();
      const currentTime = this.timer();

      if (this.bestMoves() === null || currentMoves < this.bestMoves()!) {
        this.bestMoves.set(currentMoves);
      }
      if (this.bestTime() === null || currentTime < this.bestTime()!) {
        this.bestTime.set(currentTime);
      }

      if (navigator.vibrate) {
        navigator.vibrate([50, 30, 50, 30, 100]);
      }
    }
  }

  private checkSolved(tiles: Tile[]): boolean {
    for (let i = 0; i < tiles.length - 1; i++) {
      if (tiles[i].value !== i + 1) return false;
    }
    return tiles[tiles.length - 1].isEmpty;
  }

  // ══════════════════════════════════════
  // TIMER
  // ══════════════════════════════════════

  startTimer(): void {
    this.stopTimer();
    this.timerInterval = setInterval(() => {
      this.timer.update(t => t + 1);
    }, 1000);
  }

  stopTimer(): void {
    if (this.timerInterval) {
      clearInterval(this.timerInterval);
      this.timerInterval = null;
    }
  }

  formatTime(seconds: number): string {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}:${s.toString().padStart(2, '0')}`;
  }

  // ══════════════════════════════════════
  // DISPLAY
  // ══════════════════════════════════════

  getTileDisplay(tile: Tile): string {
    if (tile.isEmpty) return '';
    const theme = this.themes[this.activeTheme()];
    if (theme.emojis.length === 0) {
      return tile.value.toString();
    }
    return theme.emojis[(tile.value - 1) % theme.emojis.length];
  }

  isCorrectPosition(tile: Tile, index: number): boolean {
    if (tile.isEmpty) return index === this.tiles().length - 1;
    return tile.value === index + 1;
  }

  // ══════════════════════════════════════
  // SETTINGS
  // ══════════════════════════════════════

  setGridSize(index: number): void {
    this.activeGridIndex.set(index);
    this.gridSize.set(this.gridSizes[index].size);
    this.initPuzzle();
    this.sound.playClick();
  }

  setTheme(index: number): void {
    this.activeTheme.set(index);
    this.sound.playClick();
  }

  resetPuzzle(): void {
    this.initPuzzle();
    this.sound.playClick();
  }

  goBack(): void {
    this.stopTimer();
    this.router.navigate(['/games']);
  }
}