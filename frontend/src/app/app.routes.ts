import { Routes } from '@angular/router';
import { authGuard } from './guards/auth-guard';

export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./pages/login/login').then(m => m.LoginComponent),
  },
  {
    path: 'dashboard',
    loadComponent: () => import('./pages/dashboard/dashboard').then(m => m.DashboardComponent),
    canActivate: [authGuard],
  },
  {
    path: 'pacient/:id',
    loadComponent: () => import('./pages/pacient-detail/pacient-detail').then(m => m.PacientDetailComponent),
    canActivate: [authGuard],
  },
  {
    path: 'investigatie-noua/:pacientId',
    loadComponent: () => import('./pages/investigatie-noua/investigatie-noua').then(m => m.InvestigatieNouaComponent),
    canActivate: [authGuard],
  },
  {
    path: '',
    redirectTo: 'dashboard',
    pathMatch: 'full',
  },
  {
    path: '**',
    redirectTo: 'dashboard',
  },
];
