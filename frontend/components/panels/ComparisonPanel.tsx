"use client";

import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { QueryError } from "@/components/ui/query-error";
import { useStatistics } from "@/hooks/useStatistics";
import { useComparisonStatistics } from "@/hooks/useComparisonStatistics";
import { useFilterStore } from "@/store/useFilterStore";
import type { StatsScopeDTO } from "@/types";

export function ComparisonPanel() {
  const disableComparison = useFilterStore((state) => state.disableComparison);
  const compareRegion = useFilterStore((state) => state.compareRegion);
  const stats = useStatistics();
  const comparisonStats = useComparisonStatistics();

  const primaryData = stats.data;
  const comparisonData = comparisonStats.data;

  if (!primaryData) {
    return null;
  }

  return (
    <section className="space-y-4 border-t pt-5">
      <div className="flex items-center justify-between">
        <div className="space-y-1">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            Comparison
          </p>
          <h3 className="text-lg font-semibold text-foreground">
            Region A vs {compareRegion?.type === "bundesland" ? compareRegion.name : "Region B"}
          </h3>
        </div>
        <Button type="button" variant="ghost" size="sm" onClick={disableComparison}>
          Cancel
        </Button>
      </div>

      {comparisonStats.isError && comparisonStats.error && (
        <div className="mb-4">
          <QueryError
            message={comparisonStats.error.message}
            onRetry={() => comparisonStats.refetch()}
          />
        </div>
      )}

      <div className="overflow-x-auto">
        <ComparisonTable
          primaryData={primaryData}
          comparisonData={comparisonData}
          isLoading={comparisonStats.isPending}
          isError={comparisonStats.isError}
          comparisonLabel={
            compareRegion?.type === "bundesland" ? compareRegion.name : "Region B"
          }
        />
      </div>
    </section>
  );
}

interface ComparisonTableProps {
  primaryData: StatsScopeDTO;
  comparisonData: StatsScopeDTO | undefined;
  isLoading: boolean;
  isError: boolean;
  comparisonLabel: string;
}

