import { Component, inject, signal, OnInit, ChangeDetectionStrategy } from '@angular/core';
import { RouterLink } from '@angular/router';
import { DatePipe } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { AuthService } from '../../services/auth';
import { PacientiService } from '../../services/pacienti';
import { InvestigatiiService } from '../../services/investigatii';
import { Pacient, DashboardData } from '../../models/interfaces';

@Component({
  selector: 'app-dashboard',
  imports: [RouterLink, DatePipe, ReactiveFormsModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.css',
})
export class DashboardComponent implements OnInit {
  private auth = inject(AuthService);
  private pacientiService = inject(PacientiService);
  private investService = inject(InvestigatiiService);
  private fb = inject(FormBuilder);

  dashboard = signal<DashboardData | null>(null);
  pacienti = signal<Pacient[]>([]);
  loading = signal(true);
  searchTerm = signal('');

  showAddModal = signal(false);
  addLoading = signal(false);
  addError = signal('');

  medicNume = signal(this.auth.currentMedic()?.nume ?? '');

  addForm = this.fb.nonNullable.group({
    nume: ['', Validators.required],
    prenume: ['', Validators.required],
    cnp: ['', Validators.required],
  });

  // Edit modal
  showEditModal = signal(false);
  editLoading = signal(false);
  editError = signal('');
  editingPacientId = signal<number | null>(null);
  editForm = this.fb.nonNullable.group({
    nume: ['', Validators.required],
    prenume: ['', Validators.required],
    cnp: ['', Validators.required],
  });

  // Delete confirm
  showDeleteConfirm = signal(false);
  deletingPacientId = signal<number | null>(null);

  ngOnInit(): void {
    this.loadDashboard();
    this.loadPacienti();
  }

  onSearch(event: Event): void {
    const value = (event.target as HTMLInputElement).value;
    this.searchTerm.set(value);
    this.loadPacienti(value);
  }

  onAddPacient(): void {
    if (this.addForm.invalid) {
      this.addError.set('Numele și prenumele sunt obligatorii.');
      return;
    }

    this.addLoading.set(true);
    this.addError.set('');

    const data = this.addForm.getRawValue();
    this.pacientiService.create(data).subscribe({
      next: () => {
        this.addLoading.set(false);
        this.showAddModal.set(false);
        this.addForm.reset();
        this.loadDashboard();
        this.loadPacienti();
      },
      error: (err) => {
        this.addLoading.set(false);
        this.addError.set(err.error?.error || 'Eroare la salvare.');
      },
    });
  }

  openEditModal(p: Pacient): void {
    this.editingPacientId.set(p.id);
    this.editForm.patchValue({
      nume: p.nume,
      prenume: p.prenume,
      cnp: p.cnp ?? '',
    });
    this.editError.set('');
    this.showEditModal.set(true);
  }

  onEditPacient(): void {
    if (this.editForm.invalid) {
      this.editError.set('Toate câmpurile sunt obligatorii.');
      return;
    }

    this.editLoading.set(true);
    this.editError.set('');
    const data = this.editForm.getRawValue();

    this.pacientiService.update(this.editingPacientId()!, data).subscribe({
      next: () => {
        this.editLoading.set(false);
        this.showEditModal.set(false);
        this.loadDashboard();
        this.loadPacienti();
      },
      error: (err) => {
        this.editLoading.set(false);
        this.editError.set(err.error?.error || 'Eroare la salvare.');
      },
    });
  }

  openDeleteConfirm(p: Pacient): void {
    this.deletingPacientId.set(p.id);
    this.showDeleteConfirm.set(true);
  }

  onDeletePacient(): void {
    this.pacientiService.delete(this.deletingPacientId()!).subscribe({
      next: () => {
        this.showDeleteConfirm.set(false);
        this.loadDashboard();
        this.loadPacienti();
      },
    });
  }

  private loadDashboard(): void {
    this.investService.getDashboard().subscribe({
      next: (data) => this.dashboard.set(data),
    });
  }

  private loadPacienti(search?: string): void {
    this.loading.set(true);
    this.pacientiService.list(search).subscribe({
      next: (data) => {
        this.pacienti.set(data);
        this.loading.set(false);
      },
      error: () => this.loading.set(false),
    });
  }
}
