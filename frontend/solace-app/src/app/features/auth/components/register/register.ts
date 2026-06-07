import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../../../core/services/auth.service';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './register.html',
  styleUrl: './register.scss',
})
export class RegisterComponent {
  username = '';
  email = '';
  password = '';
  passwordConfirm = '';
  userType = 'student';
  pupStudentId = '';

  error = signal('');
  success = signal('');
  generatedAlias = signal('');
  isLoading = signal(false);
  showPassword = signal(false);
  step = signal(1); // 1 = form, 2 = success

  userTypes = [
    { value: 'student', label: 'Student', emoji: '🎓' },
    { value: 'working_student', label: 'Working Student', emoji: '💼' },
    { value: 'alumni', label: 'Alumni', emoji: '🎉' },
    { value: 'faculty', label: 'Faculty/Staff', emoji: '👩‍🏫' },
  ];

  constructor(
    private authService: AuthService,
    private router: Router
  ) {}

  togglePassword(): void {
    this.showPassword.update((v) => !v);
  }

  onSubmit(): void {
    // Validation
    if (!this.username.trim()) {
      this.error.set('Please choose a username.');
      return;
    }
    if (!this.email.trim()) {
      this.error.set('Please enter your email.');
      return;
    }
    if (this.password.length < 8) {
      this.error.set('Password must be at least 8 characters.');
      return;
    }
    if (this.password !== this.passwordConfirm) {
      this.error.set('Passwords do not match.');
      return;
    }

    this.isLoading.set(true);
    this.error.set('');

    this.authService
      .register({
        username: this.username,
        email: this.email,
        password: this.password,
        password_confirm: this.passwordConfirm,
        user_type: this.userType,
        pup_student_id: this.pupStudentId || undefined,
      })
      .subscribe({
        next: (response) => {
          this.isLoading.set(false);
          this.generatedAlias.set(response.alias);
          this.success.set(response.message);
          this.step.set(2);
        },
        error: (err) => {
          this.isLoading.set(false);
          if (err.error) {
            // Extract Django validation errors
            const messages: string[] = [];
            for (const key of Object.keys(err.error)) {
              const val = err.error[key];
              if (Array.isArray(val)) {
                messages.push(...val);
              } else if (typeof val === 'string') {
                messages.push(val);
              }
            }
            this.error.set(messages.join(' ') || 'Registration failed.');
          } else {
            this.error.set('Something went wrong. Please try again.');
          }
        },
      });
  }

  goToLogin(): void {
    this.router.navigate(['/login']);
  }
}