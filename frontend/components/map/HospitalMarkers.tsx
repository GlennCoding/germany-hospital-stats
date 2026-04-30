"use client";

import { Marker } from "react-map-gl/mapbox";
import { useMapHospitals } from "@/hooks/useMapHospitals";
import { useFilterStore } from "@/store/useFilterStore";

export function HospitalMarkers() {
  const selectedHospitalId = useFilterStore((state) => state.selectedHospitalId);
  const setSelectedHospitalId = useFilterStore(
    (state) => state.setSelectedHospitalId,
  );
  const { data } = useMapHospitals();

  if (!data) return null;

  return data.map((hospital) => {
    const isSelected = hospital.hospital_id === selectedHospitalId;
    return (
      <Marker
        key={hospital.hospital_id}
        longitude={hospital.longitude}
        latitude={hospital.latitude}
        onClick={(e) => {
          e.originalEvent.stopPropagation();
          setSelectedHospitalId(hospital.hospital_id);
        }}
        anchor="bottom"
        color={isSelected ? "#eb4034" : "#34c0eb"}
        style={{ cursor: "pointer" }}
      />
    );
  });
}
