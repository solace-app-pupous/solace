// ============================================
// 👤 Profile & Settings — Solace Chapter 2.12
// Single-page view — everything visible at once
// ============================================

import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { ProfileService } from '../../services/profile.service';
import { UserProfile, ChangePasswordPayload } from '../../models/profile.model';

@Component({
  selector: 'app-profile-settings',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './profile-settings.html',
  styleUrls: ['./profile-settings.scss']
})
export class ProfileSettingsComponent implements OnInit {
  private profileService = inject(ProfileService);
  private router = inject(Router);

  // ── Profile State ──
  profile = signal<UserProfile | null>(null);
  loading = signal(true);
  saving = signal(false);
  successMsg = signal('');
  errorMsg = signal('');

  // ── Edit Fields ──
  editAlias = '';
  editStatus = '';

  // ── Password Fields ──
  showPasswordForm = signal(false);
  currentPassword = '';
  newPassword = '';
  confirmPassword = '';
  passwordMsg = signal('');
  passwordError = signal('');
  savingPassword = signal(false);

  ngOnInit(): void {
    this.loadProfile();
  }

  // ── Load Profile ──
  loadProfile(): void {
    this.loading.set(true);
    this.profileService.getProfile().subscribe({
      next: (data) => {
        this.profile.set(data);
        this.editAlias = data.alias || '';
        this.editStatus = data.custom_status || '';
        this.loading.set(false);
      },
      error: () => {
        this.errorMsg.set('Unable to load profile. Please try again.');
        this.loading.set(false);
      }
    });
  }

  // ── Save Profile ──
  saveProfile(): void {
    this.saving.set(true);
    this.successMsg.set('');
    this.errorMsg.set('');

    this.profileService.updateProfile({
      alias: this.editAlias.trim(),
      custom_status: this.editStatus.trim()
    }).subscribe({
      next: (updated) => {
        this.profile.set(updated);
        this.successMsg.set('Profile updated successfully 🌿');
        this.saving.set(false);
        setTimeout(() => this.successMsg.set(''), 3000);
      },
      error: () => {
        this.errorMsg.set('Failed to update profile.');
        this.saving.set(false);
      }
    });
  }

  // ── Change Password ──
  changePassword(): void {
    this.passwordMsg.set('');
    this.passwordError.set('');

    if (this.newPassword.length < 8) {
      this.passwordError.set('Password must be at least 8 characters.');
      return;
    }

    if (this.newPassword !== this.confirmPassword) {
      this.passwordError.set('Passwords do not match.');
      return;
    }

    this.savingPassword.set(true);

    const payload: ChangePasswordPayload = {
      current_password: this.currentPassword,
      new_password: this.newPassword,
      confirm_password: this.confirmPassword
    };

    this.profileService.changePassword(payload).subscribe({
      next: () => {
        this.passwordMsg.set('Password changed successfully 🔒');
        this.currentPassword = '';
        this.newPassword = '';
        this.confirmPassword = '';
        this.savingPassword.set(false);
        this.showPasswordForm.set(false);
        setTimeout(() => this.passwordMsg.set(''), 3000);
      },
      error: (err) => {
        this.passwordError.set(
          err.error?.detail || err.error?.current_password?.[0] || 'Failed to change password.'
        );
        this.savingPassword.set(false);
      }
    });
  }

  // ── Avatar Initials ──
  getInitials(): string {
    const p = this.profile();
    if (!p) return '?';
    return (p.alias?.charAt(0) || p.username?.charAt(0) || '?').toUpperCase();
  }

  // ── Logout ──
  logout(): void {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('solace_user');
    this.router.navigate(['/login']);
  }
}