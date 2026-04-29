import type { RadiusResultDTO, StatsScopeDTO } from "@/types";

export const bundeslandNames = [
  "Baden-Württemberg",
  "Bayern",
  "Berlin",
  "Brandenburg",
  "Bremen",
  "Hamburg",
  "Hessen",
  "Mecklenburg-Vorpommern",
  "Niedersachsen",
  "Nordrhein-Westfalen",
  "Rheinland-Pfalz",
  "Saarland",
  "Sachsen-Anhalt",
  "Sachsen",
  "Schleswig-Holstein",
  "Thüringen",
] as const;

export type BundeslandName = (typeof bundeslandNames)[number];

const diagnosisCatalog = [
  { icd_code: "I10", term: "Essentielle Hypertonie" },
  { icd_code: "E11", term: "Diabetes mellitus, Typ 2" },
  { icd_code: "J18", term: "Pneumonie, nicht näher bezeichnet" },
  { icd_code: "I50", term: "Herzinsuffizienz" },
  { icd_code: "K35", term: "Akute Appendizitis" },
  { icd_code: "N39", term: "Harnwegsinfektion" },
] as const;

const procedureCatalog = [
  { ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung" },
  { ops_code: "5-470", term: "Appendektomie" },
  { ops_code: "8-837", term: "Nichtinvasive Beatmung" },
  { ops_code: "1-275", term: "Herzkatheteruntersuchung" },
  { ops_code: "5-511", term: "Hüftgelenksersatz" },
  { ops_code: "5-820", term: "Kaiserschnitt" },
] as const;

export const statisticsByBundesland: Record<BundeslandName, StatsScopeDTO> =
  Object.fromEntries(
    bundeslandNames.map((name, index) => {
      const hospitalCount = 24 + (index % 5) * 9;
      const totalBeds = 9800 + index * 1450;
      const totalInpatientCases = 148000 + index * 18300;
      const totalOutpatientCases = 62000 + index * 7200;

      return [
        name,
        {
          year: 2023,
          scope: "bundesland",
          bundesland: name,
          hospital_count: hospitalCount,
          total_beds: totalBeds,
          avg_beds: Math.round(totalBeds / hospitalCount),
          total_inpatient_cases: totalInpatientCases,
          avg_inpatient_cases: Math.round(totalInpatientCases / hospitalCount),
          total_partial_inpatient_cases: Math.round(totalInpatientCases * 0.08),
          total_outpatient_cases: totalOutpatientCases,
          avg_outpatient_cases: Math.round(totalOutpatientCases / hospitalCount),
          top_diagnoses: diagnosisCatalog.slice(0, 3).map((item, itemIndex) => ({
            ...item,
            total_cases: 11000 + index * 1200 - itemIndex * 950,
          })),
          top_procedures: procedureCatalog.slice(0, 3).map((item, itemIndex) => ({
            ...item,
            total_cases: 7600 + index * 880 - itemIndex * 640,
          })),
        } satisfies StatsScopeDTO,
      ];
    }),
  ) as Record<BundeslandName, StatsScopeDTO>;

export function isBundeslandName(value: string): value is BundeslandName {
  return bundeslandNames.includes(value as BundeslandName);
}

export const mockRadiusStats: StatsScopeDTO = {
  year: 2023,
  scope: "radius",
  lat: 48.1351,
  lon: 11.582,
  radius_km: 50,
  hospital_count: 12,
  total_beds: 4200,
  avg_beds: 350,
  total_inpatient_cases: 68000,
  avg_inpatient_cases: 5667,
  total_partial_inpatient_cases: 5440,
  total_outpatient_cases: 28500,
  avg_outpatient_cases: 2375,
  top_diagnoses: diagnosisCatalog.slice(0, 3).map((item, i) => ({
    ...item,
    total_cases: 8200 - i * 1100,
  })),
  top_procedures: procedureCatalog.slice(0, 3).map((item, i) => ({
    ...item,
    total_cases: 5800 - i * 820,
  })),
};

export const mockRadiusResult: RadiusResultDTO = {
  total: 12,
  lat: 48.1351,
  lon: 11.582,
  radius_km: 50,
  results: [
    { hospital_year_id: 101, hospital_id: 1, ik_number: 261000001, name: "Klinikum der Universität München", year: 2023, latitude: 48.1133, longitude: 11.4682, town: "München", state: "Bayern", distance_m: 4200 },
    { hospital_year_id: 102, hospital_id: 2, ik_number: 261000002, name: "Städtisches Klinikum München-Bogenhausen", year: 2023, latitude: 48.1540, longitude: 11.6070, town: "München", state: "Bayern", distance_m: 7900 },
    { hospital_year_id: 103, hospital_id: 3, ik_number: 261000003, name: "Kreisklinik Ebersberg", year: 2023, latitude: 48.0768, longitude: 11.9668, town: "Ebersberg", state: "Bayern", distance_m: 32100 },
    { hospital_year_id: 104, hospital_id: 4, ik_number: 261000004, name: "Krankenhaus Starnberg", year: 2023, latitude: 47.9990, longitude: 11.3403, town: "Starnberg", state: "Bayern", distance_m: 24600 },
    { hospital_year_id: 105, hospital_id: 5, ik_number: 261000005, name: "Kreiskrankenhaus Dachau", year: 2023, latitude: 48.2601, longitude: 11.4342, town: "Dachau", state: "Bayern", distance_m: 18300 },
  ],
};
