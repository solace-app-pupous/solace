import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink, RouterLinkActive } from '@angular/router';
import { AuthService } from '../../../core/services/auth.service';
import { ThemeService } from '../../../core/services/theme.service';

interface SidebarItem {
  icon: string;
  label: string;
  route: string;
}

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.scss',
})
export class SidebarComponent {
  mainItems: SidebarItem[] = [
    { icon: '🏠', label: 'Dashboard', route: '/dashboard' },
    { icon: '😊', label: 'Mood Check-In', route: '/mood' },
    { icon: '📓', label: 'Journal', route: '/journal' },
    { icon: '📊', label: 'Progress', route: '/progress' },
    { icon: '🧘', label: 'Breathe', route: '/breathe' },
    { icon: '✅', label: 'Self-Care', route: '/selfcare' },
  ];

  bottomItems: SidebarItem[] = [
    { icon: '🆘', label: 'Emergency', route: '/emergency' },
    { icon: '🎮', label: 'Games', route: '/games' },
    { icon: '👤', label: 'Profile', route: '/profile' },
    { icon: '🔒', label: 'Privacy', route: '/privacy' },
    // Admin REMOVED from here — handled separately in HTML
  ];

  constructor(
    public authService: AuthService,
    public themeService: ThemeService,
    private router: Router
  ) {}

  isStaff(): boolean {
    const user = this.authService.currentUser();
    return user?.is_staff === true;
  }

  logout(): void {
    this.authService.logout();
  }
}