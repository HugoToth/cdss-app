// Auth
export interface Medic {
  id: number;
  email: string;
  nume: string;
  created_at: string;
}

export interface AuthResponse {
  token: string;
  medic: Medic;
  message?: string;
}

// Pacienti 
export interface Pacient {
  id: number;
  medic_id: number;
  nume: string;
  prenume: string;
  cnp: string | null;
  sex: string | null;
  varsta: number | null;
  data_nasterii: string | null;
  created_at: string;
  investigatii?: Investigatie[];
  ultima_investigatie?: Investigatie | null;
}

// Investigatii
export interface Investigatie {
  id: number;
  pacient_id: number;
  tip_analiza: string;
  imagine_cale: string;
  model_folosit: string;
  threshold: number;
  rezultat_ai: string;
  confidence: number;
  // Probabilități per clasă — câmpurile prezente depind de modelul folosit
  prob_benign?: number;
  prob_malignant?: number;
  prob_normal?: number;
  prob_glaucoma?: number;
  inference_time_ms: number;
  nota_doctor: string | null;
  created_at: string;
}

// ML Models
export interface ModelInfo {
  key: string;
  display_name: string;
  condition: string;
  class_names: [string, string];
  params_k: number;
  accuracy: number;
  description: string;
  available: boolean;
}

// Dashboard 
export interface DashboardData {
  total_pacienti: number;
  total_investigatii: number;
  recent_pacienti: Pacient[];
}