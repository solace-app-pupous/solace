import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, ActivatedRoute } from '@angular/router';
import { JournalService, JournalEntry } from '../../services/journal.service';

@Component({
  selector: 'app-journal-entry',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './journal-entry.html',
  styleUrl: './journal-entry.scss',
})
export class JournalEntryComponent implements OnInit {
  private journalService = inject(JournalService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);

  entry = signal<JournalEntry | null>(null);
  loading = signal(true);

  ngOnInit() {
    const id = this.route.snapshot.paramMap.get('id');
    if (id) {
      this.journalService.get(+id).subscribe({
        next: (e) => {
          this.entry.set(e);
          this.loading.set(false);
        },
        error: () => {
          this.loading.set(false);
          this.router.navigate(['/journal']);
        },
      });
    }
  }

  toggleFavorite() {
    const e = this.entry();
    if (!e) return;
    this.journalService.toggleFavorite(e.id).subscribe({
      next: () => {
        this.entry.set({ ...e, is_favorite: !e.is_favorite });
      },
    });
  }

  deleteEntry() {
    const e = this.entry();
    if (!e) return;
    if (confirm(`Delete "${e.title}"? This cannot be undone.`)) {
      this.journalService.delete(e.id).subscribe({
        next: () => this.router.navigate(['/journal']),
      });
    }
  }

  goToEdit() {
    const e = this.entry();
    if (e) this.router.navigate(['/journal/write', e.id]);
  }

  goBack() {
    this.router.navigate(['/journal']);
  }
}