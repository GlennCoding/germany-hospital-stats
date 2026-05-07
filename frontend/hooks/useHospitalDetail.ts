"use client";

import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import type { HospitalDetailDTO } from "@/types";
import { useFilterStore } from "@/store/useFilterStore";

const STALE = 5 * 60 * 1000;

export function useHospitalDetail(hospitalId: number | null) {
  const year = useFilterStore((s) => s.year);
  return useQuery({
    queryKey: ["hospitalDetail", { hospitalId, year }],
    queryFn: () => apiFetch<HospitalDetailDTO>(`/hospitals/${hospitalId!}`, { year }),
    enabled: hospitalId !== null,
    staleTime: STALE,
  });
}
