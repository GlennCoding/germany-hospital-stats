import type { BundeslandStatsDTO, DiagnosisSearchResultDTO, HospitalMapDTO, HospitalYearDTO, ProcedureSearchResultDTO, RadiusResultDTO, StatsScopeDTO } from "@/types";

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

export const mockHospitals: HospitalMapDTO[] = [
  { hospital_year_id: 123, hospital_id: 1, ik_number: 261000001, name: "Klinikum der Universität München", year: 2023, latitude: 48.1133, longitude: 11.4682, town: "München", state: "Bayern" },
  { hospital_year_id: 223, hospital_id: 2, ik_number: 261000002, name: "Städtisches Klinikum München-Bogenhausen", year: 2023, latitude: 48.1540, longitude: 11.6070, town: "München", state: "Bayern" },
  { hospital_year_id: 323, hospital_id: 3, ik_number: 261000003, name: "Kreisklinik Ebersberg", year: 2023, latitude: 48.0768, longitude: 11.9668, town: "Ebersberg", state: "Bayern" },
  { hospital_year_id: 423, hospital_id: 4, ik_number: 261000004, name: "Krankenhaus Starnberg", year: 2023, latitude: 47.9990, longitude: 11.3403, town: "Starnberg", state: "Bayern" },
  { hospital_year_id: 523, hospital_id: 5, ik_number: 261000005, name: "Kreiskrankenhaus Dachau", year: 2023, latitude: 48.2601, longitude: 11.4342, town: "Dachau", state: "Bayern" },
  { hospital_year_id: 623, hospital_id: 6, ik_number: 261100001, name: "Charité – Universitätsmedizin Berlin", year: 2023, latitude: 52.5252, longitude: 13.3770, town: "Berlin", state: "Berlin" },
  { hospital_year_id: 723, hospital_id: 7, ik_number: 261200001, name: "Universitätsklinikum Hamburg-Eppendorf", year: 2023, latitude: 53.5893, longitude: 9.9756, town: "Hamburg", state: "Hamburg" },
  { hospital_year_id: 823, hospital_id: 8, ik_number: 261300001, name: "Universitätsklinikum Frankfurt", year: 2023, latitude: 50.0939, longitude: 8.6462, town: "Frankfurt am Main", state: "Hessen" },
  { hospital_year_id: 923, hospital_id: 9, ik_number: 261400001, name: "Universitätsklinikum Düsseldorf", year: 2023, latitude: 51.2015, longitude: 6.7941, town: "Düsseldorf", state: "Nordrhein-Westfalen" },
  { hospital_year_id: 1023, hospital_id: 10, ik_number: 261400002, name: "Universitätsklinikum Köln", year: 2023, latitude: 50.9249, longitude: 6.9183, town: "Köln", state: "Nordrhein-Westfalen" },
  { hospital_year_id: 1123, hospital_id: 11, ik_number: 261400003, name: "Universitätsklinikum Münster", year: 2023, latitude: 51.9668, longitude: 7.6012, town: "Münster", state: "Nordrhein-Westfalen" },
  { hospital_year_id: 1223, hospital_id: 12, ik_number: 261400004, name: "Klinikum Dortmund", year: 2023, latitude: 51.5201, longitude: 7.4652, town: "Dortmund", state: "Nordrhein-Westfalen" },
  { hospital_year_id: 1323, hospital_id: 13, ik_number: 261500001, name: "Medizinische Hochschule Hannover", year: 2023, latitude: 52.3761, longitude: 9.7966, town: "Hannover", state: "Niedersachsen" },
  { hospital_year_id: 1423, hospital_id: 14, ik_number: 261600001, name: "Universitätsklinikum Freiburg", year: 2023, latitude: 47.9987, longitude: 7.8376, town: "Freiburg im Breisgau", state: "Baden-Württemberg" },
  { hospital_year_id: 1523, hospital_id: 15, ik_number: 261600002, name: "Klinikum Stuttgart", year: 2023, latitude: 48.7714, longitude: 9.1696, town: "Stuttgart", state: "Baden-Württemberg" },
  { hospital_year_id: 1623, hospital_id: 16, ik_number: 261600003, name: "Universitätsklinikum Heidelberg", year: 2023, latitude: 49.4192, longitude: 8.6717, town: "Heidelberg", state: "Baden-Württemberg" },
  { hospital_year_id: 1723, hospital_id: 17, ik_number: 261600004, name: "Städtisches Klinikum Karlsruhe", year: 2023, latitude: 49.0130, longitude: 8.3891, town: "Karlsruhe", state: "Baden-Württemberg" },
  { hospital_year_id: 1823, hospital_id: 18, ik_number: 261700001, name: "Universitätsklinikum Leipzig", year: 2023, latitude: 51.3299, longitude: 12.3781, town: "Leipzig", state: "Sachsen" },
  { hospital_year_id: 1923, hospital_id: 19, ik_number: 261700002, name: "Klinikum Chemnitz", year: 2023, latitude: 50.8281, longitude: 12.9205, town: "Chemnitz", state: "Sachsen" },
  { hospital_year_id: 2023, hospital_id: 20, ik_number: 261800001, name: "Universitätsklinikum Mainz", year: 2023, latitude: 49.9985, longitude: 8.2783, town: "Mainz", state: "Rheinland-Pfalz" },
  { hospital_year_id: 2123, hospital_id: 21, ik_number: 261900001, name: "Universitätsklinikum Rostock", year: 2023, latitude: 54.0688, longitude: 12.1051, town: "Rostock", state: "Mecklenburg-Vorpommern" },
  { hospital_year_id: 2223, hospital_id: 22, ik_number: 262000001, name: "Universitätsklinikum Jena", year: 2023, latitude: 50.9290, longitude: 11.5893, town: "Jena", state: "Thüringen" },
  { hospital_year_id: 2323, hospital_id: 23, ik_number: 262100001, name: "Universitätsklinikum Magdeburg", year: 2023, latitude: 52.1369, longitude: 11.6382, town: "Magdeburg", state: "Sachsen-Anhalt" },
  { hospital_year_id: 2423, hospital_id: 24, ik_number: 262200001, name: "Universitätsklinikum des Saarlandes", year: 2023, latitude: 49.3178, longitude: 7.3430, town: "Homburg", state: "Saarland" },
  { hospital_year_id: 2523, hospital_id: 25, ik_number: 262300001, name: "Universitätsklinikum Greifswald", year: 2023, latitude: 54.0925, longitude: 13.3875, town: "Greifswald", state: "Mecklenburg-Vorpommern" },
];

