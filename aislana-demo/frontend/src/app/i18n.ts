export type Lang = 'en' | 'es';
export type Element = 'wall' | 'roof' | 'floor';

/** EM.110 bioclimatic zones by number. The Spanish names are the official ones. */
export const ZONE_NAMES: Record<Lang, Record<number, string>> = {
  en: {
    1: 'Coastal desert', 2: 'Desert', 3: 'Low inter-Andean', 4: 'Mid-Andean', 5: 'High Andean',
    6: 'Snow-capped', 7: 'Montane cloud forest', 8: 'Humid subtropical', 9: 'Humid tropical',
  },
  es: {
    1: 'Desértico costero', 2: 'Desértico', 3: 'Interandino bajo', 4: 'Mesoandino', 5: 'Altoandino',
    6: 'Nevado', 7: 'Ceja de montaña', 8: 'Subtropical húmedo', 9: 'Tropical húmedo',
  },
};

/** Catalog names come from the API in English; this gives the Spanish name. */
const MATERIALS_ES: Record<string, string> = {
  'Adobe': 'Adobe',
  'Rammed earth (tapial)': 'Tapial',
  'Fired clay brick': 'Ladrillo de arcilla cocida',
  'Concrete': 'Concreto',
  'Cement and sand plaster': 'Tarrajeo de cemento y arena',
  'Gypsum plasterboard': 'Placa de yeso',
  'Softwood timber': 'Madera blanda',
  'Plywood': 'Triplay',
  'Wood fiber board': 'Tablero de fibra de madera',
  'Cork board': 'Plancha de corcho',
  'Sheep wool': 'Lana de oveja',
  'Straw bale': 'Fardo de paja',
  'Cellulose fiber': 'Fibra de celulosa',
  'Mineral wool': 'Lana mineral',
  'Expanded polystyrene (EPS)': 'Poliestireno expandido (EPS)',
};

const CATEGORIES_ES: Record<string, string> = {
  'Earth and masonry': 'Tierra cocida y concreto',
  'Earth based': 'Tierra cruda',
  'Wood and boards': 'Madera y tableros',
  'Natural fibers': 'Fibras naturales',
  'Synthetic and mineral insulation': 'Aislantes sintéticos y minerales',
};

export function materialName(name: string, lang: Lang): string {
  return lang === 'es' ? (MATERIALS_ES[name] ?? name) : name;
}

export function categoryName(name: string, lang: Lang): string {
  return lang === 'es' ? (CATEGORIES_ES[name] ?? name) : name;
}

const n2 = (v: number) => v.toFixed(2);
const n3 = (v: number) => v.toFixed(3);

