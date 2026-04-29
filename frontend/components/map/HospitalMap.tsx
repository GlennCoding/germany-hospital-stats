"use client";

import { useEffect, useState } from "react";
import type { MapMouseEvent } from "mapbox-gl";
import type { LayerProps, SourceProps } from "react-map-gl/mapbox";
import Map, { Layer, Source } from "react-map-gl/mapbox";
import { HospitalMarkers } from "@/components/map/HospitalMarkers";
import { RadiusCircle } from "@/components/map/RadiusCircle";
import { useFilterStore } from "@/store/useFilterStore";

const GERMANY_VIEW_STATE = {
  latitude: 51.1657,
  longitude: 10.4515,
  zoom: 5.5,
};

const INTERACTIVE_LAYER_IDS = ["bundesland-fill", "bundesland-borders"] as const;
type FillLayerProps = Extract<LayerProps, { type: "fill" }>;
type LineLayerProps = Extract<LayerProps, { type: "line" }>;

const bundeslandFillLayer: FillLayerProps = {
  id: "bundesland-fill",
  type: "fill",
  paint: {
    "fill-color": "#2563eb",
    "fill-opacity": 0.02,
  },
};

const bundeslandBorderLayer: LineLayerProps = {
  id: "bundesland-borders",
  type: "line",
  paint: {
    "line-color": "#4b5563",
    "line-width": 1.4,
  },
};

type GeoJsonData = Extract<SourceProps, { type: "geojson" }>["data"];
type GermanyStateFeature = {
  properties?: {
    NAME_1?: string;
  };
};

export function HospitalMap() {
  const mapboxToken = process.env.NEXT_PUBLIC_MAPBOX_TOKEN;
  const regionMode = useFilterStore((state) => state.regionMode);
  const selectedBundesland = useFilterStore((state) => state.selectedBundesland);
  const selectBundesland = useFilterStore((state) => state.selectBundesland);
  const radiusPin = useFilterStore((state) => state.radiusPin);
  const pinRadius = useFilterStore((state) => state.pinRadius);
  const [statesData, setStatesData] = useState<GeoJsonData | null>(null);
  const [hasGeoJsonError, setHasGeoJsonError] = useState(false);
  const [hoveredBundesland, setHoveredBundesland] = useState<string | null>(null);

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

  const isBundeslandMode = regionMode === "bundesland";
  const isCustomRegionMode = regionMode === "customRegion";

  const fillLayer: FillLayerProps = {
    ...bundeslandFillLayer,
    paint: {
      "fill-color": [
        "case",
        ["==", ["get", "NAME_1"], selectedBundesland ?? ""],
        "#2563eb",
        ["==", ["get", "NAME_1"], hoveredBundesland ?? ""],
        "#93c5fd",
        "#2563eb",
      ],
      "fill-opacity": [
        "case",
        ["==", ["get", "NAME_1"], selectedBundesland ?? ""],
        0.3,
        ["==", ["get", "NAME_1"], hoveredBundesland ?? ""],
        0.18,
        0.02,
      ],
    },
  };
  const borderLayer: LineLayerProps = {
    ...bundeslandBorderLayer,
    paint: {
      "line-color": [
        "case",
        ["==", ["get", "NAME_1"], selectedBundesland ?? ""],
        "#1d4ed8",
        "#4b5563",
      ],
      "line-width": [
        "case",
        ["==", ["get", "NAME_1"], selectedBundesland ?? ""],
        2.8,
        1.4,
      ],
    },
  };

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
    if (isBundeslandMode) {
      const feature = event.features?.[0] as GermanyStateFeature | undefined;
      const name = feature?.properties?.NAME_1 ?? null;
      if (name) {
        selectBundesland(name);
      }
      return;
    }

    if (isCustomRegionMode) {
      pinRadius(event.lngLat.lat, event.lngLat.lng, radiusPin?.radius_km ?? 50);
    }
  }

  const cursor = isBundeslandMode
    ? "pointer"
    : isCustomRegionMode
      ? "crosshair"
      : "grab";

  return (
    <div className="h-full w-full bg-slate-100">
      <Map
        dragPan={!isBundeslandMode}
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
        <Source id="germany-states" type="geojson" data={statesData}>
          <Layer {...fillLayer} />
          <Layer {...borderLayer} />
        </Source>
        <HospitalMarkers />
        {isCustomRegionMode && radiusPin && (
          <RadiusCircle
            pin={radiusPin}
            onDragEnd={(lat, lon) => pinRadius(lat, lon, radiusPin.radius_km)}
          />
        )}
      </Map>
    </div>
  );
}