export const mockHospitalDetails: Record<number, HospitalYearDTO> = {
  1:  { id: 123,  hospital_id: 1,  ik_number: 261000001, name: "Klinikum der Universität München",       year: 2023, street: "Marchioninistraße",       house_number: "15",  postal_code: "81377", town: "München",              state: "Bayern",                  phone_number: "+49 89 4400-0",        website_url: "https://www.klinikum.uni-muenchen.de", email: "info@med.uni-muenchen.de",          bed_count: 2900, inpatient_cases: 98000,  partial_inpatient_cases: 7800,  outpatient_cases: 520000, latitude: 48.1133, longitude: 11.4682 },
  2:  { id: 223,  hospital_id: 2,  ik_number: 261000002, name: "Städtisches Klinikum München-Bogenhausen", year: 2023, street: "Englschalkinger Straße",   house_number: "77",  postal_code: "81925", town: "München",              state: "Bayern",                  phone_number: "+49 89 9270-0",        website_url: "https://www.klinikum-muenchen.de",     email: "info@klinikum-muenchen.de",         bed_count: 1050, inpatient_cases: 38000,  partial_inpatient_cases: 3000,  outpatient_cases: 160000, latitude: 48.1540, longitude: 11.6070 },
  3:  { id: 323,  hospital_id: 3,  ik_number: 261000003, name: "Kreisklinik Ebersberg",                   year: 2023, street: "Pfarrstraße",              house_number: "3",   postal_code: "85560", town: "Ebersberg",            state: "Bayern",                  phone_number: "+49 8092 82-0",        website_url: "https://www.kreisklinik-ebersberg.de", email: "info@kreisklinik-ebersberg.de",      bed_count: 280,  inpatient_cases: 12000,  partial_inpatient_cases: 900,   outpatient_cases: 42000,  latitude: 48.0768, longitude: 11.9668 },
  4:  { id: 423,  hospital_id: 4,  ik_number: 261000004, name: "Krankenhaus Starnberg",                   year: 2023, street: "Oßwaldstraße",             house_number: "1",   postal_code: "82319", town: "Starnberg",            state: "Bayern",                  phone_number: "+49 8151 18-0",        website_url: "https://www.klinikum-starnberg.de",    email: "info@klinikum-starnberg.de",        bed_count: 340,  inpatient_cases: 14500,  partial_inpatient_cases: 1200,  outpatient_cases: 51000,  latitude: 47.9990, longitude: 11.3403 },
  5:  { id: 523,  hospital_id: 5,  ik_number: 261000005, name: "Kreiskrankenhaus Dachau",                 year: 2023, street: "Krankenhausstraße",         house_number: "15",  postal_code: "85221", town: "Dachau",               state: "Bayern",                  phone_number: "+49 8131 76-0",        website_url: "https://www.krankenhaus-dachau.de",    email: "info@krankenhaus-dachau.de",        bed_count: 390,  inpatient_cases: 17000,  partial_inpatient_cases: 1400,  outpatient_cases: 58000,  latitude: 48.2601, longitude: 11.4342 },
  6:  { id: 623,  hospital_id: 6,  ik_number: 261100001, name: "Charité – Universitätsmedizin Berlin",    year: 2023, street: "Charitéplatz",             house_number: "1",   postal_code: "10117", town: "Berlin",               state: "Berlin",                  phone_number: "+49 30 450-50",        website_url: "https://www.charite.de",               email: "info@charite.de",                   bed_count: 3001, inpatient_cases: 148000, partial_inpatient_cases: 12000, outpatient_cases: 780000, latitude: 52.5252, longitude: 13.3770 },
  7:  { id: 723,  hospital_id: 7,  ik_number: 261200001, name: "Universitätsklinikum Hamburg-Eppendorf",  year: 2023, street: "Martinistraße",            house_number: "52",  postal_code: "20246", town: "Hamburg",              state: "Hamburg",                 phone_number: "+49 40 7410-0",        website_url: "https://www.uke.de",                   email: "info@uke.de",                       bed_count: 2100, inpatient_cases: 81000,  partial_inpatient_cases: 6500,  outpatient_cases: 430000, latitude: 53.5893, longitude: 9.9756  },
  8:  { id: 823,  hospital_id: 8,  ik_number: 261300001, name: "Universitätsklinikum Frankfurt",          year: 2023, street: "Theodor-Stern-Kai",       house_number: "7",   postal_code: "60590", town: "Frankfurt am Main",    state: "Hessen",                  phone_number: "+49 69 6301-0",        website_url: "https://www.kgu.de",                   email: "info@kgu.de",                       bed_count: 1400, inpatient_cases: 59000,  partial_inpatient_cases: 4700,  outpatient_cases: 310000, latitude: 50.0939, longitude: 8.6462  },
  9:  { id: 923,  hospital_id: 9,  ik_number: 261400001, name: "Universitätsklinikum Düsseldorf",         year: 2023, street: "Moorenstraße",            house_number: "5",   postal_code: "40225", town: "Düsseldorf",           state: "Nordrhein-Westfalen",     phone_number: "+49 211 811-0",        website_url: "https://www.uniklinik-duesseldorf.de", email: "info@med.uni-duesseldorf.de",       bed_count: 1400, inpatient_cases: 57000,  partial_inpatient_cases: 4600,  outpatient_cases: 290000, latitude: 51.2015, longitude: 6.7941  },
  10: { id: 1023, hospital_id: 10, ik_number: 261400002, name: "Universitätsklinikum Köln",               year: 2023, street: "Kerpener Straße",         house_number: "62",  postal_code: "50937", town: "Köln",                 state: "Nordrhein-Westfalen",     phone_number: "+49 221 478-0",        website_url: "https://www.uk-koeln.de",              email: "info@uk-koeln.de",                  bed_count: 1600, inpatient_cases: 65000,  partial_inpatient_cases: 5200,  outpatient_cases: 340000, latitude: 50.9249, longitude: 6.9183  },
  11: { id: 1123, hospital_id: 11, ik_number: 261400003, name: "Universitätsklinikum Münster",            year: 2023, street: "Albert-Schweitzer-Campus", house_number: "1",   postal_code: "48149", town: "Münster",              state: "Nordrhein-Westfalen",     phone_number: "+49 251 83-0",         website_url: "https://www.ukmuenster.de",            email: "info@ukmuenster.de",                bed_count: 1500, inpatient_cases: 61000,  partial_inpatient_cases: 4900,  outpatient_cases: 320000, latitude: 51.9668, longitude: 7.6012  },
  12: { id: 1223, hospital_id: 12, ik_number: 261400004, name: "Klinikum Dortmund",                       year: 2023, street: "Beurhausstraße",           house_number: "40",  postal_code: "44137", town: "Dortmund",             state: "Nordrhein-Westfalen",     phone_number: "+49 231 953-0",        website_url: "https://www.klinikumdo.de",            email: "info@klinikumdo.de",                bed_count: 1100, inpatient_cases: 44000,  partial_inpatient_cases: 3500,  outpatient_cases: 185000, latitude: 51.5201, longitude: 7.4652  },
  13: { id: 1323, hospital_id: 13, ik_number: 261500001, name: "Medizinische Hochschule Hannover",        year: 2023, street: "Carl-Neuberg-Straße",     house_number: "1",   postal_code: "30625", town: "Hannover",             state: "Niedersachsen",           phone_number: "+49 511 532-0",        website_url: "https://www.mh-hannover.de",           email: "info@mh-hannover.de",               bed_count: 1400, inpatient_cases: 57000,  partial_inpatient_cases: 4600,  outpatient_cases: 295000, latitude: 52.3761, longitude: 9.7966  },
  14: { id: 1423, hospital_id: 14, ik_number: 261600001, name: "Universitätsklinikum Freiburg",           year: 2023, street: "Hugstetter Straße",       house_number: "55",  postal_code: "79106", town: "Freiburg im Breisgau", state: "Baden-Württemberg",       phone_number: "+49 761 270-0",        website_url: "https://www.uniklinik-freiburg.de",    email: "info@uniklinik-freiburg.de",        bed_count: 1700, inpatient_cases: 70000,  partial_inpatient_cases: 5600,  outpatient_cases: 360000, latitude: 47.9987, longitude: 7.8376  },
  15: { id: 1523, hospital_id: 15, ik_number: 261600002, name: "Klinikum Stuttgart",                      year: 2023, street: "Kriegsbergstraße",        house_number: "60",  postal_code: "70174", town: "Stuttgart",            state: "Baden-Württemberg",       phone_number: "+49 711 278-0",        website_url: "https://www.klinikum-stuttgart.de",    email: "info@klinikum-stuttgart.de",        bed_count: 2000, inpatient_cases: 80000,  partial_inpatient_cases: 6400,  outpatient_cases: 415000, latitude: 48.7714, longitude: 9.1696  },
  16: { id: 1623, hospital_id: 16, ik_number: 261600003, name: "Universitätsklinikum Heidelberg",         year: 2023, street: "Im Neuenheimer Feld",     house_number: "672", postal_code: "69120", town: "Heidelberg",           state: "Baden-Württemberg",       phone_number: "+49 6221 56-0",        website_url: "https://www.klinikum.uni-heidelberg.de", email: "info@med.uni-heidelberg.de",      bed_count: 1900, inpatient_cases: 76000,  partial_inpatient_cases: 6100,  outpatient_cases: 395000, latitude: 49.4192, longitude: 8.6717  },
  17: { id: 1723, hospital_id: 17, ik_number: 261600004, name: "Städtisches Klinikum Karlsruhe",          year: 2023, street: "Moltkestraße",            house_number: "90",  postal_code: "76133", town: "Karlsruhe",            state: "Baden-Württemberg",       phone_number: "+49 721 974-0",        website_url: "https://www.klinikum-karlsruhe.de",    email: "info@klinikum-karlsruhe.de",        bed_count: 1100, inpatient_cases: 44000,  partial_inpatient_cases: 3500,  outpatient_cases: 182000, latitude: 49.0130, longitude: 8.3891  },
  18: { id: 1823, hospital_id: 18, ik_number: 261700001, name: "Universitätsklinikum Leipzig",            year: 2023, street: "Liebigstraße",            house_number: "20",  postal_code: "04103", town: "Leipzig",              state: "Sachsen",                 phone_number: "+49 341 97-0",         website_url: "https://www.uniklinikum-leipzig.de",   email: "info@medizin.uni-leipzig.de",       bed_count: 1600, inpatient_cases: 65000,  partial_inpatient_cases: 5200,  outpatient_cases: 335000, latitude: 51.3299, longitude: 12.3781 },
  19: { id: 1923, hospital_id: 19, ik_number: 261700002, name: "Klinikum Chemnitz",                       year: 2023, street: "Flemmingstraße",          house_number: "2",   postal_code: "09116", town: "Chemnitz",             state: "Sachsen",                 phone_number: "+49 371 333-0",        website_url: "https://www.klinikumchemnitz.de",      email: "info@klinikumchemnitz.de",          bed_count: 1700, inpatient_cases: 68000,  partial_inpatient_cases: 5400,  outpatient_cases: 350000, latitude: 50.8281, longitude: 12.9205 },
  20: { id: 2023, hospital_id: 20, ik_number: 261800001, name: "Universitätsklinikum Mainz",              year: 2023, street: "Langenbeckstraße",        house_number: "1",   postal_code: "55131", town: "Mainz",               state: "Rheinland-Pfalz",         phone_number: "+49 6131 17-0",        website_url: "https://www.unimedizin-mainz.de",      email: "info@unimedizin-mainz.de",          bed_count: 1400, inpatient_cases: 56000,  partial_inpatient_cases: 4500,  outpatient_cases: 285000, latitude: 49.9985, longitude: 8.2783  },
  21: { id: 2123, hospital_id: 21, ik_number: 261900001, name: "Universitätsklinikum Rostock",            year: 2023, street: "Schillingallee",          house_number: "35",  postal_code: "18057", town: "Rostock",              state: "Mecklenburg-Vorpommern",  phone_number: "+49 381 494-0",        website_url: "https://www.med.uni-rostock.de",       email: "info@med.uni-rostock.de",           bed_count: 1000, inpatient_cases: 39000,  partial_inpatient_cases: 3100,  outpatient_cases: 195000, latitude: 54.0688, longitude: 12.1051 },
  22: { id: 2223, hospital_id: 22, ik_number: 262000001, name: "Universitätsklinikum Jena",               year: 2023, street: "Am Klinikum",             house_number: "1",   postal_code: "07747", town: "Jena",                 state: "Thüringen",               phone_number: "+49 3641 9-0",         website_url: "https://www.uniklinikum-jena.de",      email: "info@uniklinikum-jena.de",          bed_count: 1400, inpatient_cases: 55000,  partial_inpatient_cases: 4400,  outpatient_cases: 280000, latitude: 50.9290, longitude: 11.5893 },
  23: { id: 2323, hospital_id: 23, ik_number: 262100001, name: "Universitätsklinikum Magdeburg",          year: 2023, street: "Leipziger Straße",        house_number: "44",  postal_code: "39120", town: "Magdeburg",            state: "Sachsen-Anhalt",          phone_number: "+49 391 67-0",         website_url: "https://www.med.uni-magdeburg.de",     email: "info@med.uni-magdeburg.de",         bed_count: 1200, inpatient_cases: 47000,  partial_inpatient_cases: 3800,  outpatient_cases: 235000, latitude: 52.1369, longitude: 11.6382 },
  24: { id: 2423, hospital_id: 24, ik_number: 262200001, name: "Universitätsklinikum des Saarlandes",     year: 2023, street: "Kirrberger Straße",       house_number: "100", postal_code: "66421", town: "Homburg",              state: "Saarland",                phone_number: "+49 6841 16-0",        website_url: "https://www.uks.eu",                   email: "info@uks.eu",                       bed_count: 1500, inpatient_cases: 60000,  partial_inpatient_cases: 4800,  outpatient_cases: 305000, latitude: 49.3178, longitude: 7.3430  },
  25: { id: 2523, hospital_id: 25, ik_number: 262300001, name: "Universitätsklinikum Greifswald",         year: 2023, street: "Ferdinand-Sauerbruch-Straße", house_number: "1", postal_code: "17475", town: "Greifswald",          state: "Mecklenburg-Vorpommern",  phone_number: "+49 3834 86-0",        website_url: "https://www.medizin.uni-greifswald.de", email: "info@uni-greifswald.de",           bed_count: 780,  inpatient_cases: 30000,  partial_inpatient_cases: 2400,  outpatient_cases: 148000, latitude: 54.0925, longitude: 13.3875 },
};

