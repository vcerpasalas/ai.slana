import { Component, computed, effect, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';
import { Api, AssessmentRequest, AssessmentResult, Category, ClimateZone, Material } from './api';
import { Element, Lang, TEXT, ZONE_NAMES, categoryName, materialName } from './i18n';

const NEW = 'new';
const LANG_KEY = 'aislana.lang';

function initialLang(): Lang {
  try {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved === 'en' || saved === 'es') return saved;
  } catch { /* storage not available */ }
  return typeof navigator !== 'undefined' && navigator.language?.startsWith('es') ? 'es' : 'en';
}

@Component({
  selector: 'app-root',
  imports: [FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App {
  private api = inject(Api);
  readonly NEW = NEW;
  readonly elements: Element[] = ['wall', 'roof', 'floor'];

  // Language
  lang = signal<Lang>(initialLang());
  t = computed(() => TEXT[this.lang()]);

  // Data from the API
  materials = signal<Material[]>([]);
  categories = signal<Category[]>([]);
  zones = signal<ClimateZone[]>([]);

  // Inputs
  element = signal<Element>('wall');
  materialChoice = signal<string>('');
  thickness = signal<number | null>(300);
  zoneId = signal(5);
  newName = signal('');
  newCategory = signal('Natural fibers');
  newDensity = signal<number | null>(150);
  newConductivity = signal<number | null>(null);

  // Output
  result = signal<AssessmentResult | null>(null);
  loading = signal(false);
  error = signal<string | null>(null);

  isNew = computed(() => this.materialChoice() === NEW);
  material = computed(() => this.materials().find((m) => String(m.id) === this.materialChoice()) ?? null);
  categoryKey = computed(() => (this.isNew() ? this.newCategory() : this.material()?.category.name ?? ''));
  materialLabel = computed(() => {
    if (this.isNew()) return this.newName().trim() || this.t().newDefault;
    const m = this.material();
    return m ? this.matName(m.name) : '';
  });
  elementWord = computed(() => this.t().element[this.element()]);

  request = computed<AssessmentRequest | null>(() => {
    const t = this.thickness();
    if (!t || t <= 0 || !this.materialChoice()) return null;
    const base = { thickness_mm: t, climate_zone_id: this.zoneId(), element: this.element() };
    if (!this.isNew()) return { ...base, material_id: Number(this.materialChoice()) };
    const d = this.newDensity();
    if (!d || d <= 0) return null;
    return {
      ...base,
      custom_material: {
        name: this.newName().trim() || this.t().newDefault,
        density_kg_m3: d,
        category: this.newCategory(),
        conductivity_w_mk: this.newConductivity() || null,
      },
    };
  });

  // ---- Drawing geometry ----
  layerPx = computed(() => {
    const t = Math.min(Math.max(this.thickness() ?? 0, 10), 1000);
    return Math.round(34 + 196 * Math.sqrt(t / 1000));
  });
  /** Half thickness of a horizontal layer (roof or floor) on the drawing. */
  slabHalf = computed(() => Math.round(this.layerPx() * 0.35));
  arrowWidth = computed(() => {
    const u = this.result()?.u_value;
    return u ? Math.min(3 + u * 5, 20) : 4;
  });
  pattern = computed(() => {
    const c = this.categoryKey();
    if (c.startsWith('Earth based')) return 'earth';
    if (c.startsWith('Earth and masonry')) return 'masonry';
    if (c.startsWith('Wood')) return 'wood';
    if (c.startsWith('Natural')) return 'fiber';
    return 'foam';
  });

  // ---- Meter ----
  meterMax = computed(() => {
    const r = this.result();
    return r ? Math.max(r.u_value, r.u_max) * 1.3 : 1;
  });
  uPct = computed(() => ((this.result()?.u_value ?? 0) / this.meterMax()) * 100);
  limitPct = computed(() => ((this.result()?.u_max ?? 0) / this.meterMax()) * 100);
  ratio = computed(() => {
    const r = this.result();
    return r ? r.u_value / r.u_max : 0;
  });

  /** Calculation steps, written in the current language from the numbers the API returned. */
  trace = computed(() => {
    const r = this.result();
    if (!r) return [];
    return this.t().trace(
      r.thickness_mm / 1000, r.conductivity_used, r.r_value, r.rsi, r.rse, r.r_total, r.u_value,
      r.climate_zone.id, this.zoneName(r.climate_zone.id), this.t().element[r.element], r.u_max, r.meets_em110,
    );
  });

  private timer: ReturnType<typeof setTimeout> | undefined;
  private requestId = 0;

  constructor() {
    this.api.zones().subscribe((z) => this.zones.set(z));
    this.api.categories().subscribe((c) => this.categories.set(c));
    this.api.materials().subscribe((m) => {
      this.materials.set(m);
      const adobe = m.find((x) => x.name === 'Adobe') ?? m[0];
      if (adobe) this.materialChoice.set(String(adobe.id));
    });

    effect(() => {
      const req = this.request();
      clearTimeout(this.timer);
      if (!req) return;
      this.timer = setTimeout(() => this.run(req), 220);
    });

    effect(() => {
      const lang = this.lang();
      document.documentElement.lang = lang;
      try { localStorage.setItem(LANG_KEY, lang); } catch { /* storage not available */ }
    });
  }

  zoneName(id: number): string { return ZONE_NAMES[this.lang()][id] ?? ''; }
  matName(name: string): string { return materialName(name, this.lang()); }
  catName(name: string): string { return categoryName(name, this.lang()); }

  lowerFirst(s: string): string { return s ? s[0].toLowerCase() + s.slice(1) : s; }

  roundUp(mm: number): number { return Math.ceil(mm / 5) * 5; }
  useThickness(mm: number): void { this.thickness.set(this.roundUp(mm)); }

  private run(req: AssessmentRequest): void {
    const id = ++this.requestId;
    this.loading.set(true);
    this.api.assess(req).subscribe({
      next: (r) => {
        if (id !== this.requestId) return;
        this.result.set(r);
        this.error.set(null);
        this.loading.set(false);
      },
      error: (e: HttpErrorResponse) => {
        if (id !== this.requestId) return;
        this.error.set(typeof e.error?.detail === 'string' ? e.error.detail : this.t().errorBackend);
        this.loading.set(false);
      },
    });
  }
}
