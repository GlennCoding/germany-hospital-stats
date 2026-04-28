export interface StatisticsResponse {
  total_beds: number;
  total_cases: number;
  total_hospitals: number;
  top_diagnoses: { icd_code: string; name: string; count: number }[];
  top_procedures: { ops_code: string; name: string; count: number }[];
}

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
  { icd_code: "I10", name: "Essential hypertension" },
  { icd_code: "E11", name: "Type 2 diabetes mellitus" },
  { icd_code: "J18", name: "Pneumonia, unspecified organism" },
  { icd_code: "I50", name: "Heart failure" },
  { icd_code: "K35", name: "Acute appendicitis" },
  { icd_code: "N39", name: "Urinary tract infection" },
] as const;

const procedureCatalog = [
  { ops_code: "8-980", name: "Intensive care treatment" },
  { ops_code: "5-470", name: "Appendectomy" },
  { ops_code: "8-837", name: "Non-invasive ventilation" },
  { ops_code: "1-275", name: "Cardiac catheter examination" },
  { ops_code: "5-511", name: "Hip joint replacement" },
  { ops_code: "5-820", name: "Cesarean section" },
] as const;

export const statisticsByBundesland: Record<BundeslandName, StatisticsResponse> =
  Object.fromEntries(
    bundeslandNames.map((name, index) => {
      const baseBeds = 9800 + index * 1450;
      const baseCases = 148000 + index * 18300;
      const baseHospitals = 24 + (index % 5) * 9;

      return [
        name,
        {
          total_beds: baseBeds,
          total_cases: baseCases,
          total_hospitals: baseHospitals,
          top_diagnoses: diagnosisCatalog.slice(0, 3).map((item, itemIndex) => ({
            ...item,
            count: 11000 + index * 1200 - itemIndex * 950,
          })),
          top_procedures: procedureCatalog.slice(0, 3).map((item, itemIndex) => ({
            ...item,
            count: 7600 + index * 880 - itemIndex * 640,
          })),
        },
      ];
    }),
  ) as Record<BundeslandName, StatisticsResponse>;

export function isBundeslandName(value: string): value is BundeslandName {
  return bundeslandNames.includes(value as BundeslandName);
}