export const mockDiagnosisSearch: DiagnosisSearchResultDTO[] = [
  { icd_code: "I10", term: "Essentielle (primäre) Hypertonie" },
  { icd_code: "E11", term: "Diabetes mellitus, Typ 2" },
  { icd_code: "J18", term: "Pneumonie, nicht näher bezeichnet" },
  { icd_code: "I50", term: "Herzinsuffizienz" },
  { icd_code: "K35", term: "Akute Appendizitis" },
  { icd_code: "N39", term: "Sonstige Krankheiten des Harnsystems" },
  { icd_code: "I21", term: "Akuter Myokardinfarkt" },
  { icd_code: "J44", term: "Sonstige chronische obstruktive Lungenkrankheit" },
  { icd_code: "C34", term: "Bösartige Neubildung der Bronchien und der Lunge" },
  { icd_code: "M54", term: "Rückenschmerzen" },
  { icd_code: "F32", term: "Depressive Episode" },
  { icd_code: "G45", term: "Zerebrale transitorische Ischämie und verwandte Syndrome" },
  { icd_code: "S72", term: "Fraktur des Femurs" },
  { icd_code: "K80", term: "Cholelithiasis" },
  { icd_code: "I63", term: "Hirninfarkt" },
  { icd_code: "C61", term: "Bösartige Neubildung der Prostata" },
  { icd_code: "J06", term: "Akute Infektionen der oberen Atemwege, mehrere und nicht näher bezeichnete Lokalisationen" },
  { icd_code: "K57", term: "Divertikulose des Darmes" },
  { icd_code: "E78", term: "Störungen des Lipoproteinstoffwechsels und der sonstigen Lipidemien" },
  { icd_code: "N18", term: "Chronische Nierenkrankheit" },
];

