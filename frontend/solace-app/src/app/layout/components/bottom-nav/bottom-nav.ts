import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink, RouterLinkActive } from '@angular/router';
import { AuthService } from '../../../core/services/auth.service';

interface NavItem {
  icon: string;
  label: string;
  route: string;
  isCenter?: boolean;
}

@Component({
  selector: 'app-bottom-nav',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  templateUrl: './bottom-nav.html',
  styleUrl: './bottom-nav.scss',
})
export class BottomNavComponent {
  navItems: NavItem[] = [
    { icon: '😊', label: 'Mood', route: '/mood' },
    { icon: '📓', label: 'Journal', route: '/journal' },
    { icon: '📊', label: 'Progress', route: '/progress' },
    { icon: '🏠', label: 'Home', route: '/dashboard', isCenter: true },
    { icon: '🧘', label: 'Breathe', route: '/breathe' },
    { icon: '🆘', label: 'Help', route: '/emergency' },
    { icon: '🚪', label: 'Logout', route: '' },
  ];

  constructor(
    private authService: AuthService,
    private router: Router
  ) {}

  onNavClick(item: NavItem): void {
    if (item.label === 'Logout') {
      this.authService.logout();
    }
  }
}