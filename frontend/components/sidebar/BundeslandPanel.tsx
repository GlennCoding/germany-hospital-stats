"use client";

import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { QueryError } from "@/components/ui/query-error";
import { StatsPanel, StatsPanelSkeleton } from "@/components/panels/StatsPanel";
import { bundeslandNames } from "@/lib/bundeslaender";
import { useStatistics } from "@/hooks/useStatistics";
import { useFilterStore } from "@/store/useFilterStore";

export function BundeslandPanel() {
  const selectedBundesland = useFilterStore((state) => state.selectedBundesland);
  const selectBundesland = useFilterStore((state) => state.selectBundesland);
  const stats = useStatistics();

  return (
    <div className="flex h-full flex-col">
      <div className="space-y-4">
        <div className="space-y-2">
          <h2 className="text-lg font-semibold text-foreground">Bundesland</h2>
          <p className="text-sm leading-6 text-muted-foreground">
            Select a Bundesland from the map or choose one from the dropdown.
          </p>
        </div>

        <div className="space-y-3">
          <Select
            value={selectedBundesland ?? undefined}
            onValueChange={(value) => selectBundesland(value)}
          >
            <SelectTrigger className="bg-background">
              <SelectValue placeholder="Select a Bundesland" />
            </SelectTrigger>
            <SelectContent>
              {bundeslandNames.map((name) => (
                <SelectItem key={name} value={name}>
                  {name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={() => selectBundesland(null)}
            disabled={!selectedBundesland}
          >
            Clear selection
          </Button>
        </div>
      </div>

      <div className="mt-6 flex-1 pr-1">
        {!selectedBundesland ? (
          <div className="rounded-lg border border-dashed bg-background px-4 py-5">
            <p className="text-sm leading-6 text-muted-foreground">
              Click a Bundesland or select from dropdown.
            </p>
          </div>
        ) : stats.isPending ? (
          <StatsPanelSkeleton />
        ) : stats.isError ? (
          <QueryError
            message={stats.error.message}
            onRetry={() => stats.refetch()}
          />
        ) : stats.data ? (
          <StatsPanel title={selectedBundesland} stats={stats.data} />
        ) : null}
      </div>
    </div>
  );
}