export const mockProcedureSearch: ProcedureSearchResultDTO[] = [
  { ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung" },
  { ops_code: "5-470", term: "Appendektomie" },
  { ops_code: "8-837", term: "Perkutan-transluminale Gefäßintervention an Herz und Koronargefäßen" },
  { ops_code: "1-275", term: "Diagnostische Herzkatheterisierung" },
  { ops_code: "5-511", term: "Cholezystektomie" },
  { ops_code: "5-820", term: "Implantation einer Endoprothese am Hüftgelenk" },
  { ops_code: "5-812", term: "Arthroskopische Operation am Gelenkknorpel und an den Menisken" },
  { ops_code: "5-361", term: "Anlegen eines aortokoronaren Bypass" },
  { ops_code: "5-469", term: "Andere Operationen am Darm" },
  { ops_code: "8-800", term: "Transfusion von Vollblut, Erythrozytenkonzentrat und Thrombozytenkonzentrat" },
  { ops_code: "1-207", term: "Elektroenzephalographie (EEG)" },
  { ops_code: "5-493", term: "Operative Behandlung von Hämorrhoiden" },
  { ops_code: "8-930", term: "Monitoring von Atmung, Herz und Kreislauf" },
  { ops_code: "5-530", term: "Verschluss einer Hernia inguinalis" },
  { ops_code: "8-831", term: "Legen und Wechsel eines Katheters in zentralvenöse Gefäße" },
  { ops_code: "5-900", term: "Einfache Wiederherstellung der Oberflächenkontinuität an Haut und Unterhaut" },
  { ops_code: "1-632", term: "Diagnostische Ösophagogastroduodenoskopie" },
  { ops_code: "5-856", term: "Neurolyse und Dekompression eines Nerven" },
  { ops_code: "5-572", term: "Zystostomie" },
  { ops_code: "8-560", term: "Anwendung von natürlichem oder künstlichem Licht zu therapeutischen Zwecken" },
];

// top_diagnoses[0] simulates the ICD-filtered response from GET /statistics/bundeslaender
// top_procedures[0] is included for future OPS choropleth (Phase 6 OPS / Phase 7)
export const mockBundeslaenderStats: BundeslandStatsDTO[] = [
  { bundesland: "Nordrhein-Westfalen",   year: 2023, hospital_count: 350, total_beds: 118000, total_inpatient_cases: 3800000, top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 142000 }], top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 98000 }] },
  { bundesland: "Bayern",                year: 2023, hospital_count: 372, total_beds: 75000,  total_inpatient_cases: 2600000, top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 108000 }], top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 74000 }] },
  { bundesland: "Baden-Württemberg",     year: 2023, hospital_count: 295, total_beds: 58000,  total_inpatient_cases: 2100000, top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 88000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 61000 }] },
  { bundesland: "Niedersachsen",         year: 2023, hospital_count: 198, total_beds: 42000,  total_inpatient_cases: 1500000, top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 64000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 44000 }] },
  { bundesland: "Hessen",                year: 2023, hospital_count: 157, total_beds: 36000,  total_inpatient_cases: 1200000, top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 52000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 36000 }] },
  { bundesland: "Berlin",                year: 2023, hospital_count: 78,  total_beds: 22000,  total_inpatient_cases: 840000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 38000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 26000 }] },
  { bundesland: "Sachsen",               year: 2023, hospital_count: 88,  total_beds: 24000,  total_inpatient_cases: 760000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 34000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 23000 }] },
  { bundesland: "Rheinland-Pfalz",       year: 2023, hospital_count: 96,  total_beds: 20000,  total_inpatient_cases: 680000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 30000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 21000 }] },
  { bundesland: "Schleswig-Holstein",    year: 2023, hospital_count: 90,  total_beds: 16000,  total_inpatient_cases: 560000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 24000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 16500 }] },
  { bundesland: "Brandenburg",           year: 2023, hospital_count: 55,  total_beds: 14000,  total_inpatient_cases: 470000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 20000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 14000 }] },
  { bundesland: "Thüringen",             year: 2023, hospital_count: 45,  total_beds: 12000,  total_inpatient_cases: 400000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 17000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 12000 }] },
  { bundesland: "Sachsen-Anhalt",        year: 2023, hospital_count: 50,  total_beds: 13000,  total_inpatient_cases: 420000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 18000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 12500 }] },
  { bundesland: "Hamburg",               year: 2023, hospital_count: 62,  total_beds: 13500,  total_inpatient_cases: 430000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 19000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 13000 }] },
  { bundesland: "Mecklenburg-Vorpommern",year: 2023, hospital_count: 38,  total_beds: 9000,   total_inpatient_cases: 300000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 13000 }],  top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 9000 }] },
  { bundesland: "Saarland",              year: 2023, hospital_count: 24,  total_beds: 6000,   total_inpatient_cases: 200000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 8500 }],   top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 5800 }] },
  { bundesland: "Bremen",                year: 2023, hospital_count: 17,  total_beds: 4500,   total_inpatient_cases: 150000,  top_diagnoses: [{ icd_code: "I10", term: "Essentielle Hypertonie", total_cases: 6000 }],   top_procedures: [{ ops_code: "8-980", term: "Intensivmedizinische Komplexbehandlung", total_cases: 4100 }] },
];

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
