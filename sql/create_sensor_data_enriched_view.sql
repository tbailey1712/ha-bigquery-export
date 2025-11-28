-- ============================================================================
-- SENSOR DATA ENRICHED VIEW - Phase 3A Features
-- ============================================================================
-- Purpose: Add environmental interaction features and weather severity
--          for improved HVAC energy prediction models
--
-- Phase 3A Features Added:
--   - Temperature deltas (outdoor-indoor, zone variance)
--   - Humidity interactions (heat index, dew point)
--   - Weather severity (heating/cooling degree hours)
--   - HVAC load features (weighted by temp delta)
--   - Seasonal HVAC mode indicators
--
-- Created: November 23, 2025
-- Last Updated: November 23, 2025
-- ============================================================================

CREATE OR REPLACE VIEW `ha_data.sensor_data_enriched` AS
WITH
-- Step 1: Get latest outdoor weather conditions for each record
weather_context AS (
  SELECT
    last_changed as weather_timestamp,
    MAX(CASE WHEN entity_id = 'sensor.openweather3_temperature' THEN state_numeric END) as outdoor_temp,
    MAX(CASE WHEN entity_id = 'sensor.openweather3_humidity' THEN state_numeric END) as outdoor_humidity,
    MAX(CASE WHEN entity_id = 'sensor.openweather3_dew_point' THEN state_numeric END) as outdoor_dew_point,
    MAX(CASE WHEN entity_id = 'sensor.openweather3_feels_like_temperature' THEN state_numeric END) as outdoor_feels_like
  FROM `ha_data.sensor_data`
  WHERE entity_id IN (
    'sensor.openweather3_temperature',
    'sensor.openweather3_humidity',
    'sensor.openweather3_dew_point',
    'sensor.openweather3_feels_like_temperature'
  )
    AND state_numeric IS NOT NULL
    AND DATE(last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
  GROUP BY weather_timestamp
),

-- Step 2: Get zone temperature variance for each timestamp
zone_temps AS (
  SELECT
    TIMESTAMP_TRUNC(last_changed, MINUTE) as minute_ts,
    MAX(CASE WHEN entity_id LIKE '%basement%thermostat%' THEN current_temperature END) as basement_temp,
    MAX(CASE WHEN entity_id LIKE '%first%floor%thermostat%' OR entity_id LIKE '%main%floor%thermostat%' THEN current_temperature END) as first_floor_temp,
    MAX(CASE WHEN entity_id LIKE '%upstairs%thermostat%' OR entity_id LIKE '%attic%thermostat%' THEN current_temperature END) as upstairs_temp
  FROM `ha_data.sensor_data`
  WHERE entity_id LIKE '%thermostat%'
    AND current_temperature IS NOT NULL
    AND DATE(last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
  GROUP BY minute_ts
)

-- Main query: Join sensor data with environmental context
SELECT
  s.*,

  -- ========================================
  -- ENVIRONMENTAL CONTEXT (from subqueries)
  -- ========================================
  w.outdoor_temp,
  w.outdoor_humidity,
  w.outdoor_dew_point,
  w.outdoor_feels_like,

  -- ========================================
  -- TEMPERATURE DELTA FEATURES
  -- ========================================

  -- Outdoor-indoor temperature difference (primary heating/cooling load indicator)
  w.outdoor_temp - s.current_temperature as temp_delta_outdoor_indoor,

  -- Zone temperature variance (multi-zone balancing challenge)
  GREATEST(
    COALESCE(z.basement_temp, s.current_temperature),
    COALESCE(z.first_floor_temp, s.current_temperature),
    COALESCE(z.upstairs_temp, s.current_temperature)
  ) - LEAST(
    COALESCE(z.basement_temp, s.current_temperature),
    COALESCE(z.first_floor_temp, s.current_temperature),
    COALESCE(z.upstairs_temp, s.current_temperature)
  ) as temp_variance_zones,

  -- ========================================
  -- HUMIDITY INTERACTION FEATURES
  -- ========================================

  -- Heat index (feels-like temperature accounting for humidity)
  -- Formula: HI = c1 + c2*T + c3*RH + c4*T*RH + c5*T² + c6*RH² + c7*T²*RH + c8*T*RH² + c9*T²*RH²
  -- Simplified for temps > 80°F and RH > 40%
  CASE
    WHEN w.outdoor_temp >= 80 AND w.outdoor_humidity >= 40
    THEN w.outdoor_temp + (0.5555 * ((w.outdoor_humidity / 100 * 6.112 *
         EXP(17.67 * w.outdoor_temp / (w.outdoor_temp + 243.5))) - 10))
    ELSE w.outdoor_temp
  END as heat_index,

  -- Dew point approximation (cooling efficiency indicator)
  -- Simplified Magnus formula
  w.outdoor_temp - ((100 - w.outdoor_humidity) / 5) as dew_point_approx,

  -- ========================================
  -- HVAC LOAD FEATURES
  -- ========================================

  -- HVAC runtime weighted by temperature delta (normalized load)
  CASE
    WHEN s.power_value > 100
    THEN s.time_since_last_change * ABS(w.outdoor_temp - s.current_temperature)
    ELSE 0
  END as hvac_load_weighted,

  -- HVAC power efficiency (watts per degree of temperature difference)
  CASE
    WHEN ABS(w.outdoor_temp - s.target_temperature) > 1
    THEN s.power_value / ABS(w.outdoor_temp - s.target_temperature)
    ELSE NULL
  END as hvac_watts_per_degree,

  -- Setpoint offset (how far from target)
  s.current_temperature - s.target_temperature as temp_offset_from_setpoint,

  -- ========================================
  -- WEATHER SEVERITY FEATURES (DEGREE HOURS)
  -- ========================================

  -- Heating degree hours (HDD) - cumulative heating demand
  -- Base temperature: 65°F (industry standard)
  CASE
    WHEN w.outdoor_temp < 65
    THEN (65 - w.outdoor_temp)
    ELSE 0
  END as heating_degree_hours,

  -- Cooling degree hours (CDD) - cumulative cooling demand
  -- Base temperature: 65°F (industry standard)
  CASE
    WHEN w.outdoor_temp > 65
    THEN (w.outdoor_temp - 65)
    ELSE 0
  END as cooling_degree_hours,

  -- Weather severity classification
  CASE
    WHEN w.outdoor_temp < 65 AND (65 - w.outdoor_temp) > 30 THEN 'severe_cold'
    WHEN w.outdoor_temp > 65 AND (w.outdoor_temp - 65) > 20 THEN 'severe_heat'
    WHEN w.outdoor_temp < 65 AND (65 - w.outdoor_temp) BETWEEN 15 AND 30 THEN 'moderate_cold'
    WHEN w.outdoor_temp > 65 AND (w.outdoor_temp - 65) BETWEEN 10 AND 20 THEN 'moderate_heat'
    ELSE 'mild'
  END as weather_severity,

  -- ========================================
  -- SEASONAL HVAC MODE INDICATORS
  -- ========================================

  -- Seasonal HVAC mode (combines mode + outdoor conditions)
  CASE
    WHEN s.hvac_mode IN ('heat', 'heating') AND w.outdoor_temp < 50 THEN 'winter_heating'
    WHEN s.hvac_mode IN ('cool', 'cooling') AND w.outdoor_temp > 75 THEN 'summer_cooling'
    WHEN s.hvac_mode IN ('heat', 'heating') AND w.outdoor_temp BETWEEN 50 AND 65 THEN 'spring_heating'
    WHEN s.hvac_mode IN ('cool', 'cooling') AND w.outdoor_temp BETWEEN 65 AND 75 THEN 'fall_cooling'
    WHEN s.hvac_mode = 'off' THEN 'hvac_off'
    ELSE 'shoulder_season'
  END as hvac_seasonal_mode,

  -- ========================================
  -- OCCUPANCY THERMAL LOAD
  -- ========================================

  -- Occupancy thermal load (people generate ~100W heat each)
  s.occupancy_score * ABS(w.outdoor_temp - s.current_temperature) as occupancy_thermal_load,

  -- ========================================
  -- ENHANCED TIME FEATURES (Phase 3 additions)
  -- ========================================

  -- Day of year (seasonal patterns) - cyclic encoding
  SIN(2 * ACOS(-1) * EXTRACT(DAYOFYEAR FROM s.last_changed) / 365) as day_of_year_sin,
  COS(2 * ACOS(-1) * EXTRACT(DAYOFYEAR FROM s.last_changed) / 365) as day_of_year_cos,

  -- Week of year (monthly patterns) - cyclic encoding
  SIN(2 * ACOS(-1) * EXTRACT(WEEK FROM s.last_changed) / 52) as week_of_year_sin,
  COS(2 * ACOS(-1) * EXTRACT(WEEK FROM s.last_changed) / 52) as week_of_year_cos,

  -- HVAC season indicator (heating vs cooling season)
  CASE
    WHEN EXTRACT(MONTH FROM s.last_changed) BETWEEN 11 AND 3 THEN 'heating_season'
    WHEN EXTRACT(MONTH FROM s.last_changed) BETWEEN 6 AND 8 THEN 'cooling_season'
    ELSE 'shoulder_season'
  END as hvac_season,

  -- Time of use period (for future TOU rate optimization)
  CASE
    WHEN EXTRACT(HOUR FROM s.last_changed) BETWEEN 14 AND 20 THEN 'peak'
    WHEN EXTRACT(HOUR FROM s.last_changed) BETWEEN 21 AND 6 THEN 'off_peak'
    ELSE 'mid_peak'
  END as time_of_use_period,

  -- Daily period (sleep/wake patterns for comfort optimization)
  CASE
    WHEN EXTRACT(HOUR FROM s.last_changed) BETWEEN 22 AND 6 THEN 'sleep'
    WHEN EXTRACT(HOUR FROM s.last_changed) BETWEEN 7 AND 8 THEN 'morning'
    WHEN EXTRACT(HOUR FROM s.last_changed) BETWEEN 17 AND 21 THEN 'evening'
    ELSE 'day'
  END as daily_period,

  -- ========================================
  -- COST FEATURES (using ComEd rate)
  -- ========================================

  -- Hourly HVAC cost (using $0.1667/kWh all-in rate)
  CASE
    WHEN s.power_value IS NOT NULL
    THEN (s.power_value / 1000) * 0.1667
    ELSE NULL
  END as hvac_hourly_cost_usd,

  -- Cost per degree of comfort maintained
  CASE
    WHEN s.power_value IS NOT NULL
         AND ABS(s.current_temperature - s.target_temperature) > 0.1
    THEN ((s.power_value / 1000) * 0.1667) / ABS(s.current_temperature - s.target_temperature)
    ELSE NULL
  END as cost_per_degree_comfort

FROM `ha_data.sensor_data` s

-- Join weather context (latest weather for each timestamp)
LEFT JOIN weather_context w
  ON w.weather_timestamp = (
    SELECT MAX(weather_timestamp)
    FROM weather_context
    WHERE weather_timestamp <= s.last_changed
  )

-- Join zone temperatures
LEFT JOIN zone_temps z
  ON z.minute_ts = TIMESTAMP_TRUNC(s.last_changed, MINUTE)

-- Filter to recent data for performance
WHERE DATE(s.last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

-- Partition hint for query optimization
-- PARTITION BY DATE(last_changed)
-- CLUSTER BY entity_id, domain
;

-- ============================================================================
-- VALIDATION QUERIES
-- ============================================================================

-- Check feature completeness (NULL rates)
-- SELECT
--   COUNT(*) as total_rows,
--   COUNTIF(temp_delta_outdoor_indoor IS NULL) as null_temp_delta,
--   COUNTIF(heating_degree_hours IS NULL) as null_heating_degree,
--   COUNTIF(hvac_load_weighted IS NULL) as null_hvac_load,
--   COUNTIF(temp_delta_outdoor_indoor IS NULL) / COUNT(*) * 100 as null_rate_pct
-- FROM `ha_data.sensor_data_enriched`
-- WHERE DATE(last_changed) = CURRENT_DATE();

-- Check feature distributions
-- SELECT
--   MIN(temp_delta_outdoor_indoor) as min_temp_delta,
--   MAX(temp_delta_outdoor_indoor) as max_temp_delta,
--   AVG(temp_delta_outdoor_indoor) as avg_temp_delta,
--   STDDEV(temp_delta_outdoor_indoor) as stddev_temp_delta,
--   MIN(heating_degree_hours) as min_hdd,
--   MAX(heating_degree_hours) as max_hdd,
--   AVG(heating_degree_hours) as avg_hdd
-- FROM `ha_data.sensor_data_enriched`
-- WHERE DATE(last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY);

-- Check correlation with HVAC power
-- SELECT
--   CORR(temp_delta_outdoor_indoor, power_value) as temp_delta_correlation,
--   CORR(heating_degree_hours, power_value) as heating_degree_correlation,
--   CORR(cooling_degree_hours, power_value) as cooling_degree_correlation
-- FROM `ha_data.sensor_data_enriched`
-- WHERE entity_id LIKE '%hvac%power%'
--   AND power_value IS NOT NULL
--   AND DATE(last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY);
