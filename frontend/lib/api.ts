import type {
  BundeslandStatsDTO,
  DiagnosisSearchResultDTO,
  HospitalMapDTO,
  HospitalYearDTO,
  ProcedureSearchResultDTO,
  RadiusResultDTO,
  StatsScopeDTO,
  TrendPointDTO,
} from "@/types";

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

type ParamValue = string | number | boolean | null | undefined | string[] | number[];
type ParamRecord = Record<string, ParamValue>;

function buildQuery(params?: object): string {
  if (!params) return "";
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params as ParamRecord)) {
    if (value === null || value === undefined) continue;
    if (Array.isArray(value)) {
      for (const item of value) {
        if (item === null || item === undefined) continue;
        search.append(key, String(item));
      }
    } else {
      search.append(key, String(value));
    }
  }
  const qs = search.toString();
  return qs ? `?${qs}` : "";
}

export async function apiFetch<T>(
  path: string,
  params?: object,
): Promise<T> {
  const url = `${BASE_URL}${path}${buildQuery(params)}`;
  let response: Response;
  try {
    response = await fetch(url, {
      headers: { Accept: "application/json" },
    });
  } catch (error) {
    throw new ApiError(
      0,
      error instanceof Error ? error.message : "Network error",
    );
  }

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      if (body?.detail) {
        message =
          typeof body.detail === "string"
            ? body.detail
            : JSON.stringify(body.detail);
      }
    } catch {
      // ignore
    }
    throw new ApiError(response.status, message);
  }

  return (await response.json()) as T;
}

// --- Statistics ---

export interface StatisticsParams {
  year: number;
  bundesland?: string;
  town?: string;
  hospital_id?: number;
  lat?: number;
  lon?: number;
  radius_km?: number;
  icd_codes?: string[];
  ops_codes?: string[];
}

export function fetchStatistics(params: StatisticsParams) {
  return apiFetch<StatsScopeDTO>("/statistics/", params);
}

export interface BundeslaenderStatsParams {
  year: number;
  icd_codes?: string[];
  ops_codes?: string[];
  limit?: number;
}

export function fetchBundeslaenderStats(params: BundeslaenderStatsParams) {
  return apiFetch<BundeslandStatsDTO[]>("/statistics/bundeslaender", params);
}

// --- Hospitals ---

export interface MapHospitalsParams {
  year: number;
  state?: string;
  town?: string;
  postal_code?: string;
}

export function fetchMapHospitals(params: MapHospitalsParams) {
  return apiFetch<HospitalMapDTO[]>("/hospitals/", params);
}

export function searchHospitals(q: string, year?: number, limit = 20) {
  return apiFetch<HospitalMapDTO[]>("/hospitals/search", { q, year, limit });
}

export function fetchAvailableYears() {
  return apiFetch<number[]>("/hospitals/years");
}

export interface RadiusParams {
  lat: number;
  lon: number;
  radius_km: number;
  year: number;
}

export function fetchHospitalsInRadius(params: RadiusParams) {
  return apiFetch<RadiusResultDTO>("/hospitals/geo/radius", params);
}

export function fetchHospitalYear(hospitalId: number, year: number) {
  return apiFetch<HospitalYearDTO>(
    `/hospitals/${hospitalId}/years/${year}`,
  );
}

export function fetchHospitalTrend(hospitalId: number) {
  return apiFetch<TrendPointDTO[]>(`/hospitals/${hospitalId}/trend`);
}

// --- Diagnoses / Procedures ---

export function searchDiagnoses(q: string, limit = 20) {
  return apiFetch<DiagnosisSearchResultDTO[]>("/diagnoses/search", { q, limit });
}

export function searchProcedures(q: string, limit = 20) {
  return apiFetch<ProcedureSearchResultDTO[]>("/procedures/search", { q, limit });
}
