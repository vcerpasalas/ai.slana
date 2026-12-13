import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Element } from './i18n';
export type { Element } from './i18n';

export interface Category { id: number; name: string; is_low_carbon: boolean; }
export interface Material {
  id: number; name: string; category: Category; density_kg_m3: number;
  conductivity_w_mk: number; specific_heat: number | null; is_local: boolean; source_ref: string | null;
}

export interface ClimateZone { id: number; name: string; u_max_wall_em110: number; u_max_roof_em110: number; u_max_floor_em110: number; }

export interface AssessmentRequest {
  material_id?: number;
  custom_material?: { name: string; density_kg_m3: number; category: string; conductivity_w_mk?: number | null };
  thickness_mm: number;
  climate_zone_id: number;
  element: Element;
}

export interface AssessmentResult {
  id: number; material_name: string; element: Element; climate_zone: ClimateZone;
  thickness_mm: number; conductivity_used: number; conductivity_estimated: boolean;
  estimate_range: [number, number] | null; rsi: number; rse: number; r_value: number;
  r_total: number; u_value: number; u_max: number; meets_em110: boolean;
  min_thickness_mm: number; formula_trace: string[]; source: string;
}

@Injectable({ providedIn: 'root' })
export class Api {
  private http = inject(HttpClient);
  private base = '/api';

  materials() { return this.http.get<Material[]>(`${this.base}/materials`); }
  categories() { return this.http.get<Category[]>(`${this.base}/categories`); }
  zones() { return this.http.get<ClimateZone[]>(`${this.base}/climate-zones`); }
  assess(body: AssessmentRequest) { return this.http.post<AssessmentResult>(`${this.base}/assessments`, body); }
}
