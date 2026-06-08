import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import { Pacient } from '../models/interfaces';

@Injectable({
  providedIn: 'root',
})
export class PacientiService {
  private http = inject(HttpClient);
  private url = `${environment.apiUrl}/pacienti`;

  list(search?: string): Observable<Pacient[]> {
    if (search) {
      return this.http.get<Pacient[]>(this.url, { params: { search } });
    }
    return this.http.get<Pacient[]>(this.url);
  }

  getById(id: number): Observable<Pacient> {
    return this.http.get<Pacient>(`${this.url}/${id}`);
  }

  create(data: { nume: string; prenume: string; cnp?: string }): Observable<Pacient> {
    return this.http.post<Pacient>(this.url, data);
  }

  update(id: number, data: Partial<Pacient>): Observable<Pacient> {
    return this.http.put<Pacient>(`${this.url}/${id}`, data);
  }

  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.url}/${id}`);
  }
}
