"use client";

import type { LayerProps, SourceProps } from "react-map-gl/mapbox";
import { Layer, Source } from "react-map-gl/mapbox";

type GeoJsonData = Extract<SourceProps, { type: "geojson" }>["data"];
type FillLayerProps = Extract<LayerProps, { type: "fill" }>;
type LineLayerProps = Extract<LayerProps, { type: "line" }>;
type FillPaint = NonNullable<FillLayerProps["paint"]>;

interface Props {
  statesData: GeoJsonData;
  selectedBundesland: string | null;
  hoveredBundesland: string | null;
  choroplethColorMap: Record<string, string> | null;
  comparisonBundesland?: string | null;
}

export function choroplethColor(share: number): string {
  if (share >= 0.40) return "#08306b";
  if (share >= 0.20) return "#2171b5";
  if (share >= 0.10) return "#6baed6";
  if (share >= 0.05) return "#c6dbef";
  return "#f7fbff";
}

export function BundeslandLayer({ statesData, selectedBundesland, hoveredBundesland, choroplethColorMap, comparisonBundesland }: Props) {
  let fillLayer: FillLayerProps;
  let borderLayer: LineLayerProps;

  if (choroplethColorMap) {
    const colorPairs = Object.entries(choroplethColorMap).flat();

    fillLayer = {
      id: "bundesland-fill",
      type: "fill",
      paint: {
        "fill-color": ["match", ["get", "NAME_1"], ...colorPairs, "#f7fbff"] as FillPaint["fill-color"],
        "fill-opacity": [
          "case",
          ["==", ["get", "NAME_1"], hoveredBundesland ?? ""],
          0.9,
          0.7,
        ],
      },
    };

    borderLayer = {
      id: "bundesland-borders",
      type: "line",
      paint: {
        "line-color": "#4b5563",
        "line-width": 1.4,
      },
    };
  } else {
    fillLayer = {
      id: "bundesland-fill",
      type: "fill",
      paint: {
        "fill-color": [
          "case",
          ["==", ["get", "NAME_1"], selectedBundesland ?? ""],
          "#2563eb",
          ["==", ["get", "NAME_1"], comparisonBundesland ?? ""],
          "#800080",
          ["==", ["get", "NAME_1"], hoveredBundesland ?? ""],
          "#93c5fd",
          "#2563eb",
        ],
        "fill-opacity": [
          "case",
          ["==", ["get", "NAME_1"], selectedBundesland ?? ""],
          0.3,
          ["==", ["get", "NAME_1"], comparisonBundesland ?? ""],
          0.15,
          ["==", ["get", "NAME_1"], hoveredBundesland ?? ""],
          0.18,
          0.02,
        ],
      },
    };

    borderLayer = {
      id: "bundesland-borders",
      type: "line",
      paint: {
        "line-color": [
          "case",
          ["==", ["get", "NAME_1"], selectedBundesland ?? ""],
          "#1d4ed8",
          ["==", ["get", "NAME_1"], comparisonBundesland ?? ""],
          "#800080",
          "#4b5563",
        ],
        "line-width": [
          "case",
          ["==", ["get", "NAME_1"], selectedBundesland ?? ""],
          2.8,
          ["==", ["get", "NAME_1"], comparisonBundesland ?? ""],
          2.8,
          1.4,
        ],
      },
    };
  }

  return (
    <Source id="germany-states" type="geojson" data={statesData}>
      <Layer {...fillLayer} />
      <Layer {...borderLayer} />
    </Source>
  );
}
