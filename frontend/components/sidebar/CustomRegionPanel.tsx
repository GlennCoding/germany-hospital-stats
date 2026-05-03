"use client";

import { useEffect, useState } from "react";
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
import { ComparisonPanel } from "@/components/panels/ComparisonPanel";
import { useStatistics } from "@/hooks/useStatistics";
import { useFilterStore } from "@/store/useFilterStore";
import { bundeslandNames } from "@/lib/bundeslaender";

export function CustomRegionPanel() {
  const radiusPin = useFilterStore((state) => state.radiusPin);
  const pinRadius = useFilterStore((state) => state.pinRadius);
  const clearPin = useFilterStore((state) => state.clearPin);
  const regionMode = useFilterStore((state) => state.regionMode);
  const comparisonEnabled = useFilterStore((state) => state.comparisonEnabled);
  const comparisonType = useFilterStore((state) => state.comparisonType);
  const compareRegion = useFilterStore((state) => state.compareRegion);
  const enableComparison = useFilterStore((state) => state.enableComparison);
  const setCompareRegion = useFilterStore((state) => state.setCompareRegion);
  const disableComparison = useFilterStore((state) => state.disableComparison);
  const stats = useStatistics();

  const [latFocused, setLatFocused] = useState(false);
  const [lonFocused, setLonFocused] = useState(false);
  const [latDraft, setLatDraft] = useState("");
  const [lonDraft, setLonDraft] = useState("");
  const [compareLatFocused, setCompareLatFocused] = useState(false);
  const [compareLonFocused, setCompareLonFocused] = useState(false);
  const [compareLatDraft, setCompareLatDraft] = useState("");
  const [compareLonDraft, setCompareLonDraft] = useState("");

  useEffect(() => {
    if (!radiusPin && comparisonEnabled) {
      disableComparison();
    }
  }, [radiusPin, comparisonEnabled, disableComparison]);

  useEffect(() => {
    if (regionMode !== "customRegion" && comparisonEnabled) {
      disableComparison();
    }
  }, [regionMode, comparisonEnabled, disableComparison]);

  const compareCustomRegion =
    compareRegion?.type === "customRegion" ? compareRegion : null;

  const displayLat = latFocused ? latDraft : (radiusPin?.lat.toFixed(4) ?? "");
  const displayLon = lonFocused ? lonDraft : (radiusPin?.lon.toFixed(4) ?? "");
  const displayCompareLat = compareLatFocused
    ? compareLatDraft
    : (compareCustomRegion?.lat.toFixed(4) ?? "");
  const displayCompareLon = compareLonFocused
    ? compareLonDraft
    : (compareCustomRegion?.lon.toFixed(4) ?? "");

  function handleLatChange(value: string) {
    setLatDraft(value);
    const lat = parseFloat(value);
    const lon = radiusPin?.lon ?? parseFloat(displayLon);
    if (isFinite(lat) && isFinite(lon)) {
      pinRadius(lat, lon, radiusPin?.radius_km ?? 50);
    }
  }

  function handleLonChange(value: string) {
    setLonDraft(value);
    const lat = radiusPin?.lat ?? parseFloat(displayLat);
    const lon = parseFloat(value);
    if (isFinite(lat) && isFinite(lon)) {
      pinRadius(lat, lon, radiusPin?.radius_km ?? 50);
    }
  }

  function handleRadiusChange(value: number) {
    if (radiusPin) {
      pinRadius(radiusPin.lat, radiusPin.lon, value);
    }
  }

  function handleClear() {
    if (compareCustomRegion) {
      pinRadius(
        compareCustomRegion.lat,
        compareCustomRegion.lon,
        compareCustomRegion.radius_km,
      );
      setCompareLatDraft("");
      setCompareLonDraft("");
      disableComparison();
    } else {
      clearPin();
      setLatDraft("");
      setLonDraft("");
      disableComparison();
    }
  }

  function handleComparisonLatChange(value: string) {
    setCompareLatDraft(value);
    const lat = parseFloat(value);
    const lon = compareCustomRegion?.lon ?? parseFloat(displayCompareLon);
    if (compareCustomRegion && isFinite(lat) && isFinite(lon)) {
      setCompareRegion({ ...compareCustomRegion, lat, lon });
    }
  }

  function handleComparisonLonChange(value: string) {
    setCompareLonDraft(value);
    const lat = compareCustomRegion?.lat ?? parseFloat(displayCompareLat);
    const lon = parseFloat(value);
    if (compareCustomRegion && isFinite(lat) && isFinite(lon)) {
      setCompareRegion({ ...compareCustomRegion, lat, lon });
    }
  }

  function handleComparisonRadiusChange(value: number) {
    if (compareCustomRegion) {
      setCompareRegion({ ...compareCustomRegion, radius_km: value });
    }
  }

  function handleCompareRegionClick() {
    enableComparison("customRegion");
  }

  function handleCompareStateClick() {
    enableComparison("bundesland");
  }

  return (
    <div className="flex h-full flex-col">
      <div className="space-y-4">
        <div className="space-y-2">
          <h2 className="text-lg font-semibold text-foreground">Custom Region</h2>
          <p className="text-sm leading-6 text-muted-foreground">
            Click the map to place a pin, then adjust the radius.
          </p>
        </div>

        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-2">
            <div className="space-y-1">
              <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                Latitude
              </label>
              <input
                type="number"
                step="0.0001"
                placeholder="e.g. 48.1351"
                value={displayLat}
                onFocus={() => {
                  setLatFocused(true);
                  setLatDraft(displayLat);
                }}
                onBlur={() => setLatFocused(false)}
                onChange={(e) => handleLatChange(e.target.value)}
                className="w-full rounded-md border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/40"
              />
            </div>
            <div className="space-y-1">
              <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                Longitude
              </label>
              <input
                type="number"
                step="0.0001"
                placeholder="e.g. 11.5820"
                value={displayLon}
                onFocus={() => {
                  setLonFocused(true);
                  setLonDraft(displayLon);
                }}
                onBlur={() => setLonFocused(false)}
                onChange={(e) => handleLonChange(e.target.value)}
                className="w-full rounded-md border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/40"
              />
            </div>
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                Radius
              </label>
              <span className="text-sm font-semibold text-foreground">
                {radiusPin?.radius_km ?? 50} km
              </span>
            </div>
            <input
              type="range"
              min={10}
              max={200}
              step={5}
              value={radiusPin?.radius_km ?? 50}
              disabled={!radiusPin}
              onChange={(e) => handleRadiusChange(Number(e.target.value))}
              className="w-full accent-primary disabled:opacity-40"
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>10 km</span>
              <span>200 km</span>
            </div>
          </div>

          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={handleClear}
            disabled={!radiusPin}
          >
            Clear pin
          </Button>

          {radiusPin && (
            <div className="space-y-2">
              <p className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                Compare with...
              </p>
              <div className="grid grid-cols-2 gap-2">
                <Button
                  type="button"
                  variant={
                    comparisonEnabled && comparisonType === "customRegion"
                      ? "default"
                      : "outline"
                  }
                  className="w-full"
                  onClick={handleCompareRegionClick}
                >
                  📍 Region
                </Button>
                <Button
                  type="button"
                  variant={
                    comparisonEnabled && comparisonType === "bundesland"
                      ? "default"
                      : "outline"
                  }
                  className="w-full"
                  onClick={handleCompareStateClick}
                >
                  🗺 State
                </Button>
              </div>
            </div>
          )}

          {comparisonEnabled &&
            comparisonType === "customRegion" &&
            !compareRegion && (
              <div className="rounded-lg border border-blue-200 bg-blue-50 px-3 py-3 text-sm text-blue-900">
                Click the map to place a comparison region
              </div>
            )}

          {comparisonEnabled && comparisonType === "bundesland" && (
            <div className="space-y-2">
              <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                Select State
              </label>
              <Select
                value={
                  compareRegion?.type === "bundesland" ? compareRegion.name : ""
                }
                onValueChange={(value) => {
                  if (value) {
                    setCompareRegion({ type: "bundesland", name: value });
                  }
                }}
              >
                <SelectTrigger>
                  <SelectValue placeholder="— Choose a state —" />
                </SelectTrigger>
                <SelectContent>
                  {bundeslandNames.map((name) => (
                    <SelectItem key={name} value={name}>
                      {name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          )}

          {compareCustomRegion && (
            <div className="grid grid-cols-2 gap-2 border-t pt-5 mt-5">
              <div className="space-y-1">
                <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                  Latitude
                </label>
                <input
                  type="number"
                  step="0.0001"
                  placeholder="e.g. 48.1351"
                  value={displayCompareLat}
                  onFocus={() => {
                    setCompareLatFocused(true);
                    setCompareLatDraft(displayCompareLat);
                  }}
                  onBlur={() => setCompareLatFocused(false)}
                  onChange={(e) => handleComparisonLatChange(e.target.value)}
                  className="w-full rounded-md border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/40"
                />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                  Longitude
                </label>
                <input
                  type="number"
                  step="0.0001"
                  placeholder="e.g. 11.5820"
                  value={displayCompareLon}
                  onFocus={() => {
                    setCompareLonFocused(true);
                    setCompareLonDraft(displayCompareLon);
                  }}
                  onBlur={() => setCompareLonFocused(false)}
                  onChange={(e) => handleComparisonLonChange(e.target.value)}
                  className="w-full rounded-md border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/40"
                />
              </div>
            </div>
          )}

          {compareCustomRegion && (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-xs font-medium uppercase tracking-[0.14em] text-muted-foreground">
                  Comparison Radius
                </label>
                <span className="text-sm font-semibold text-foreground">
                  {compareCustomRegion.radius_km} km
                </span>
              </div>
              <input
                type="range"
                min={10}
                max={200}
                step={5}
                value={compareCustomRegion.radius_km}
                onChange={(e) =>
                  handleComparisonRadiusChange(Number(e.target.value))
                }
                className="w-full accent-primary"
              />
              <div className="flex justify-between text-xs text-muted-foreground">
                <span>10 km</span>
                <span>200 km</span>
              </div>
            </div>
          )}
        </div>

        {comparisonEnabled && (
          <Button
            type="button"
            variant="outline"
            className="w-full"
            onClick={disableComparison}
          >
            Cancel comparison
          </Button>
        )}
      </div>

      <div className="mt-6 flex-1 pr-1">
        {radiusPin ? (
          <div className="space-y-4">
            {comparisonEnabled ? (
              <ComparisonPanel />
            ) : stats.isPending ? (
              <StatsPanelSkeleton />
            ) : stats.isError ? (
              <QueryError
                message={stats.error.message}
                onRetry={() => stats.refetch()}
              />
            ) : stats.data ? (
              <StatsPanel title="Custom Region" stats={stats.data} />
            ) : null}
          </div>
        ) : (
          <div className="rounded-lg border border-dashed bg-background px-4 py-5">
            <p className="text-sm leading-6 text-muted-foreground">
              Click anywhere on the map to place a pin.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
