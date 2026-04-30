"use client";

import { Globe, Mail, MapPin, Phone, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { QueryError } from "@/components/ui/query-error";
import { useHospitalYear } from "@/hooks/useHospitalYear";
import { useFilterStore } from "@/store/useFilterStore";

export function HospitalDetailPanel() {
  const selectedHospitalId = useFilterStore((state) => state.selectedHospitalId);
  const setSelectedHospitalId = useFilterStore((state) => state.setSelectedHospitalId);
  const query = useHospitalYear(selectedHospitalId);

  if (!selectedHospitalId) return null;

  const hospital = query.data;

  return (
    <div className="absolute inset-y-0 right-0 flex w-80 flex-col border-l bg-card shadow-xl">
      <div className="flex items-start justify-between border-b px-5 py-4">
        <div className="min-w-0 pr-2">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            Hospital
          </p>
          {query.isPending ? (
            <Skeleton className="mt-1 h-5 w-48" />
          ) : hospital ? (
            <h2 className="mt-1 text-base font-semibold leading-snug text-foreground">
              {hospital.name}
            </h2>
          ) : null}
        </div>
        <Button
          type="button"
          variant="ghost"
          size="icon"
          className="shrink-0"
          onClick={() => setSelectedHospitalId(null)}
        >
          <X className="size-4" />
        </Button>
      </div>

      <div className="flex-1 space-y-5 overflow-y-auto px-5 py-4">
        {query.isPending ? (
          <>
            <div className="grid grid-cols-3 gap-2">
              {Array.from({ length: 3 }).map((_, i) => (
                <div key={i} className="rounded-lg border bg-background px-3 py-3">
                  <Skeleton className="h-3 w-12" />
                  <Skeleton className="mt-2 h-5 w-16" />
                </div>
              ))}
            </div>
            <div className="space-y-2">
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-3/4" />
              <Skeleton className="h-4 w-2/3" />
            </div>
          </>
        ) : query.isError ? (
          <QueryError
            message={query.error.message}
            onRetry={() => query.refetch()}
          />
        ) : hospital ? (
          <>
            <div className="grid grid-cols-3 gap-2">
              <div className="rounded-lg border bg-background px-3 py-3">
                <p className="text-xs uppercase tracking-[0.12em] text-muted-foreground">Beds</p>
                <p className="mt-1.5 text-lg font-semibold text-foreground">
                  {hospital.bed_count.toLocaleString("de-DE")}
                </p>
              </div>
              <div className="rounded-lg border bg-background px-3 py-3">
                <p className="text-xs uppercase tracking-[0.12em] text-muted-foreground">Inpatient</p>
                <p className="mt-1.5 text-lg font-semibold text-foreground">
                  {hospital.inpatient_cases.toLocaleString("de-DE")}
                </p>
              </div>
              <div className="rounded-lg border bg-background px-3 py-3">
                <p className="text-xs uppercase tracking-[0.12em] text-muted-foreground">Outpatient</p>
                <p className="mt-1.5 text-lg font-semibold text-foreground">
                  {hospital.outpatient_cases.toLocaleString("de-DE")}
                </p>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-start gap-2.5 text-sm text-muted-foreground">
                <MapPin className="mt-0.5 size-3.5 shrink-0" />
                <span>
                  {hospital.street} {hospital.house_number}, {hospital.postal_code} {hospital.town}
                  {hospital.state ? `, ${hospital.state}` : ""}
                </span>
              </div>
              <div className="flex items-center gap-2.5 text-sm text-muted-foreground">
                <Phone className="size-3.5 shrink-0" />
                <span>{hospital.phone_number}</span>
              </div>
              <div className="flex items-center gap-2.5 text-sm text-muted-foreground">
                <Mail className="size-3.5 shrink-0" />
                <span className="truncate">{hospital.email}</span>
              </div>
              {hospital.website_url && (
                <div className="flex items-center gap-2.5 text-sm">
                  <Globe className="size-3.5 shrink-0 text-muted-foreground" />
                  <a
                    href={hospital.website_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="truncate text-primary hover:underline"
                  >
                    {hospital.website_url.replace(/^https?:\/\//, "")}
                  </a>
                </div>
              )}
            </div>

            <div className="rounded-lg border bg-background px-3 py-3 text-sm text-muted-foreground">
              <span className="font-medium text-foreground">IK-Nummer:</span> {hospital.ik_number}
            </div>
          </>
        ) : null}
      </div>
    </div>
  );
}
