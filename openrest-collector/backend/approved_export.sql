-- Run manually after checking photos, privacy, duplicate records, coordinates and consent.
-- Only approved free-public-access observations are selected. No personal identifiers,
-- notes, place names, exact capture timestamps or private photo paths are exported.
select id, ((observation->>'observed_at')::timestamptz at time zone 'Asia/Tokyo')::date as observed_date,
  (observation->>'latitude')::numeric as latitude, (observation->>'longitude')::numeric as longitude,
  observation->>'location_source' as location_source, observation->>'gps_accuracy_m' as gps_accuracy_m,
  observation->>'facility_type' as facility_type, observation->>'capacity' as capacity,
  observation->>'seat_height_cm' as seat_height_cm, observation->>'backrest' as backrest,
  observation->>'armrests' as armrests, observation->>'shelter' as shelter,
  observation->>'free_access' as free_access, observation->>'step_free' as step_free,
  observation->>'wheelchair_space' as wheelchair_space, observation->>'condition' as condition,
  observation->>'material' as material, 'field_survey' as source, 'approved' as verification_status,
  'https://creativecommons.org/licenses/by/4.0/' as license
from public.openrest_observations
where review_status='approved' and observation->>'free_access'='yes'
order by id;
