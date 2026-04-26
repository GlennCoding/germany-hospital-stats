
-- Trigger function
CREATE OR REPLACE FUNCTION hospital_years_set_location_from_lat_lng()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
  -- INSERT: always compute
  -- UPDATE: only compute when lat/lon changed
  IF TG_OP = 'INSERT'
     OR NEW.latitude  IS DISTINCT FROM OLD.latitude
     OR NEW.longitude IS DISTINCT FROM OLD.longitude
  THEN
  -- Fallback: 
    IF NEW.latitude IS NULL OR NEW.longitude IS NULL THEN
      NEW.location := NULL;
    ELSE
      -- ST_MakePoint(longitude, latitude) = create geometrical point, representing location
      -- ST_SetSRID = postgres should interpret location as SRID 4326 coordinates
      NEW.location := ST_SetSRID(
        ST_MakePoint(NEW.longitude, NEW.latitude),
        4326
      )::geography; -- type cast
    END IF;
  END IF;

  RETURN NEW;
END;
$$;

-- Trigger (drop + create so it can be re-run)
DROP TRIGGER IF EXISTS trg_hospital_years_set_location ON hospital_years;

CREATE TRIGGER trg_hospital_years_set_location
BEFORE INSERT OR UPDATE OF latitude, longitude
ON hospital_years
FOR EACH ROW
-- connect to trigger function from above
EXECUTE FUNCTION hospital_years_set_location_from_lat_lng();
