// ============================================
// 🎨 Zen Coloring — Solace Chapter 3.4
// Patterns + Free Paint canvas
// ============================================

import {
  Component, signal, inject, ViewChild,
  ElementRef, AfterViewInit
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { SoundService } from '../../services/sound.service';

interface ColorSection {
  id: number;
  path: string;
  fill: string;
  defaultFill: string;
}

interface PaletteColor {
  color: string;
  name: string;
}

interface Pattern {
  name: string;
  icon: string;
  sections: { path: string }[];
}

@Component({
  selector: 'app-zen-coloring',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './zen-coloring.html',
  styleUrls: ['./zen-coloring.scss']
})
export class ZenColoringComponent implements AfterViewInit {
  private sound = inject(SoundService);
  private router = inject(Router);

  @ViewChild('paintCanvas') canvasRef!: ElementRef<HTMLCanvasElement>;

  // ── Mode: patterns or free paint ──
  activeMode = signal<'pattern' | 'paint'>('pattern');

  // ── Color Palette ──
  palettes = [
    { name: 'Pastel', colors: [
      { color: '#F8BBD0', name: 'Rose' },
      { color: '#E1BEE7', name: 'Lavender' },
      { color: '#C5CAE9', name: 'Periwinkle' },
      { color: '#B2EBF2', name: 'Aqua' },
      { color: '#C8E6C9', name: 'Mint' },
      { color: '#FFF9C4', name: 'Lemon' },
      { color: '#FFE0B2', name: 'Peach' },
      { color: '#FFCCBC', name: 'Coral' },
    ]},
    { name: 'Nature', colors: [
      { color: '#81C784', name: 'Leaf' },
      { color: '#4DB6AC', name: 'Teal' },
      { color: '#64B5F6', name: 'Sky' },
      { color: '#FFB74D', name: 'Amber' },
      { color: '#A1887F', name: 'Earth' },
      { color: '#E57373', name: 'Berry' },
      { color: '#BA68C8', name: 'Orchid' },
      { color: '#4DD0E1', name: 'Ocean' },
    ]},
    { name: 'Sunset', colors: [
      { color: '#FF7043', name: 'Flame' },
      { color: '#FF8A65', name: 'Tangerine' },
      { color: '#FFB74D', name: 'Gold' },
      { color: '#FFF176', name: 'Sun' },
      { color: '#E91E63', name: 'Magenta' },
      { color: '#AB47BC', name: 'Purple' },
      { color: '#5C6BC0', name: 'Indigo' },
      { color: '#26A69A', name: 'Jade' },
    ]},
  ];

  activePalette = signal(0);
  selectedColor = signal('#F8BBD0');

  // ── Patterns ──
  patterns: Pattern[] = [
    {
      name: 'Flower',
      icon: '🌸',
      sections: [
        { path: 'M 200 170 A 30 30 0 1 1 199.99 170 Z' },
        { path: 'M 200 140 Q 220 120 230 145 Q 220 165 200 170 Q 180 165 170 145 Q 180 120 200 140 Z' },
        { path: 'M 230 155 Q 255 150 250 175 Q 240 195 215 195 Q 210 175 230 155 Z' },
        { path: 'M 230 195 Q 250 210 240 235 Q 225 245 205 230 Q 210 210 230 195 Z' },
        { path: 'M 200 230 Q 180 250 165 235 Q 155 215 170 195 Q 185 210 200 230 Z' },
        { path: 'M 170 195 Q 150 190 150 170 Q 160 150 175 155 Q 180 175 170 195 Z' },
        { path: 'M 175 155 Q 165 135 180 120 Q 195 115 200 135 Q 190 150 175 155 Z' },
        { path: 'M 200 110 Q 230 85 250 115 Q 245 140 225 145 Q 215 120 200 110 Z' },
        { path: 'M 255 160 Q 285 155 285 185 Q 275 210 250 200 Q 250 180 255 160 Z' },
        { path: 'M 245 220 Q 265 245 245 265 Q 220 270 215 245 Q 230 235 245 220 Z' },
        { path: 'M 200 260 Q 180 285 155 270 Q 145 245 160 230 Q 175 245 200 260 Z' },
        { path: 'M 150 200 Q 120 210 115 185 Q 125 160 150 160 Q 150 180 150 200 Z' },
        { path: 'M 155 140 Q 135 115 155 100 Q 180 95 185 120 Q 170 130 155 140 Z' },
        { path: 'M 200 70 Q 260 70 280 130 Q 260 110 230 105 Q 215 85 200 70 Z' },
        { path: 'M 280 130 Q 310 195 280 260 Q 275 230 260 210 Q 275 175 280 130 Z' },
        { path: 'M 280 260 Q 230 310 150 290 Q 175 275 195 260 Q 240 280 280 260 Z' },
        { path: 'M 150 290 Q 90 240 100 160 Q 120 185 140 200 Q 130 245 150 290 Z' },
      ]
    },
    {
      name: 'Star',
      icon: '⭐',
      sections: [
        { path: 'M 200 175 A 25 25 0 1 1 199.99 175 Z' },
        { path: 'M 200 150 L 210 125 L 200 100 L 190 125 Z' },
        { path: 'M 225 160 L 245 148 L 270 150 L 248 165 Z' },
        { path: 'M 225 190 L 248 185 L 270 200 L 245 202 Z' },
        { path: 'M 200 210 L 210 235 L 200 260 L 190 235 Z' },
        { path: 'M 175 190 L 152 202 L 130 200 L 155 185 Z' },
        { path: 'M 175 160 L 155 165 L 130 150 L 152 148 Z' },
        { path: 'M 200 150 L 225 160 L 215 180 L 200 175 Z' },
        { path: 'M 225 160 L 225 190 L 215 180 Z' },
        { path: 'M 225 190 L 200 210 L 215 185 L 200 175 Z' },
        { path: 'M 200 210 L 175 190 L 185 180 L 200 175 Z' },
        { path: 'M 175 190 L 175 160 L 185 180 Z' },
        { path: 'M 175 160 L 200 150 L 185 180 L 200 175 Z' },
        { path: 'M 200 80 Q 220 60 240 80 Q 230 100 210 110 Q 205 95 200 80 Z' },
        { path: 'M 290 170 Q 310 190 290 210 Q 270 200 260 185 Q 275 180 290 170 Z' },
        { path: 'M 200 280 Q 180 300 160 280 Q 170 260 190 250 Q 195 265 200 280 Z' },
        { path: 'M 110 190 Q 90 170 110 150 Q 130 160 140 175 Q 125 180 110 190 Z' },
      ]
    },
    {
      name: 'Mandala',
      icon: '🔮',
      sections: [
        { path: 'M 200 175 A 15 15 0 1 1 199.99 175 Z' },
        { path: 'M 200 160 A 40 40 0 0 1 228 168 L 215 175 L 200 175 Z' },
        { path: 'M 228 168 A 40 40 0 0 1 228 192 L 215 185 L 215 175 Z' },
        { path: 'M 228 192 A 40 40 0 0 1 200 200 L 200 185 L 215 185 Z' },
        { path: 'M 200 200 A 40 40 0 0 1 172 192 L 185 185 L 200 185 Z' },
        { path: 'M 172 192 A 40 40 0 0 1 172 168 L 185 175 L 185 185 Z' },
        { path: 'M 172 168 A 40 40 0 0 1 200 160 L 200 175 L 185 175 Z' },
        { path: 'M 200 130 Q 215 120 225 135 L 210 155 L 200 145 Z' },
        { path: 'M 240 150 Q 255 155 250 170 L 230 170 L 225 160 Z' },
        { path: 'M 250 185 Q 255 200 240 210 L 230 195 L 235 185 Z' },
        { path: 'M 225 225 Q 215 240 200 235 L 200 215 L 210 210 Z' },
        { path: 'M 175 225 Q 165 240 155 225 L 165 210 L 175 215 Z' },
        { path: 'M 150 195 Q 140 185 150 170 L 165 175 L 160 185 Z' },
        { path: 'M 155 150 Q 160 135 175 130 L 180 145 L 170 155 Z' },
        { path: 'M 200 120 Q 190 115 185 130 L 195 145 L 200 130 Z' },
        { path: 'M 200 90 Q 240 80 270 110 Q 250 100 230 110 Q 215 95 200 90 Z' },
        { path: 'M 280 160 Q 295 200 270 240 Q 275 220 265 200 Q 275 180 280 160 Z' },
        { path: 'M 200 270 Q 160 280 130 250 Q 150 260 170 250 Q 185 265 200 270 Z' },
        { path: 'M 120 200 Q 105 160 130 120 Q 125 140 135 160 Q 125 180 120 200 Z' },
      ]
    },
  ];

  activePattern = signal(0);
  sections = signal<ColorSection[]>([]);
  coloredCount = signal(0);
  showComplete = signal(false);

  // ── Free Paint ──
  private ctx: CanvasRenderingContext2D | null = null;
  private isDrawing = false;
  private lastX = 0;
  private lastY = 0;
  brushSize = signal(4);
  brushSizes = [2, 4, 8, 14, 22];
  isEraser = signal(false);

  constructor() {
    this.loadPattern(0);
  }

  ngAfterViewInit(): void {
    // Canvas will be initialized when paint mode is selected
  }

  // ══════════════════════════════════════
  // MODE SWITCHING
  // ══════════════════════════════════════

  setMode(mode: 'pattern' | 'paint'): void {
    this.activeMode.set(mode);
    this.sound.playClick();

    if (mode === 'paint') {
      // Init canvas after DOM updates
      setTimeout(() => this.initCanvas(), 50);
    }
  }

  // ══════════════════════════════════════
  // PATTERN MODE
  // ══════════════════════════════════════

  loadPattern(index: number): void {
    this.activePattern.set(index);
    const pattern = this.patterns[index];
    const defaultFill = '#F5F5F5';

    this.sections.set(
      pattern.sections.map((s, i) => ({
        id: i,
        path: s.path,
        fill: defaultFill,
        defaultFill
      }))
    );
    this.coloredCount.set(0);
    this.showComplete.set(false);
    this.sound.playClick();
  }

  colorSection(section: ColorSection): void {
    this.sound.playPaint();

    if (navigator.vibrate) {
      navigator.vibrate(10);
    }

    const wasDefault = section.fill === section.defaultFill;

    this.sections.update(secs =>
      secs.map(s =>
        s.id === section.id ? { ...s, fill: this.selectedColor() } : s
      )
    );

    if (wasDefault) {
      const newCount = this.coloredCount() + 1;
      this.coloredCount.set(newCount);

      if (newCount >= this.sections().length) {
        this.showComplete.set(true);
        setTimeout(() => this.sound.playVictory(), 300);
      }
    }
  }

  dismissComplete(): void {
    this.showComplete.set(false);
  }

  selectColor(color: string): void {
    this.selectedColor.set(color);
    this.isEraser.set(false);
    this.sound.playClick();
  }

  switchPalette(index: number): void {
    this.activePalette.set(index);
    this.sound.playClick();
  }

  clearAll(): void {
    this.sections.update(secs =>
      secs.map(s => ({ ...s, fill: s.defaultFill }))
    );
    this.coloredCount.set(0);
    this.showComplete.set(false);
    this.sound.playClick();
  }

  getCurrentColors(): PaletteColor[] {
    return this.palettes[this.activePalette()].colors;
  }

  getProgress(): number {
    const total = this.sections().length;
    if (total === 0) return 0;
    return Math.round((this.coloredCount() / total) * 100);
  }

  // ══════════════════════════════════════
  // FREE PAINT MODE
  // ══════════════════════════════════════

  initCanvas(): void {
    const canvas = this.canvasRef?.nativeElement;
    if (!canvas) return;

    // Set canvas size
    const wrapper = canvas.parentElement;
    if (wrapper) {
      canvas.width = wrapper.clientWidth;
      canvas.height = wrapper.clientHeight;
    }

    this.ctx = canvas.getContext('2d');
    if (this.ctx) {
      this.ctx.fillStyle = '#FFFFFF';
      this.ctx.fillRect(0, 0, canvas.width, canvas.height);
      this.ctx.lineCap = 'round';
      this.ctx.lineJoin = 'round';
    }
  }

  onCanvasMouseDown(event: MouseEvent): void {
    this.isDrawing = true;
    const pos = this.getCanvasPos(event);
    this.lastX = pos.x;
    this.lastY = pos.y;
  }

  onCanvasMouseMove(event: MouseEvent): void {
    if (!this.isDrawing || !this.ctx) return;
    const pos = this.getCanvasPos(event);
    this.drawLine(this.lastX, this.lastY, pos.x, pos.y);
    this.lastX = pos.x;
    this.lastY = pos.y;
  }

  onCanvasMouseUp(): void {
    if (this.isDrawing) {
      this.isDrawing = false;
      this.sound.playPaint();
    }
  }

  onCanvasMouseLeave(): void {
    this.isDrawing = false;
  }

  // Touch events for mobile
  onCanvasTouchStart(event: TouchEvent): void {
    event.preventDefault();
    const touch = event.touches[0];
    const pos = this.getCanvasTouchPos(touch);
    this.isDrawing = true;
    this.lastX = pos.x;
    this.lastY = pos.y;
  }

  onCanvasTouchMove(event: TouchEvent): void {
    event.preventDefault();
    if (!this.isDrawing || !this.ctx) return;
    const touch = event.touches[0];
    const pos = this.getCanvasTouchPos(touch);
    this.drawLine(this.lastX, this.lastY, pos.x, pos.y);
    this.lastX = pos.x;
    this.lastY = pos.y;
  }

  onCanvasTouchEnd(): void {
    if (this.isDrawing) {
      this.isDrawing = false;
      this.sound.playPaint();
    }
  }

  private drawLine(x1: number, y1: number, x2: number, y2: number): void {
    if (!this.ctx) return;
    this.ctx.beginPath();
    this.ctx.strokeStyle = this.isEraser() ? '#FFFFFF' : this.selectedColor();
    this.ctx.lineWidth = this.brushSize();
    this.ctx.moveTo(x1, y1);
    this.ctx.lineTo(x2, y2);
    this.ctx.stroke();
  }

  private getCanvasPos(event: MouseEvent): { x: number; y: number } {
    const canvas = this.canvasRef.nativeElement;
    const rect = canvas.getBoundingClientRect();
    return {
      x: (event.clientX - rect.left) * (canvas.width / rect.width),
      y: (event.clientY - rect.top) * (canvas.height / rect.height)
    };
  }

  private getCanvasTouchPos(touch: Touch): { x: number; y: number } {
    const canvas = this.canvasRef.nativeElement;
    const rect = canvas.getBoundingClientRect();
    return {
      x: (touch.clientX - rect.left) * (canvas.width / rect.width),
      y: (touch.clientY - rect.top) * (canvas.height / rect.height)
    };
  }

  setBrushSize(size: number): void {
    this.brushSize.set(size);
    this.sound.playClick();
  }

  toggleEraser(): void {
    this.isEraser.update(v => !v);
    this.sound.playClick();
  }

  clearCanvas(): void {
    if (!this.ctx) return;
    const canvas = this.canvasRef.nativeElement;
    this.ctx.fillStyle = '#FFFFFF';
    this.ctx.fillRect(0, 0, canvas.width, canvas.height);
    this.sound.playClick();
  }

  saveCanvas(): void {
    const canvas = this.canvasRef?.nativeElement;
    if (!canvas) return;

    const link = document.createElement('a');
    link.download = `solace-art-${new Date().toISOString().slice(0, 10)}.png`;
    link.href = canvas.toDataURL('image/png');
    link.click();
    this.sound.playVictory();
  }

  // ── Back ──
  goBack(): void {
    this.router.navigate(['/games']);
  }
}