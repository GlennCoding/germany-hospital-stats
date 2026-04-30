"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchHospitalsInRadius } from "@/lib/api";
import { useFilterStore } from "@/store/useFilterStore";

const STALE = 5 * 60 * 1000;

export function useHospitalsInRadius() {
  const year = useFilterStore((s) => s.year);
  const radiusPin = useFilterStore((s) => s.radiusPin);

  return useQuery({
    queryKey: ["hospitalsInRadius", { radiusPin, year }],
    queryFn: () =>
      fetchHospitalsInRadius({
        lat: radiusPin!.lat,
        lon: radiusPin!.lon,
        radius_km: radiusPin!.radius_km,
        year,
      }),
    enabled: radiusPin !== null,
    staleTime: STALE,
  });
}
