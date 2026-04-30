"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchHospitalYear } from "@/lib/api";
import { useFilterStore } from "@/store/useFilterStore";

const STALE = 5 * 60 * 1000;

export function useHospitalYear(hospitalId: number | null) {
  const year = useFilterStore((s) => s.year);
  return useQuery({
    queryKey: ["hospitalYear", { hospitalId, year }],
    queryFn: () => fetchHospitalYear(hospitalId!, year),
    enabled: hospitalId !== null,
    staleTime: STALE,
  });
}
