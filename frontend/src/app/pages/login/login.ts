import { Component, signal, inject, ChangeDetectionStrategy } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../../services/auth';

@Component({
  selector: 'app-login',
  imports: [ReactiveFormsModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './login.html',
  styleUrl: './login.css',
})
export class LoginComponent {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);

  isRegister = signal(false);
  loading = signal(false);
  error = signal('');

  form = this.fb.nonNullable.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(6)]],
    nume: [''],
  });

  onSubmit(): void {
    if (this.form.invalid) {
      this.error.set('Completează toate câmpurile corect.');
      return;
    }

    this.loading.set(true);
    this.error.set('');

    const { email, password, nume } = this.form.getRawValue();

    const request$ = this.isRegister()
      ? this.auth.register(email, password, nume)
      : this.auth.login(email, password);

    request$.subscribe({
      next: () => {
        this.loading.set(false);
        this.router.navigate(['/dashboard']);
      },
      error: (err) => {
        this.loading.set(false);
        this.error.set(err.error?.error || 'A apărut o eroare. Încearcă din nou.');
      },
    });
  }
}
