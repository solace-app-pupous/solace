import { Injectable, signal, effect } from '@angular/core';

@Injectable({
  providedIn: 'root',
})
export class ThemeService {
  private readonly THEME_KEY = 'solace_theme';

  isDark = signal(false);

  constructor() {
    // Load saved theme
    const saved = localStorage.getItem(this.THEME_KEY);
    if (saved === 'dark') {
      this.isDark.set(true);
    }

    // Apply theme reactively
    effect(() => {
      const dark = this.isDark();
      document.body.classList.toggle('dark-theme', dark);
      document.body.classList.toggle('light-theme', !dark);
      localStorage.setItem(this.THEME_KEY, dark ? 'dark' : 'light');
    });
  }

  toggle(): void {
    this.isDark.update((v) => !v);
  }
}