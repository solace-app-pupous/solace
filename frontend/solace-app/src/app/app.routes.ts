import { Routes } from '@angular/router';
import { authGuard, guestGuard } from './core/guards/auth.guard';

export const routes: Routes = [
  // Public routes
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
      {
        path: 'mood',
        loadComponent: () =>
          import('./features/moods/components/mood-checkin/mood-checkin').then(
            (m) => m.MoodCheckinComponent
          ),
      },
      {
        path: 'progress',
        loadComponent: () =>
          import('./features/moods/components/mood-analytics/mood-analytics').then(
            (m) => m.MoodAnalyticsComponent
          ),
      },
      {
        path: 'journal',
        loadComponent: () =>
          import('./features/journal/components/journal-list/journal-list').then(
            (m) => m.JournalListComponent
          ),
      },
      {
        path: 'journal/write',
        loadComponent: () =>
          import('./features/journal/components/journal-write/journal-write').then(
            (m) => m.JournalWriteComponent
          ),
      },
      {
        path: 'journal/write/:id',
        loadComponent: () =>
          import('./features/journal/components/journal-write/journal-write').then(
            (m) => m.JournalWriteComponent
          ),
      },
      {
        path: 'journal/:id',
        loadComponent: () =>
          import('./features/journal/components/journal-entry/journal-entry').then(
            (m) => m.JournalEntryComponent
          ),
      },
      // Inside the children array, replace the breathe placeholder:
        {
        path: 'breathe',
        loadComponent: () =>
            import('./features/breathing/components/breathing-list/breathing-list').then(
            (m) => m.BreathingListComponent
            ),
        },
        {
        path: 'breathe/session/:id',
        loadComponent: () =>
            import('./features/breathing/components/breathing-session/breathing-session').then(
            (m) => m.BreathingSessionComponent
            ),
        },
        {
        path: 'selfcare',
        loadComponent: () =>
            import('./features/selfcare/components/selfcare-tracker/selfcare-tracker').then(
            (m) => m.SelfcareTrackerComponent
            ),
        },
      {
    path: 'emergency',
    loadComponent: () =>
        import('./features/emergency/components/emergency-page/emergency-page').then(
        (m) => m.EmergencyPageComponent
        ),
        },
      {
        path: 'profile',
        loadComponent: () =>
            import('./features/profile/components/profile-settings/profile-settings')
            .then(m => m.ProfileSettingsComponent),
        canActivate: [authGuard]
        },
      {
        path: 'privacy',
        loadComponent: () =>
            import('./features/privacy/components/privacy-dashboard/privacy-dashboard')
            .then(m => m.PrivacyDashboardComponent),
        canActivate: [authGuard]
        },
        // Games Hub
        {
        path: 'games',
        loadComponent: () =>
            import('./features/games/components/games-hub/games-hub')
            .then(m => m.GamesHubComponent),
        canActivate: [authGuard]
        },
        // Individual Games (we'll build these next!)
        {
        path: 'games/bubble-wrap',
        loadComponent: () =>
            import('./features/games/components/bubble-wrap/bubble-wrap')
            .then(m => m.BubbleWrapComponent),
        canActivate: [authGuard]
        },
        {
        path: 'games/coin-collector',
        loadComponent: () =>
            import('./features/games/components/coin-collector/coin-collector')
            .then(m => m.CoinCollectorComponent),
        canActivate: [authGuard]
        },
        {
        path: 'games/zen-coloring',
        loadComponent: () =>
            import('./features/games/components/zen-coloring/zen-coloring')
            .then(m => m.ZenColoringComponent),
        canActivate: [authGuard]
        },
        {
        path: 'games/slide-puzzle',
        loadComponent: () =>
            import('./features/games/components/slide-puzzle/slide-puzzle')
            .then(m => m.SlidePuzzleComponent),
        canActivate: [authGuard]
        },
        {
          path: 'admin',
          loadComponent: () =>
            import('./features/admin/components/admin-dashboard/admin-dashboard')
              .then(m => m.AdminDashboardComponent),
          canActivate: [authGuard]
        },
      { path: '', redirectTo: 'dashboard', pathMatch: 'full' },
    ],
  },

  { path: '**', redirectTo: '/login' },
];