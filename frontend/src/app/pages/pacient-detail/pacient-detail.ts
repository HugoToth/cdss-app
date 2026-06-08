import { Component, inject, signal, OnInit, ChangeDetectionStrategy } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { PacientiService } from '../../services/pacienti';
import { InvestigatiiService } from '../../services/investigatii';
import { Pacient, Investigatie } from '../../models/interfaces';

const REZULTAT_LABELS: Record<string, string> = {
  malignant: 'Malignant (Suspect)',
  benign: 'Benign',
  glaucoma: 'Glaucom detectat',
  normal: 'Normal',
};

@Component({
  selector: 'app-pacient-detail',
  imports: [RouterLink, DatePipe, TitleCasePipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './pacient-detail.html',
  styleUrl: './pacient-detail.css',
})
export class PacientDetailComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private pacientiService = inject(PacientiService);
  private investService = inject(InvestigatiiService);

  pacient = signal<Pacient | null>(null);
  loading = signal(true);
  editingNota = signal<number | null>(null);
  notaText = signal('');

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    this.loadPacient(id);
  }

  getImagineUrl(cale: string): string {
    return this.investService.getImagineUrl(cale);
  }

  isSuspect(rezultatAi: string): boolean {
    return rezultatAi === 'malignant' || rezultatAi === 'glaucoma';
  }

  getResultatLabel(rezultatAi: string): string {
    return REZULTAT_LABELS[rezultatAi] ?? rezultatAi;
  }

  startEditNota(inv: Investigatie): void {
    this.editingNota.set(inv.id);
    this.notaText.set(inv.nota_doctor ?? '');
  }

  onNotaInput(event: Event): void {
    this.notaText.set((event.target as HTMLTextAreaElement).value);
  }

  saveNota(invId: number): void {
    this.investService.updateNota(invId, this.notaText()).subscribe({
      next: () => {
        this.editingNota.set(null);
        const id = Number(this.route.snapshot.paramMap.get('id'));
        this.loadPacient(id);
      },
    });
  }

  private loadPacient(id: number): void {
    this.loading.set(true);
    this.pacientiService.getById(id).subscribe({
      next: (data) => {
        this.pacient.set(data);
        this.loading.set(false);
      },
      error: () => this.loading.set(false),
    });
  }
}
