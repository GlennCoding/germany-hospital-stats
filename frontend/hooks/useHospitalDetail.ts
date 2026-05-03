"use client";

import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import type { HospitalDetailDTO } from "@/types";

const STALE = 5 * 60 * 1000;

export function useHospitalDetail(hospitalId: number | null) {
  return useQuery({
    queryKey: ["hospitalDetail", { hospitalId }],
    queryFn: () => apiFetch<HospitalDetailDTO>(`/hospitals/${hospitalId!}`),
    enabled: hospitalId !== null,
    staleTime: STALE,
  });
}
