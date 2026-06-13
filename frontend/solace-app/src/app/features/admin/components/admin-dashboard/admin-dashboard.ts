// ============================================
// 📊 Admin Dashboard — Solace
// System-wide stats for staff/superusers
// ============================================

import { Component, OnInit, signal, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AdminService } from '../../services/admin.service';
import { AdminDashboard } from '../../models/admin.model';

@Component({
  selector: 'app-admin-dashboard',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './admin-dashboard.html',
  styleUrls: ['./admin-dashboard.scss']
})
export class AdminDashboardComponent implements OnInit {
  private adminService = inject(AdminService);

  loading = signal(true);
  error = signal('');
  data = signal<AdminDashboard | null>(null);

  // Mood emoji map
  moodEmojis: Record<string, string> = {
    happy: '😊', sad: '😢', angry: '😡', anxious: '😰',
    calm: '😌', excited: '🤩', tired: '😴', confused: '😕',
    grateful: '🙏', hopeful: '🌟', lonely: '😔', loved: '🥰'
  };

  ngOnInit(): void {
    this.loadDashboard();
  }

  loadDashboard(): void {
    this.loading.set(true);
    this.error.set('');

    this.adminService.getDashboard().subscribe({
      next: (res) => {
        this.data.set(res);
        this.loading.set(false);
      },
      error: (err) => {
        if (err.status === 403) {
          this.error.set('Admin access required. You must be a staff user.');
        } else {
          this.error.set('Failed to load admin dashboard.');
        }
        this.loading.set(false);
      }
    });
  }

  getMoodEmoji(mood: string): string {
    return this.moodEmojis[mood] || '😊';
  }

  getUserTypeLabel(type: string): string {
    const labels: Record<string, string> = {
      student: '🎓 Student',
      working_student: '💼 Working Student',
      faculty: '👩‍🏫 Faculty',
      staff: '🏢 Staff',
      alumni: '🎓 Alumni',
    };
    return labels[type] || type;
  }

  refreshData(): void {
    this.loadDashboard();
  }
}