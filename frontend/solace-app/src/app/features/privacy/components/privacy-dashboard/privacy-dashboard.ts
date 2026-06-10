// ============================================
// 🔐 Privacy & Consent — Solace Chapter 2.13
// RA 10173 compliance — single page view
// ============================================

import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { PrivacyService } from '../../services/privacy.service';
import {
  PrivacyDashboard,
  ConsentRecord,
  DataSummary
} from '../../models/privacy.model';

@Component({
  selector: 'app-privacy-dashboard',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './privacy-dashboard.html',
  styleUrls: ['./privacy-dashboard.scss']
})
export class PrivacyDashboardComponent implements OnInit {
  private privacyService = inject(PrivacyService);

  // ── State ──
  loading = signal(true);
  hasConsented = signal(false);
  consentDate = signal<string | null>(null);
  dataSummary = signal<DataSummary | null>(null);
  consentHistory = signal<ConsentRecord[]>([]);

  // ── Actions ──
  togglingConsent = signal(false);
  exporting = signal(false);
  deleting = signal(false);
  showDeleteConfirm = signal(false);
  deleteConfirmText = '';

  // ── Messages ──
  successMsg = signal('');
  errorMsg = signal('');

  ngOnInit(): void {
    this.loadDashboard();
    this.loadHistory();
  }

  // ── Load Privacy Dashboard ──
  loadDashboard(): void {
    this.loading.set(true);
    this.privacyService.getDashboard().subscribe({
      next: (data) => {
        this.hasConsented.set(data.has_consented);
        this.consentDate.set(data.consent_date);
        this.dataSummary.set(data.data_summary);
        this.loading.set(false);
      },
      error: () => {
        this.errorMsg.set('Unable to load privacy dashboard.');
        this.loading.set(false);
      }
    });
  }

  // ── Load Consent History ──
  loadHistory(): void {
    this.privacyService.getConsentHistory().subscribe({
      next: (records) => {
        this.consentHistory.set(records);
      },
      error: () => {
        // Silent fail — history is supplementary
      }
    });
  }

  // ── Toggle Consent ──
  toggleConsent(): void {
    this.togglingConsent.set(true);
    this.clearMessages();

    const newConsent = !this.hasConsented();

    this.privacyService.updateConsent({ consent_given: newConsent }).subscribe({
      next: (res) => {
        this.hasConsented.set(res.consent_given);
        this.consentDate.set(res.timestamp);
        this.successMsg.set(
          newConsent
            ? 'Consent granted. Thank you for trusting Solace 💚'
            : 'Consent withdrawn. Your privacy matters to us 🔒'
        );
        this.togglingConsent.set(false);
        this.loadHistory();
        setTimeout(() => this.successMsg.set(''), 4000);
      },
      error: () => {
        this.errorMsg.set('Failed to update consent. Please try again.');
        this.togglingConsent.set(false);
      }
    });
  }

  // ── Export Data ──
  exportData(): void {
    this.exporting.set(true);
    this.clearMessages();

    this.privacyService.exportData().subscribe({
      next: (res) => {
        // Download as JSON file
        const blob = new Blob([JSON.stringify(res.data, null, 2)], {
          type: 'application/json'
        });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `solace-my-data-${new Date().toISOString().slice(0, 10)}.json`;
        a.click();
        window.URL.revokeObjectURL(url);

        this.successMsg.set('Your data has been exported successfully 📦');
        this.exporting.set(false);
        setTimeout(() => this.successMsg.set(''), 4000);
      },
      error: () => {
        this.errorMsg.set('Failed to export data. Please try again.');
        this.exporting.set(false);
      }
    });
  }

  // ── Delete All Data ──
  confirmDelete(): void {
    if (this.deleteConfirmText !== 'DELETE MY DATA') {
      this.errorMsg.set('Please type "DELETE MY DATA" exactly to confirm.');
      return;
    }

    this.deleting.set(true);
    this.clearMessages();

    this.privacyService.deleteAllData().subscribe({
      next: () => {
        this.successMsg.set('All your data has been permanently deleted.');
        this.deleting.set(false);
        this.showDeleteConfirm.set(false);
        this.deleteConfirmText = '';
        this.loadDashboard();
        this.loadHistory();
      },
      error: () => {
        this.errorMsg.set('Failed to delete data. Please try again.');
        this.deleting.set(false);
      }
    });
  }

  // ── Helpers ──
  clearMessages(): void {
    this.successMsg.set('');
    this.errorMsg.set('');
  }

  cancelDelete(): void {
    this.showDeleteConfirm.set(false);
    this.deleteConfirmText = '';
    this.clearMessages();
  }
}