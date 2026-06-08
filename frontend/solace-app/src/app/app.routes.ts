import { Routes } from '@angular/router';
import { authGuard, guestGuard } from './core/guards/auth.guard';

export const routes: Routes = [
  // Public routes (no layout shell)
  {
    path: 'login',
    canActivate: [guestGuard],
    loadComponent: () =>
      import('./features/auth/components/login/login').then(
        (m) => m.LoginComponent
      ),
  },
  {
    path: 'register',
    canActivate: [guestGuard],
    loadComponent: () =>
      import('./features/auth/components/register/register').then(
        (m) => m.RegisterComponent
      ),
  },

  // Protected routes (wrapped in MainLayout)
  {
    path: '',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./layout/components/main-layout/main-layout').then(
        (m) => m.MainLayoutComponent
      ),
    children: [
      {
        path: 'dashboard',
        loadComponent: () =>
          import('./features/dashboard/components/dashboard/dashboard').then(
            (m) => m.DashboardComponent
          ),
      },
      {path: 'dashboard', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard') .then(m => m.DashboardComponent), canActivate: [authGuard]},
      // Placeholders for future chapters
      { path: 'mood', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard').then((m) => m.DashboardComponent) },
      { path: 'journal', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard').then((m) => m.DashboardComponent) },
      { path: 'progress', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard').then((m) => m.DashboardComponent) },
      { path: 'breathe', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard').then((m) => m.DashboardComponent) },
      { path: 'selfcare', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard').then((m) => m.DashboardComponent) },
      { path: 'emergency', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard').then((m) => m.DashboardComponent) },
      { path: 'profile', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard').then((m) => m.DashboardComponent) },
      { path: 'privacy', loadComponent: () => import('./features/dashboard/components/dashboard/dashboard').then((m) => m.DashboardComponent) },
      { path: '', redirectTo: 'dashboard', pathMatch: 'full' },
    ],
  },

  { path: '**', redirectTo: '/login' },
];