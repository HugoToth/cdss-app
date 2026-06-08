import { Component, inject, signal, computed, OnInit, ChangeDetectionStrategy } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { InvestigatiiService } from '../../services/investigatii';
import { Investigatie, ModelInfo } from '../../models/interfaces';

const REZULTAT_LABELS: Record<string, string> = {
  malignant: 'Malignant (Suspect)',
  benign: 'Benign',
  glaucoma: 'Glaucom detectat',
  normal: 'Normal',
};

@Component({
  selector: 'app-investigatie-noua',
  imports: [RouterLink],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './investigatie-noua.html',
  styleUrl: './investigatie-noua.css',
})
export class InvestigatieNouaComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private investService = inject(InvestigatiiService);

  readonly conditions = [
    { value: 'melanom', label: 'Melanom cutanat' },
    { value: 'glaucoma', label: 'Glaucom' },
    { value: 'colon_cancer', label: 'Cancer colon' },
  ];

  pacientId = signal(0);
  models = signal<ModelInfo[]>([]);
  selectedModel = signal('melanom-vres');
  tipAnaliza = signal('melanom');
  threshold = signal(0.5);
  selectedFile = signal<File | null>(null);
  previewUrl = signal<string | null>(null);
  loading = signal(false);
  error = signal('');
  rezultat = signal<Investigatie | null>(null);
  notaDoctor = signal('');

  filteredModels = computed(() =>
    this.models().filter(m => m.condition === this.tipAnaliza())
  );

  selectedModelInfo = computed(() =>
    this.filteredModels().find(m => m.key === this.selectedModel()) ?? null
  );

  ngOnInit(): void {
    this.pacientId.set(Number(this.route.snapshot.paramMap.get('pacientId')));
    this.investService.getModels().subscribe({
      next: (data) => {
        this.models.set(data);
        this.selectFirstAvailableModel(this.tipAnaliza(), data);
      },
    });
  }

  onTipAnalizaChange(value: string): void {
    this.tipAnaliza.set(value);
    this.selectFirstAvailableModel(value, this.models());
  }

  isSuspect(rezultatAi: string): boolean {
    return rezultatAi === 'malignant' || rezultatAi === 'glaucoma';
  }

  getResultatLabel(rezultatAi: string): string {
    return REZULTAT_LABELS[rezultatAi] ?? rezultatAi;
  }

  getProbPos(inv: Investigatie): number {
    return inv.prob_malignant ?? inv.prob_glaucoma ?? 0;
  }

  private selectFirstAvailableModel(condition: string, allModels: ModelInfo[]): void {
    const first = allModels.find(m => m.condition === condition && m.available);
    if (first) this.selectedModel.set(first.key);
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files[0]) {
      this.setFile(input.files[0]);
    }
  }

  onDragOver(event: DragEvent): void {
    event.preventDefault();
  }

  onDrop(event: DragEvent): void {
    event.preventDefault();
    if (event.dataTransfer?.files && event.dataTransfer.files[0]) {
      this.setFile(event.dataTransfer.files[0]);
    }
  }

  asString(event: Event): string {
    return (event.target as HTMLSelectElement).value;
  }

  asNumber(event: Event): number {
    return parseFloat((event.target as HTMLInputElement).value);
  }

  asTextarea(event: Event): string {
    return (event.target as HTMLTextAreaElement).value;
  }

  onAnalizeaza(): void {
    const file = this.selectedFile();
    if (!file) {
      this.error.set('Selectează o imagine.');
      return;
    }

    this.loading.set(true);
    this.error.set('');

    this.investService.create({
      pacient_id: this.pacientId(),
      tip_analiza: this.tipAnaliza(),
      model: this.selectedModel(),
      threshold: this.threshold(),
      imagine: file,
    }).subscribe({
      next: (data) => {
        this.rezultat.set(data);
        this.loading.set(false);
      },
      error: (err) => {
        this.loading.set(false);
        this.error.set(err.error?.error || 'Eroare la analiză.');
      },
    });
  }

  saveNota(): void {
    const rez = this.rezultat();
    if (!rez) return;

    this.investService.updateNota(rez.id, this.notaDoctor()).subscribe({
      next: () => {
        const updated = { ...rez, nota_doctor: this.notaDoctor() };
        this.rezultat.set(updated);
      },
    });
  }

  private setFile(file: File): void {
    this.selectedFile.set(file);
    const reader = new FileReader();
    reader.onload = () => this.previewUrl.set(reader.result as string);
    reader.readAsDataURL(file);
  }
}