function ComparisonTable({
  primaryData,
  comparisonData,
  isLoading,
  isError,
  comparisonLabel,
}: ComparisonTableProps) {
  const metrics = [
    {
      label: "Hospitals",
      primary: primaryData.hospital_count,
      comparison: comparisonData?.hospital_count,
    },
    {
      label: "Total Beds",
      primary: primaryData.total_beds,
      comparison: comparisonData?.total_beds,
    },
    {
      label: "Avg Beds",
      primary: Math.round(primaryData.avg_beds),
      comparison: comparisonData ? Math.round(comparisonData.avg_beds) : undefined,
    },
    {
      label: "Inpatient Cases",
      primary: primaryData.total_inpatient_cases,
      comparison: comparisonData?.total_inpatient_cases,
    },
    {
      label: "Avg Inpatient",
      primary: Math.round(primaryData.avg_inpatient_cases),
      comparison: comparisonData
        ? Math.round(comparisonData.avg_inpatient_cases)
        : undefined,
    },
    {
      label: "Outpatient Cases",
      primary: primaryData.total_outpatient_cases,
      comparison: comparisonData?.total_outpatient_cases,
    },
  ];


  return (
    <div className="min-w-full space-y-4">
      <table className="w-full border-collapse text-sm">
        <thead>
          <tr className="border-b">
            <th className="py-2 pr-3 text-left font-semibold text-foreground">
              Metric
            </th>
            <th className="py-2 px-3 text-right font-semibold">🔴 Region A</th>
            <th className="py-2 px-3 text-right font-semibold">🟣 {comparisonLabel}</th>
          </tr>
        </thead>
        <tbody>
          {metrics.map((metric) => (
            <tr key={metric.label} className="border-b">
              <td className="py-3 pr-3 text-muted-foreground">{metric.label}</td>
              <td
                className={`py-3 px-3 text-right font-medium ${getHighlightClass(
                  metric.comparison,
                  metric.primary
                )}`}
              >
                {metric.primary?.toLocaleString("de-DE") ?? "—"}
              </td>
              <td
                className={`py-3 px-3 text-right font-medium ${
                  isLoading
                    ? "text-muted-foreground"
                    : isError
                      ? "text-destructive"
                      : getHighlightClass(metric.primary, metric.comparison)
                }`}
              >
                {isLoading ? (
                  <Skeleton className="h-4 w-12 ml-auto" />
                ) : isError ? (
                  <span className="text-xs">—</span>
                ) : (
                  (metric.comparison?.toLocaleString("de-DE") ?? "—")
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="pt-2">
        <h4 className="mb-3 text-sm font-semibold text-foreground">Top Diagnoses</h4>
        <div className="space-y-3">
          <div>
            <div className="mb-2 text-xs font-medium text-foreground">🔴 Region A</div>
            <table className="w-full border-collapse text-sm">
              <tbody>
                {primaryData.top_diagnoses.map((item) => (
                  <tr key={item.icd_code} className="border-b">
                    <td className="py-2 pr-3">
                      <div className="font-medium text-foreground">
                        {item.icd_code}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        {item.term || "—"}
                      </div>
                    </td>
                    <td className="py-2 px-3 text-right text-foreground">
                      {item.total_cases.toLocaleString("de-DE")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {comparisonData && (
            <div>
              <div className="mb-2 text-xs font-medium text-foreground">
                🟣 {comparisonLabel}
              </div>
              <table className="w-full border-collapse text-sm">
                <tbody>
                  {comparisonData.top_diagnoses.map((item) => (
                    <tr key={item.icd_code} className="border-b">
                      <td className="py-2 pr-3">
                        <div className="font-medium text-foreground">
                          {item.icd_code}
                        </div>
                        <div className="text-xs text-muted-foreground">
                          {item.term || "—"}
                        </div>
                      </td>
                      <td
                        className={`py-2 px-3 text-right ${
                          isLoading ? "text-muted-foreground" : "text-foreground"
                        }`}
                      >
                        {isLoading ? (
                          <Skeleton className="h-4 w-12 ml-auto" />
                        ) : (
                          item.total_cases.toLocaleString("de-DE")
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      <div className="pt-2">
        <h4 className="mb-3 text-sm font-semibold text-foreground">
          Top Procedures
        </h4>
        <div className="space-y-3">
          <div>
            <div className="mb-2 text-xs font-medium text-foreground">🔴 Region A</div>
            <table className="w-full border-collapse text-sm">
              <tbody>
                {primaryData.top_procedures.map((item) => (
                  <tr key={item.ops_code} className="border-b">
                    <td className="py-2 pr-3">
                      <div className="font-medium text-foreground">
                        {item.ops_code}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        {item.term || "—"}
                      </div>
                    </td>
                    <td className="py-2 px-3 text-right text-foreground">
                      {item.total_cases.toLocaleString("de-DE")}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {comparisonData && (
            <div>
              <div className="mb-2 text-xs font-medium text-foreground">
                🟣 {comparisonLabel}
              </div>
              <table className="w-full border-collapse text-sm">
                <tbody>
                  {comparisonData.top_procedures.map((item) => (
                    <tr key={item.ops_code} className="border-b">
                      <td className="py-2 pr-3">
                        <div className="font-medium text-foreground">
                          {item.ops_code}
                        </div>
                        <div className="text-xs text-muted-foreground">
                          {item.term || "—"}
                        </div>
                      </td>
                      <td
                        className={`py-2 px-3 text-right ${
                          isLoading ? "text-muted-foreground" : "text-foreground"
                        }`}
                      >
                        {isLoading ? (
                          <Skeleton className="h-4 w-12 ml-auto" />
                        ) : (
                          item.total_cases.toLocaleString("de-DE")
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function getHighlightClass(
  primary: number | undefined,
  comparison: number | undefined,
): string {
  if (primary === undefined || comparison === undefined) {
    return "text-muted-foreground";
  }
  if (comparison > primary) {
    return "text-green-600 font-semibold";
  }
  return "text-foreground";
}
