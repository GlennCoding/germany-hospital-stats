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
            Region A vs Region B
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
}

function ComparisonTable({
  primaryData,
  comparisonData,
  isLoading,
  isError,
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

  // Merge top diagnoses and procedures
  const allDiagnosisCodes = new Set([
    ...primaryData.top_diagnoses.map((d) => d.icd_code),
    ...(comparisonData?.top_diagnoses.map((d) => d.icd_code) ?? []),
  ]);

  const allProcedureCodes = new Set([
    ...primaryData.top_procedures.map((p) => p.ops_code),
    ...(comparisonData?.top_procedures.map((p) => p.ops_code) ?? []),
  ]);

  const mergedDiagnoses = Array.from(allDiagnosisCodes).map((code) => {
    const primaryDiag = primaryData.top_diagnoses.find((d) => d.icd_code === code);
    const comparisonDiag = comparisonData?.top_diagnoses.find(
      (d) => d.icd_code === code,
    );
    const term = primaryDiag?.term ?? comparisonDiag?.term;

    return {
      code,
      term,
      primary: primaryDiag?.total_cases ?? 0,
      comparison: comparisonDiag?.total_cases ?? 0,
    };
  });

  const mergedProcedures = Array.from(allProcedureCodes).map((code) => {
    const primaryProc = primaryData.top_procedures.find((p) => p.ops_code === code);
    const comparisonProc = comparisonData?.top_procedures.find(
      (p) => p.ops_code === code,
    );
    const term = primaryProc?.term ?? comparisonProc?.term;

    return {
      code,
      term,
      primary: primaryProc?.total_cases ?? 0,
      comparison: comparisonProc?.total_cases ?? 0,
    };
  });

  return (
    <div className="min-w-full space-y-4">
      <table className="w-full border-collapse text-sm">
        <thead>
          <tr className="border-b">
            <th className="py-2 pr-3 text-left font-semibold text-foreground">
              Metric
            </th>
            <th className="py-2 px-3 text-right font-semibold">🔴 Region A</th>
            <th className="py-2 px-3 text-right font-semibold">🟣 Region B</th>
          </tr>
        </thead>
        <tbody>
          {metrics.map((metric) => (
            <tr key={metric.label} className="border-b">
              <td className="py-3 pr-3 text-muted-foreground">{metric.label}</td>
              <td className="py-3 px-3 text-right font-medium text-foreground">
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
        <table className="w-full border-collapse text-sm">
          <tbody>
            {mergedDiagnoses.map((item) => (
              <tr key={item.code} className="border-b">
                <td
                  className="py-2 pr-3 font-medium text-foreground cursor-help"
                  title={item.term || "No term available"}
                >
                  {item.code}
                </td>
                <td className="py-2 px-3 text-right text-muted-foreground">
                  {item.primary.toLocaleString("de-DE")}
                </td>
                <td
                  className={`py-2 px-3 text-right ${getHighlightClass(
                    item.primary,
                    item.comparison,
                  )}`}
                >
                  {isLoading ? (
                    <Skeleton className="h-4 w-12 ml-auto" />
                  ) : (
                    item.comparison.toLocaleString("de-DE")
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="pt-2">
        <h4 className="mb-3 text-sm font-semibold text-foreground">
          Top Procedures
        </h4>
        <table className="w-full border-collapse text-sm">
          <tbody>
            {mergedProcedures.map((item) => (
              <tr key={item.code} className="border-b">
                <td
                  className="py-2 pr-3 font-medium text-foreground cursor-help"
                  title={item.term || "No term available"}
                >
                  {item.code}
                </td>
                <td className="py-2 px-3 text-right text-muted-foreground">
                  {item.primary.toLocaleString("de-DE")}
                </td>
                <td
                  className={`py-2 px-3 text-right ${getHighlightClass(
                    item.primary,
                    item.comparison,
                  )}`}
                >
                  {isLoading ? (
                    <Skeleton className="h-4 w-12 ml-auto" />
                  ) : isError ? (
                    <span className="text-xs text-destructive">Error</span>
                  ) : (
                    item.comparison.toLocaleString("de-DE")
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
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
