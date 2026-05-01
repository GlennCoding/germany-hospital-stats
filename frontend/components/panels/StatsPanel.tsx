import { Skeleton } from "@/components/ui/skeleton";
import type { StatsScopeDTO } from "@/types";

interface StatsPanelProps {
  title: string;
  stats: StatsScopeDTO;
}

export function StatsPanel({ title, stats }: StatsPanelProps) {
  return (
    <section className="space-y-5 border-t pt-5">
      <div className="space-y-1">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Statistics
        </p>
        <h3 className="text-lg font-semibold text-foreground">{title}</h3>
      </div>

      <div className="grid grid-cols-3 gap-3">
        <div className="rounded-lg border bg-background px-3 py-3">
          <p className="text-xs uppercase tracking-[0.14em] text-muted-foreground">
            Beds
          </p>
          <p className="mt-2 text-xl font-semibold text-foreground">
            {stats.total_beds?.toLocaleString("de-DE") ?? "—"}
          </p>
        </div>
        <div className="rounded-lg border bg-background px-3 py-3">
          <p className="text-xs uppercase tracking-[0.14em] text-muted-foreground">
            Cases
          </p>
          <p className="mt-2 text-xl font-semibold text-foreground">
            {stats.total_inpatient_cases?.toLocaleString("de-DE") ?? "—"}
          </p>
        </div>
        <div className="rounded-lg border bg-background px-3 py-3">
          <p className="text-xs uppercase tracking-[0.14em] text-muted-foreground">
            Hospitals
          </p>
          <p className="mt-2 text-xl font-semibold text-foreground">
            {stats.hospital_count.toLocaleString("de-DE")}
          </p>
        </div>
      </div>

      <div className="space-y-3">
        <div>
          <h4 className="text-sm font-semibold text-foreground">Top diagnoses</h4>
          <ul className="mt-2 space-y-2">
            {stats.top_diagnoses.slice(0, 3).map((item, i) => (
              <li
                key={i}
                className="flex items-start justify-between gap-4 rounded-lg border bg-background px-3 py-3"
              >
                <div className="min-w-0">
                  <p className="text-sm font-medium text-foreground">
                    {item.icd_code}
                  </p>
                  <p className="text-sm text-muted-foreground">{item.term ?? "—"}</p>
                </div>
                <p className="shrink-0 text-sm font-semibold text-foreground">
                  {item.total_cases.toLocaleString("de-DE")}
                </p>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <h4 className="text-sm font-semibold text-foreground">Top procedures</h4>
          <ul className="mt-2 space-y-2">
            {stats.top_procedures.slice(0, 3).map((item, i) => (
              <li
                key={i}
                className="flex items-start justify-between gap-4 rounded-lg border bg-background px-3 py-3"
              >
                <div className="min-w-0">
                  <p className="text-sm font-medium text-foreground">
                    {item.ops_code}
                  </p>
                  <p className="text-sm text-muted-foreground">{item.term ?? "—"}</p>
                </div>
                <p className="shrink-0 text-sm font-semibold text-foreground">
                  {item.total_cases.toLocaleString("de-DE")}
                </p>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

export function StatsPanelSkeleton() {
  return (
    <section className="space-y-5 border-t pt-5">
      <div className="space-y-1">
        <Skeleton className="h-3 w-20" />
        <Skeleton className="h-5 w-40" />
      </div>
      <div className="grid grid-cols-3 gap-3">
        {Array.from({ length: 3 }).map((_, i) => (
          <div key={i} className="rounded-lg border bg-background px-3 py-3">
            <Skeleton className="h-3 w-12" />
            <Skeleton className="mt-3 h-6 w-16" />
          </div>
        ))}
      </div>
      <div className="space-y-3">
        <Skeleton className="h-4 w-32" />
        {Array.from({ length: 3 }).map((_, i) => (
          <Skeleton key={i} className="h-12 w-full" />
        ))}
      </div>
    </section>
  );
}
