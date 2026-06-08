import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { Investigatie, ModelInfo, DashboardData } from '../models/interfaces';


@Injectable({
  providedIn: 'root',
})
export class InvestigatiiService {
  private http = inject(HttpClient);
  private url = `${environment.apiUrl}/investigatii`;

  create(data: {
    pacient_id: number;
    tip_analiza: string;
    model: string;
    threshold: number;
    imagine: File;
  }): Observable<Investigatie> {
    const formData = new FormData();
    formData.append('pacient_id', data.pacient_id.toString());
    formData.append('tip_analiza', data.tip_analiza);
    formData.append('model', data.model);
    formData.append('threshold', data.threshold.toString());
    formData.append('imagine', data.imagine);
    return this.http.post<Investigatie>(this.url, formData);
  }

  getById(id: number): Observable<Investigatie> {
    return this.http.get<Investigatie>(`${this.url}/${id}`);
  }

  updateNota(id: number, nota_doctor: string): Observable<Investigatie> {
    return this.http.patch<Investigatie>(`${this.url}/${id}`, { nota_doctor });
  }

  getImagineUrl(imagine_cale: string): string {
    return `${environment.apiUrl}/investigatii/imagine/${imagine_cale}`;
  }

  getModels(): Observable<ModelInfo[]> {
    return this.http.get<ModelInfo[]>(`${environment.apiUrl}/models`);
  }

  getDashboard(): Observable<DashboardData> {
    return this.http.get<DashboardData>(`${environment.apiUrl}/dashboard`);
  }
}
