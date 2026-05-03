export type RegionMode = "national" | "bundesland" | "customRegion";
export type SidebarPanel =
  | "bundesland"
  | "customRegion"
  | "icdSearch"
  | "opsSearch"
  | "hospitalSearch";

export interface RadiusPin {
  lat: number;
  lon: number;
  radius_km: number;
}

export interface MapFlyToTarget {
  hospitalId: number;
  latitude: number;
  longitude: number;
  nonce: number;
}

export type ComparisonType = "customRegion" | "bundesland" | "bundeslandVsBundesland" | null;

export type CompareRegion =
  | { type: "customRegion"; lat: number; lon: number; radius_km: number }
  | { type: "bundesland"; name: string }
  | { type: "bundeslandVsBundesland"; name: string };

export interface FilterState {
  year: number;
  regionMode: RegionMode;
  activeSidebarPanel: SidebarPanel;
  selectedBundesland: string | null;
  radiusPin: RadiusPin | null;
  selectedHospitalId: number | null;
  selectedICD: string | null;
  selectedOPS: string | null;
  comparisonEnabled: boolean;
  comparisonType: ComparisonType;
  compareRegion: CompareRegion | null;
  mapFlyToTarget: MapFlyToTarget | null;
  setYear: (y: number) => void;
  selectBundesland: (name: string | null) => void;
  pinRadius: (lat: number, lon: number, radius_km: number) => void;
  setRegionMode: (mode: RegionMode) => void;
  setActiveSidebarPanel: (panel: SidebarPanel) => void;
  setSelectedHospitalId: (id: number | null) => void;
  setSelectedICD: (code: string | null) => void;
  setSelectedOPS: (code: string | null) => void;
  requestMapFlyToHospital: (hospital: HospitalMapDTO) => void;
  enableComparison: (type: NonNullable<ComparisonType>) => void;
  setComparisonType: (type: ComparisonType) => void;
  setCompareRegion: (region: CompareRegion) => void;
  disableComparison: () => void;
  clearPin: () => void;
  resetFilters: () => void;
}

// --- API DTOs ---

export interface TopDiagnosisDTO {
  icd_code: string;
  term?: string;
  total_cases: number;
}

export interface TopProcedureDTO {
  ops_code: string;
  term?: string;
  total_cases: number;
}

export interface StatsScopeDTO {
  year: number;
  scope: "national" | "bundesland" | "town" | "radius" | "hospital";
  bundesland?: string;
  town?: string;
  hospital_id?: number;
  lat?: number;
  lon?: number;
  radius_km?: number;
  hospital_count: number;
  total_beds?: number;
  avg_beds: number;
  total_inpatient_cases?: number;
  avg_inpatient_cases: number;
  total_partial_inpatient_cases?: number;
  total_outpatient_cases?: number;
  avg_outpatient_cases: number;
  top_diagnoses: TopDiagnosisDTO[];
  top_procedures: TopProcedureDTO[];
}

export interface BundeslandStatsDTO {
  bundesland: string;
  year: number;
  hospital_count: number;
  total_beds?: number;
  total_inpatient_cases?: number;
  total_outpatient_cases?: number;
  top_diagnoses: TopDiagnosisDTO[];
  top_procedures: TopProcedureDTO[];
}

export interface HospitalMapDTO {
  hospital_year_id: number;
  hospital_id: number;
  ik_number: number;
  name: string;
  year: number;
  latitude: number;
  longitude: number;
  town: string;
  state?: string;
}

export interface TopCodeDTO {
  code: string;
  term?: string;
  total_cases: number;
}

export interface HospitalDetailDTO {
  id: number;
  ik_number: number;
  top_icd: TopCodeDTO[];
  top_ops: TopCodeDTO[];
}

export interface HospitalYearDTO {
  id: number;
  hospital_id: number;
  ik_number: number;
  name: string;
  year: number;
  street: string;
  house_number: string;
  postal_code: string;
  town: string;
  state?: string;
  phone_number: string;
  website_url?: string;
  email: string;
  bed_count: number;
  inpatient_cases: number;
  partial_inpatient_cases: number;
  outpatient_cases: number;
  latitude: number;
  longitude: number;
}

export interface TrendPointDTO {
  year: number;
  bed_count: number;
  inpatient_cases: number;
  partial_inpatient_cases: number;
  outpatient_cases: number;
}

export interface NearestHospitalDTO extends HospitalMapDTO {
  distance_m: number;
}

export interface RadiusResultDTO {
  total: number;
  lat: number;
  lon: number;
  radius_km: number;
  results: NearestHospitalDTO[];
}

export interface DiagnosisSearchResultDTO {
  icd_code: string;
  term: string;
}

export interface ProcedureSearchResultDTO {
  ops_code: string;
  term: string;
}

export interface DepartmentYearDTO {
  department_year_id: number;
  department_id: number;
  classification_number: number;
  name: string;
  year: number;
  inpatient_cases: number;
  top_diagnoses: TopDiagnosisDTO[];
  top_procedures: TopProcedureDTO[];
}
