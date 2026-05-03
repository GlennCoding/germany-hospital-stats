"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import type { MapMouseEvent } from "mapbox-gl";
import Map, { type MapRef, type SourceProps } from "react-map-gl/mapbox";
import { BundeslandLayer, choroplethColor } from "@/components/map/BundeslandLayer";
import { HospitalMarkers } from "@/components/map/HospitalMarkers";
import { RadiusCircle } from "@/components/map/RadiusCircle";
import { useBundeslaenderStats } from "@/hooks/useBundeslaenderStats";
import { useFilterStore } from "@/store/useFilterStore";

const GERMANY_VIEW_STATE = {
  latitude: 51.1657,
  longitude: 10.4515,
  zoom: 5.5,
};

const INTERACTIVE_LAYER_IDS = ["bundesland-fill", "bundesland-borders"] as const;

type GeoJsonData = Extract<SourceProps, { type: "geojson" }>["data"];
type GermanyStateFeature = {
  properties?: {
    NAME_1?: string;
  };
};

export function HospitalMap() {
  const mapboxToken = process.env.NEXT_PUBLIC_MAPBOX_TOKEN;
  const mapRef = useRef<MapRef | null>(null);
  const regionMode = useFilterStore((state) => state.regionMode);
  const activeSidebarPanel = useFilterStore((state) => state.activeSidebarPanel);
  const selectedBundesland = useFilterStore((state) => state.selectedBundesland);
  const selectBundesland = useFilterStore((state) => state.selectBundesland);
  const radiusPin = useFilterStore((state) => state.radiusPin);
  const pinRadius = useFilterStore((state) => state.pinRadius);
  const selectedICD = useFilterStore((state) => state.selectedICD);
  const selectedOPS = useFilterStore((state) => state.selectedOPS);
  const mapFlyToTarget = useFilterStore((state) => state.mapFlyToTarget);
  const comparisonEnabled = useFilterStore((state) => state.comparisonEnabled);
  const comparisonType = useFilterStore((state) => state.comparisonType);
  const compareRegion = useFilterStore((state) => state.compareRegion);
  const setCompareRegion = useFilterStore((state) => state.setCompareRegion);
  const [statesData, setStatesData] = useState<GeoJsonData | null>(null);
  const [hasGeoJsonError, setHasGeoJsonError] = useState(false);
  const [hoveredBundesland, setHoveredBundesland] = useState<string | null>(null);

  const { data: bundeslaenderStats } = useBundeslaenderStats();

  const choroplethColorMap = useMemo(() => {
    if (!bundeslaenderStats) return null;
    if (selectedICD) {
      const total = bundeslaenderStats.reduce(
        (sum, b) => sum + (b.top_diagnoses[0]?.total_cases ?? 0),
        0,
      );
      if (total === 0) return null;
      return Object.fromEntries(
        bundeslaenderStats.map((b) => {
          const share = (b.top_diagnoses[0]?.total_cases ?? 0) / total;
          return [b.bundesland, choroplethColor(share)];
        }),
      );
    }
    if (selectedOPS) {
      const total = bundeslaenderStats.reduce(
        (sum, b) => sum + (b.top_procedures[0]?.total_cases ?? 0),
        0,
      );
      if (total === 0) return null;
      return Object.fromEntries(
        bundeslaenderStats.map((b) => {
          const share = (b.top_procedures[0]?.total_cases ?? 0) / total;
          return [b.bundesland, choroplethColor(share)];
        }),
      );
    }
    return null;
  }, [selectedICD, selectedOPS, bundeslaenderStats]);

  useEffect(() => {
    let isMounted = true;

    async function loadStates() {
      try {
        const response = await fetch("/api/geo/germany-states");

        if (!response.ok) {
          throw new Error("Failed to load Germany state borders.");
        }

        const data = (await response.json()) as GeoJsonData;

        if (isMounted) {
          setStatesData(data);
        }
      } catch {
        if (isMounted) {
          setHasGeoJsonError(true);
        }
      }
    }

    void loadStates();

    return () => {
      isMounted = false;
    };
  }, []);

  useEffect(() => {
    if (!mapFlyToTarget || !statesData || !mapRef.current) {
      return;
    }

    mapRef.current.flyTo({
      center: [mapFlyToTarget.longitude, mapFlyToTarget.latitude],
      zoom: 12,
      duration: 900,
    });
  }, [mapFlyToTarget, statesData]);

  if (!mapboxToken) {
    return (
      <div className="flex h-full w-full items-center justify-center bg-muted/40 px-6">
        <div className="max-w-md rounded-lg border bg-card px-5 py-4 text-sm text-card-foreground shadow-sm">
          Missing `NEXT_PUBLIC_MAPBOX_TOKEN`. Add it to `.env.local` and restart the
          Next.js server.
        </div>
      </div>
    );
  }

  if (hasGeoJsonError) {
    return (
      <div className="flex h-full w-full items-center justify-center bg-muted/40 px-6">
        <div className="max-w-md rounded-lg border bg-card px-5 py-4 text-sm text-card-foreground shadow-sm">
          Unable to load `geo/germany-states.geojson`. Check the file and retry.
        </div>
      </div>
    );
  }

  if (!statesData) {
    return <div className="h-full w-full bg-slate-100" />;
  }

  const isBundeslandMode =
    regionMode === "bundesland" && activeSidebarPanel === "bundesland";
  const isCustomRegionMode =
    regionMode === "customRegion" && activeSidebarPanel === "customRegion";

  function handleMouseMove(event: MapMouseEvent) {
    if (!isBundeslandMode) {
      return;
    }

    const feature = event.features?.[0] as GermanyStateFeature | undefined;
    setHoveredBundesland(feature?.properties?.NAME_1 ?? null);
  }

  function handleMouseLeave() {
    setHoveredBundesland(null);
  }

  function handleClick(event: MapMouseEvent) {
    // Handle custom region pin placement for bundesland comparison
    if (comparisonEnabled && comparisonType === "bundesland" && !compareRegion) {
      setCompareRegion({
        type: "customRegion",
        lat: event.lngLat.lat,
        lon: event.lngLat.lng,
        radius_km: 50,
      });
      return;
    }

    if (isBundeslandMode) {
      const feature = event.features?.[0] as GermanyStateFeature | undefined;
      const name = feature?.properties?.NAME_1 ?? null;
      if (name) {
        selectBundesland(name);
      }
      return;
    }

    if (isCustomRegionMode) {
      if (comparisonEnabled && !compareRegion && comparisonType === "customRegion") {
        setCompareRegion({
          type: "customRegion",
          lat: event.lngLat.lat,
          lon: event.lngLat.lng,
          radius_km: 50,
        });
      } else {
        pinRadius(event.lngLat.lat, event.lngLat.lng, radiusPin?.radius_km ?? 50);
      }
    }
  }

  const cursor =
    (comparisonEnabled && comparisonType === "bundesland" && !compareRegion) ||
    (isCustomRegionMode && comparisonEnabled && !compareRegion && comparisonType === "customRegion")
      ? "cell"
      : isBundeslandMode
        ? "pointer"
        : isCustomRegionMode
          ? "crosshair"
          : "grab";

  return (
    <div className="h-full w-full bg-slate-100">
      <Map
        ref={mapRef}
        dragPan
        initialViewState={GERMANY_VIEW_STATE}
        interactiveLayerIds={
          isBundeslandMode ? [...INTERACTIVE_LAYER_IDS] : undefined
        }
        mapStyle="mapbox://styles/mapbox/light-v11"
        mapboxAccessToken={mapboxToken}
        cursor={cursor}
        onClick={handleClick}
        onMouseLeave={handleMouseLeave}
        onMouseMove={handleMouseMove}
        style={{ width: "100%", height: "100%" }}
      >
        <BundeslandLayer
          statesData={statesData}
          selectedBundesland={selectedBundesland}
          hoveredBundesland={hoveredBundesland}
          choroplethColorMap={choroplethColorMap}
          comparisonBundesland={
            compareRegion?.type === "bundesland" || compareRegion?.type === "bundeslandVsBundesland"
              ? compareRegion.name
              : null
          }
        />
        <HospitalMarkers />
        {isCustomRegionMode && radiusPin && (
          <RadiusCircle
            pin={radiusPin}
            onDragEnd={(lat, lon) => pinRadius(lat, lon, radiusPin.radius_km)}
            color="#ef4444"
          />
        )}
        {isCustomRegionMode && compareRegion?.type === "customRegion" && (
          <RadiusCircle
            pin={compareRegion}
            onDragEnd={(lat, lon) =>
              setCompareRegion({ ...compareRegion, lat, lon })
            }
            color="#8000ff"
          />
        )}
        {isBundeslandMode && compareRegion?.type === "customRegion" && (
          <RadiusCircle
            pin={compareRegion}
            onDragEnd={(lat, lon) =>
              setCompareRegion({ ...compareRegion, lat, lon })
            }
            color="#8000ff"
          />
        )}
      </Map>
    </div>
  );
}