export const TEXT = {
  en: {
    purpose: 'Is this wall, roof or floor warm enough for the Andes? Checked against Peru\'s RNE EM.110.',
    langLabel: 'Language',
    check: 'Check a',
    madeOf: 'made of',
    thick: 'mm thick, in',
    zone: (id: number, name: string) => `zone ${id}, ${name}`,
    another: 'another material…',
    element: { wall: 'wall', roof: 'roof', floor: 'floor' } as Record<Element, string>,
    zoneHelp: 'Not sure of your zone? EM.110, Anexo N° 1, lists the zone for every province.',
    floorNote: 'Floors are checked as raised floors with open air below, as EM.110 describes them. Floors laid on the ground are not covered yet.',
    newIntro: 'Tell us about the material. If you do not know its conductivity, leave it empty and Aislana will estimate it.',
    fName: 'Name', fType: 'Type', fDensity: 'Density, kg/m³', fLambda: 'Conductivity λ, W/mK', fLambdaPh: 'Estimate it for me',
    newDefault: 'New material',
    outside: 'Outside', outsideNote: 'frosty night', inside: 'Inside', insideNote: 'heated room',
    outsideLine: 'Outside, frosty night', insideLine: 'Inside, heated room', below: 'Open air below the house',
    pickPart: 'Which part of the house?',
    tryThickness: 'Try another thickness',
    arrowsLegend: 'Thicker arrows mean more heat escapes.',
    meets: 'Meets EM.110', fails: 'Does not meet EM.110',
    warm: (id: number, zone: string) => `Warm enough for the ${zone} zone`,
    cold: (id: number, zone: string) => `Too cold for the ${zone} zone`,
    explain: (el: string, u: number, id: number, max: number) =>
      `This ${el} lets through ${n3(u)} W/m²K of heat. In zone ${id} the norm allows up to ${n2(max)}.`,
    times: (r: number) => `That is ${r.toFixed(1)} times the limit.`,
    limit: (max: number) => `limit ${n2(max)}`,
    uLabel: 'Heat loss, U', rLabel: 'Heat resistance, R', lower: 'Lower keeps the home warmer.', higher: 'Higher keeps the home warmer.',
    estimate: (m: string, l: number, a: number, b: number) =>
      `Aislana estimated the conductivity of ${m} at ${l} W/mK, probably between ${a} and ${b}. Treat this result as a first look until the material is tested in a lab.`,
    minThick: (el: string, mm: number) => `With this material alone, the ${el} needs to be at least ${Math.round(mm)} mm thick.`,
    use: (mm: number) => `Use ${mm} mm`,
    tooThick: 'That is a lot of material. Adding an insulating layer is usually a better option. Walls, roofs and floors with several layers come in the next version.',
    howSummary: 'See how this was calculated',
    howNote: 'Fixed formulas, no AI. Limits and surface resistances from RNE EM.110, Tabla N° 2 and Anexo N° 2. One layer, without thermal bridges.',
    trace: (d: number, l: number, r: number, rsi: number, rse: number, rt: number, u: number, id: number, zone: string, el: string, max: number, ok: boolean) => [
      `R = d / λ = ${d} m / ${l} W/mK = ${n3(r)} m²K/W`,
      `RT = Rsi + R + Rse = ${rsi} + ${n3(r)} + ${rse} = ${n3(rt)} m²K/W`,
      `U = 1 / RT = ${n3(u)} W/m²K`,
      `EM.110, zone ${id} (${zone}), ${el}: U max = ${n2(max)} W/m²K, so it ${ok ? 'passes' : 'fails'}`,
    ],
    errorTitle: 'The check did not run',
    errorBackend: 'Aislana could not reach the calculation service. Check that the backend is running on port 8000.',
    loadingTitle: 'Loading the materials',
    loadingText: 'The result appears here as soon as the catalog loads.',
    footer: 'Demo version. Material values are typical references, not lab measurements.',
    drawingLabel: (el: string, m: string, t: number | null) => `Section of a ${el} of ${m}, ${t} millimeters thick`,
  },
  es: {
    purpose: '¿Este muro, techo o piso abriga lo suficiente para los Andes? Verificado con la norma EM.110 del RNE.',
    langLabel: 'Idioma',
    check: 'Revisar un',
    madeOf: 'de',
    thick: 'mm de espesor, en la',
    zone: (id: number, name: string) => `zona ${id}, ${name}`,
    another: 'otro material…',
    element: { wall: 'muro', roof: 'techo', floor: 'piso' } as Record<Element, string>,
    zoneHelp: '¿No sabes tu zona? El Anexo N° 1 de la EM.110 indica la zona de cada provincia.',
    floorNote: 'El piso se evalúa como piso elevado con aire debajo, como lo describe la EM.110. Los pisos apoyados sobre el terreno todavía no están incluidos.',
    newIntro: 'Cuéntanos sobre el material. Si no conoces su conductividad, déjala vacía y Aislana la estimará.',
    fName: 'Nombre', fType: 'Tipo', fDensity: 'Densidad, kg/m³', fLambda: 'Conductividad λ, W/mK', fLambdaPh: 'Estímala por mí',
    newDefault: 'Material nuevo',
    outside: 'Afuera', outsideNote: 'noche de helada', inside: 'Adentro', insideNote: 'ambiente abrigado',
    outsideLine: 'Afuera, noche de helada', insideLine: 'Adentro, ambiente abrigado', below: 'Aire libre bajo la vivienda',
    pickPart: '¿Qué parte de la vivienda?',
    tryThickness: 'Prueba otro espesor',
    arrowsLegend: 'Flechas más gruesas significan que se escapa más calor.',
    meets: 'Cumple la EM.110', fails: 'No cumple la EM.110',
    warm: (id: number, zone: string) => `Abriga lo suficiente para la zona ${id} (${zone})`,
    cold: (id: number, zone: string) => `Demasiado frío para la zona ${id} (${zone})`,
    explain: (el: string, u: number, id: number, max: number) =>
      `Este ${el} deja pasar ${n3(u)} W/m²K de calor. En la zona ${id} la norma permite hasta ${n2(max)}.`,
    times: (r: number) => `Es ${r.toFixed(1)} veces el límite.`,
    limit: (max: number) => `límite ${n2(max)}`,
    uLabel: 'Pérdida de calor, U', rLabel: 'Resistencia al calor, R', lower: 'Mientras más bajo, más abrigada la vivienda.', higher: 'Mientras más alto, más abrigada la vivienda.',
    estimate: (m: string, l: number, a: number, b: number) =>
      `Aislana estimó la conductividad de ${m} en ${l} W/mK, probablemente entre ${a} y ${b}. Toma este resultado como una primera mirada hasta que el material se ensaye en laboratorio.`,
    minThick: (el: string, mm: number) => `Solo con este material, el ${el} necesita al menos ${Math.round(mm)} mm de espesor.`,
    use: (mm: number) => `Usar ${mm} mm`,
    tooThick: 'Es mucho material. Agregar una capa aislante suele ser mejor opción. Los muros, techos y pisos de varias capas llegan en la próxima versión.',
    howSummary: 'Ver cómo se calculó',
    howNote: 'Fórmulas fijas, sin IA. Límites y resistencias superficiales de la EM.110 del RNE, Tabla N° 2 y Anexo N° 2. Una capa, sin puentes térmicos.',
    trace: (d: number, l: number, r: number, rsi: number, rse: number, rt: number, u: number, id: number, zone: string, el: string, max: number, ok: boolean) => [
      `R = d / λ = ${d} m / ${l} W/mK = ${n3(r)} m²K/W`,
      `RT = Rsi + R + Rse = ${rsi} + ${n3(r)} + ${rse} = ${n3(rt)} m²K/W`,
      `U = 1 / RT = ${n3(u)} W/m²K`,
      `EM.110, zona ${id} (${zone}), ${el}: U máx = ${n2(max)} W/m²K, por lo tanto ${ok ? 'cumple' : 'no cumple'}`,
    ],
    errorTitle: 'No se pudo hacer la verificación',
    errorBackend: 'Aislana no pudo conectarse al servicio de cálculo. Revisa que el backend esté corriendo en el puerto 8000.',
    loadingTitle: 'Cargando los materiales',
    loadingText: 'El resultado aparece aquí apenas cargue el catálogo.',
    footer: 'Versión demo. Los valores de los materiales son referencias típicas, no mediciones de laboratorio.',
    drawingLabel: (el: string, m: string, t: number | null) => `Corte de un ${el} de ${m}, de ${t} milímetros de espesor`,
  },
};
