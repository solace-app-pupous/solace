import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, ActivatedRoute } from '@angular/router';
import { JournalService } from '../../services/journal.service';

@Component({
  selector: 'app-journal-write',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './journal-write.html',
  styleUrl: './journal-write.scss',
})
export class JournalWriteComponent implements OnInit {
  private journalService = inject(JournalService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);

  // State
  isEditing = signal(false);
  entryId = signal<number | null>(null);
  saving = signal(false);
  saved = signal(false);

  // Form
  title = signal('');
  content = signal('');
  selectedMood = signal<string | null>(null);

  // Computed
  wordCount = signal(0);
  charCount = signal(0);

  moodOptions = [
    { value: 'happy', emoji: '😊', label: 'Happy' },
    { value: 'grateful', emoji: '🙏', label: 'Grateful' },
    { value: 'calm', emoji: '😌', label: 'Calm' },
    { value: 'hopeful', emoji: '🌟', label: 'Hopeful' },
    { value: 'energetic', emoji: '⚡', label: 'Energetic' },
    { value: 'loved', emoji: '🥰', label: 'Loved' },
    { value: 'tired', emoji: '😴', label: 'Tired' },
    { value: 'anxious', emoji: '😰', label: 'Anxious' },
    { value: 'sad', emoji: '😢', label: 'Sad' },
    { value: 'stressed', emoji: '🤯', label: 'Stressed' },
    { value: 'angry', emoji: '😡', label: 'Angry' },
    { value: 'lonely', emoji: '🥺', label: 'Lonely' },
  ];

  ngOnInit() {
    const id = this.route.snapshot.paramMap.get('id');
    if (id) {
      this.isEditing.set(true);
      this.entryId.set(+id);
      this.loadEntry(+id);
    }
  }

  loadEntry(id: number) {
    this.journalService.get(id).subscribe({
      next: (entry) => {
        this.title.set(entry.title);
        this.content.set(entry.content);
        this.selectedMood.set(entry.mood_tag);
        this.updateCounts(entry.content);
      },
    });
  }

  updateCounts(text: string) {
    this.charCount.set(text.length);
    this.wordCount.set(text.trim() ? text.trim().split(/\s+/).length : 0);
  }

  onContentChange(value: string) {
    this.content.set(value);
    this.updateCounts(value);
    this.saved.set(false);
  }

  onTitleChange(value: string) {
    this.title.set(value);
    this.saved.set(false);
  }

  selectMood(mood: string) {
    this.selectedMood.set(this.selectedMood() === mood ? null : mood);
    this.saved.set(false);
  }

  save() {
    if (!this.title().trim() || !this.content().trim()) return;

    this.saving.set(true);

    const payload = {
      title: this.title().trim(),
      content: this.content().trim(),
      mood_tag: this.selectedMood() || undefined,
    };

    const request = this.isEditing()
      ? this.journalService.update(this.entryId()!, payload)
      : this.journalService.create(payload);

    request.subscribe({
      next: (entry) => {
        this.saving.set(false);
        this.saved.set(true);
        if (!this.isEditing()) {
          // After creating, redirect to the entry
          this.router.navigate(['/journal', entry.id]);
        }
      },
      error: () => {
        this.saving.set(false);
      },
    });
  }

  goBack() {
    this.router.navigate(['/journal']);
  }

  canSave(): boolean {
    return !!this.title().trim() && !!this.content().trim() && !this.saving();
  }
}