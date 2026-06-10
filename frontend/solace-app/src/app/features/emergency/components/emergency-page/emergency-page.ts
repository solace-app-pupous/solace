import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import {
  EmergencyService,
  CrisisHotline,
  EmergencyContact,
  PanicResponse,
} from '../../services/emergency.service';

@Component({
  selector: 'app-emergency-page',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './emergency-page.html',
  styleUrl: './emergency-page.scss',
})
export class EmergencyPageComponent implements OnInit {
  private emergencyService = inject(EmergencyService);
  private router = inject(Router);

  loading = signal(true);
  hotlines = signal<CrisisHotline[]>([]);
  contacts = signal<EmergencyContact[]>([]);
  panicData = signal<PanicResponse | null>(null);
  isPanicMode = signal(false);
  activeView = signal<'hotlines' | 'contacts'>('hotlines');

  showAddModal = signal(false);
  showDeleteModal = signal(false);
  deleteTarget = signal<EmergencyContact | null>(null);
  saving = signal(false);

  newContact = signal({
    name: '',
    relationship: '',
    phone: '',
    email: '',
    is_primary: false,
  });

  ngOnInit() {
    this.loadHotlines();
    this.loadContacts();
  }

  loadHotlines() {
    this.loading.set(true);
    this.emergencyService.getHotlines().subscribe({
      next: (data) => {
        this.hotlines.set(data);
        this.loading.set(false);
      },
      error: () => this.loading.set(false),
    });
  }

  loadContacts() {
    this.emergencyService.getContacts().subscribe({
      next: (data) => this.contacts.set(data),
      error: () => this.contacts.set([]),
    });
  }

  setView(view: 'hotlines' | 'contacts') {
    this.activeView.set(view);
  }

  triggerPanic() {
    this.isPanicMode.set(true);
    this.emergencyService.panic().subscribe({
      next: (data) => this.panicData.set(data),
      error: () => {},
    });
  }

  exitPanic() {
    this.isPanicMode.set(false);
    this.panicData.set(null);
  }

  callNumber(phone: string) {
    window.location.href = `tel:${phone}`;
  }

  openAddModal() {
    this.newContact.set({ name: '', relationship: '', phone: '', email: '', is_primary: false });
    this.showAddModal.set(true);
  }

  closeAddModal() {
    this.showAddModal.set(false);
  }

  saveContact() {
    const c = this.newContact();
    if (!c.name.trim() || !c.phone.trim()) return;
    this.saving.set(true);
    this.emergencyService.addContact(c).subscribe({
      next: () => {
        this.saving.set(false);
        this.showAddModal.set(false);
        this.loadContacts();
      },
      error: () => this.saving.set(false),
    });
  }

  confirmDelete(contact: EmergencyContact) {
    this.deleteTarget.set(contact);
    this.showDeleteModal.set(true);
  }

  cancelDelete() {
    this.showDeleteModal.set(false);
    this.deleteTarget.set(null);
  }

  executeDelete() {
    const target = this.deleteTarget();
    if (!target) return;
    this.emergencyService.deleteContact(target.id).subscribe({
      next: () => {
        this.showDeleteModal.set(false);
        this.deleteTarget.set(null);
        this.loadContacts();
      },
    });
  }

  goBack() {
    this.router.navigate(['/dashboard']);
  }
}
