import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../../../core/services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './login.html',
  styleUrl: './login.scss',
})
export class LoginComponent {
  username = '';
  password = '';
  error = signal('');
  isLoading = signal(false);
  showPassword = signal(false);

  // Random greeting on each visit
  greetings = [
    'Welcome back. We missed you.',
    'Hey there. Ready to check in?',
    'Welcome home. How are you feeling?',
    'Good to see you again.',
    'You belong here. Welcome back.',
    'Maligayang pagbabalik!',
  ];
  greeting = this.greetings[Math.floor(Math.random() * this.greetings.length)];

  constructor(
    private authService: AuthService,
    private router: Router
  ) {}

  togglePassword(): void {
    this.showPassword.update((v) => !v);
  }

  onSubmit(): void {
    if (!this.username.trim() || !this.password.trim()) {
      this.error.set('Please enter your username and password.');
      return;
    }

    this.isLoading.set(true);
    this.error.set('');

    this.authService
      .login({ username: this.username, password: this.password })
      .subscribe({
        next: (tokens) => {
          this.authService.handleLoginSuccess(tokens);
          this.router.navigate(['/dashboard']);
        },
        error: (err) => {
          this.isLoading.set(false);
          if (err.status === 401) {
            this.error.set('Invalid username or password. Please try again.');
          } else if (err.status === 0) {
            this.error.set('Cannot connect to the server. Please try again later.');
          } else {
            this.error.set('Something went wrong. Please try again.');
          }
        },
      });
  }
}