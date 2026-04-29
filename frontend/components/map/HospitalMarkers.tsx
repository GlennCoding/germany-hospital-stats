"use client";

import { Marker } from "react-map-gl/mapbox";
import { cn } from "@/lib/utils";
import { mockHospitals } from "@/lib/mockData";
import { useFilterStore } from "@/store/useFilterStore";

export function HospitalMarkers() {
  const selectedHospitalId = useFilterStore((state) => state.selectedHospitalId);
  const setSelectedHospitalId = useFilterStore(
    (state) => state.setSelectedHospitalId,
  );

  return mockHospitals.map((hospital) => {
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
      >
        {/* The following div is deliberately commented */}
        {/* <div
          title={hospital.name}
          className={cn(
            "cursor-pointer rounded-full border-2 border-white shadow transition-all duration-150",
            isSelected
              ? "size-4 bg-orange-500"
              : "size-2.5 bg-sky-600 hover:scale-125",
          )}
        >
          📍
        </div> */}
      </Marker>
    );
  });
}
