-- ============================================================================
-- HVAC POWER ANALYSIS - Monthly Re-runnable Query
-- ============================================================================
-- Purpose: Analyze HVAC power consumption using Eagle3 before/after methodology
-- Schedule: Run monthly to capture new temperature ranges as seasons change
-- Output: Power consumption by temperature range and HVAC mode
--
-- Usage in BigQuery:
--   1. Update @analysis_start_date to capture desired time period
--   2. Run full query to get statistical summary
--   3. Run detail query to see individual transitions
--   4. Update hvac_power_estimates_vX.yaml with new findings
-- ============================================================================

-- ============================================================================
-- CONFIGURATION
-- ============================================================================
-- Adjust these dates based on analysis period
DECLARE analysis_start_date DATE DEFAULT '2025-09-01';
DECLARE analysis_end_date DATE DEFAULT CURRENT_DATE();

-- Temperature range buckets (adjust as needed)
-- For heating season: focus on 20-60°F
-- For cooling season: focus on 60-100°F

-- ============================================================================
-- STATISTICAL SUMMARY BY TEMPERATURE RANGE
-- ============================================================================
WITH hvac_transitions AS (
  SELECT
    last_updated as transition_time,
    state as new_state,
    LAG(state) OVER (PARTITION BY entity_id ORDER BY last_updated) as prev_state,
    entity_id,
    TIMESTAMP_ADD(last_updated, INTERVAL -10 MINUTE) as power_before_start,
    TIMESTAMP_ADD(last_updated, INTERVAL -5 MINUTE) as power_before_end,
    TIMESTAMP_ADD(last_updated, INTERVAL 5 MINUTE) as power_after_start,
    TIMESTAMP_ADD(last_updated, INTERVAL 10 MINUTE) as power_after_end
  FROM `home-assistant-e8d2b.ha_data.sensor_data`
  WHERE entity_id IN ('sensor.upstairs_hvac_action', 'sensor.kitchen_hvac_action')
    AND DATE(last_updated) BETWEEN analysis_start_date AND analysis_end_date
),
heating_starts AS (
  -- For cooling mode, change to: WHERE prev_state IN ('idle', 'fan') AND new_state = 'cooling'
  SELECT * FROM hvac_transitions
  WHERE prev_state IN ('idle', 'fan') AND new_state = 'heating'
),
eagle_power_before AS (
  SELECT
    hs.entity_id,
    hs.transition_time,
    AVG(CAST(eagle.state AS FLOAT64) * 1000) as avg_eagle_before_w
  FROM heating_starts hs
  JOIN `home-assistant-e8d2b.ha_data.sensor_data` eagle
    ON eagle.entity_id = 'sensor.eagle3_meter_power_demand_kwh'
    AND eagle.last_updated BETWEEN hs.power_before_start AND hs.power_before_end
  GROUP BY hs.entity_id, hs.transition_time
),
eagle_power_after AS (
  SELECT
    hs.entity_id,
    hs.transition_time,
    AVG(CAST(eagle.state AS FLOAT64) * 1000) as avg_eagle_after_w
  FROM heating_starts hs
  JOIN `home-assistant-e8d2b.ha_data.sensor_data` eagle
    ON eagle.entity_id = 'sensor.eagle3_meter_power_demand_kwh'
    AND eagle.last_updated BETWEEN hs.power_after_start AND hs.power_after_end
  GROUP BY hs.entity_id, hs.transition_time
),
shelly_power_after AS (
  SELECT
    hs.entity_id,
    hs.transition_time,
    AVG(CAST(shelly.state AS FLOAT64)) as avg_shelly_after_w
  FROM heating_starts hs
  JOIN `home-assistant-e8d2b.ha_data.sensor_data` shelly
    ON (
      (hs.entity_id = 'sensor.upstairs_hvac_action' AND shelly.entity_id = 'sensor.shelly_attic_hvac_powercalc_power')
      OR (hs.entity_id = 'sensor.kitchen_hvac_action' AND shelly.entity_id = 'sensor.furnace_basement_power')
    )
    AND shelly.last_updated BETWEEN hs.power_after_start AND hs.power_after_end
  GROUP BY hs.entity_id, hs.transition_time
),
outdoor_temp AS (
  SELECT
    hs.entity_id,
    hs.transition_time,
    AVG(CAST(temp.state AS FLOAT64)) as outdoor_temp_f
  FROM heating_starts hs
  JOIN `home-assistant-e8d2b.ha_data.sensor_data` temp
    ON (
      (hs.entity_id = 'sensor.upstairs_hvac_action' AND temp.entity_id = 'sensor.thermostat_upstairs_outdoor_temperature')
      OR (hs.entity_id = 'sensor.kitchen_hvac_action' AND temp.entity_id = 'sensor.thermostat_kitchen_outdoor_temperature')
    )
    AND temp.last_updated BETWEEN TIMESTAMP_ADD(hs.transition_time, INTERVAL -10 MINUTE) AND TIMESTAMP_ADD(hs.transition_time, INTERVAL 10 MINUTE)
  GROUP BY hs.entity_id, hs.transition_time
),
power_analysis AS (
  SELECT
    hs.entity_id,
    hs.transition_time,
    ot.outdoor_temp_f,
    (epa.avg_eagle_after_w - epb.avg_eagle_before_w) as eagle_delta_w,
    spa.avg_shelly_after_w as shelly_indoor_w,
    (epa.avg_eagle_after_w - epb.avg_eagle_before_w - spa.avg_shelly_after_w) as outdoor_hp_w,
    CASE
      -- For heating mode
      WHEN (epa.avg_eagle_after_w - epb.avg_eagle_before_w) < 600 THEN 'GAS'
      ELSE 'HEAT_PUMP'
      -- For cooling mode, adjust threshold or remove (all cooling should be heat pump)
    END as heating_mode,
    CASE
      -- HEATING SEASON temperature buckets (adjust for your climate)
      WHEN ot.outdoor_temp_f < 20 THEN '<20°F'
      WHEN ot.outdoor_temp_f < 25 THEN '20-25°F'
      WHEN ot.outdoor_temp_f < 30 THEN '25-30°F'
      WHEN ot.outdoor_temp_f < 35 THEN '30-35°F'
      WHEN ot.outdoor_temp_f < 40 THEN '35-40°F'
      WHEN ot.outdoor_temp_f < 45 THEN '40-45°F'
      WHEN ot.outdoor_temp_f < 50 THEN '45-50°F'
      WHEN ot.outdoor_temp_f < 55 THEN '50-55°F'
      WHEN ot.outdoor_temp_f < 60 THEN '55-60°F'
      ELSE '60°F+'

      -- COOLING SEASON temperature buckets (uncomment for summer analysis)
      -- WHEN ot.outdoor_temp_f < 65 THEN '<65°F'
      -- WHEN ot.outdoor_temp_f < 70 THEN '65-70°F'
      -- WHEN ot.outdoor_temp_f < 75 THEN '70-75°F'
      -- WHEN ot.outdoor_temp_f < 80 THEN '75-80°F'
      -- WHEN ot.outdoor_temp_f < 85 THEN '80-85°F'
      -- WHEN ot.outdoor_temp_f < 90 THEN '85-90°F'
      -- WHEN ot.outdoor_temp_f < 95 THEN '90-95°F'
      -- WHEN ot.outdoor_temp_f < 100 THEN '95-100°F'
      -- ELSE '100°F+'
    END as temp_range
  FROM heating_starts hs
  JOIN eagle_power_before epb ON hs.entity_id = epb.entity_id AND hs.transition_time = epb.transition_time
  JOIN eagle_power_after epa ON hs.entity_id = epa.entity_id AND hs.transition_time = epa.transition_time
  LEFT JOIN shelly_power_after spa ON hs.entity_id = spa.entity_id AND hs.transition_time = spa.transition_time
  JOIN outdoor_temp ot ON hs.entity_id = ot.entity_id AND hs.transition_time = ot.transition_time
  WHERE (epa.avg_eagle_after_w - epb.avg_eagle_before_w) BETWEEN 50 AND 8000  -- Increased max for cooling mode
    AND epb.avg_eagle_before_w > 0
    AND epa.avg_eagle_after_w > 0
    AND ot.outdoor_temp_f IS NOT NULL
    AND spa.avg_shelly_after_w IS NOT NULL
)
SELECT
  entity_id,
  heating_mode,
  temp_range,
  COUNT(*) as sample_count,
  ROUND(MIN(outdoor_hp_w), 0) as min_outdoor_hp_w,
  ROUND(APPROX_QUANTILES(outdoor_hp_w, 100)[OFFSET(25)], 0) as p25_outdoor_hp_w,
  ROUND(APPROX_QUANTILES(outdoor_hp_w, 100)[OFFSET(50)], 0) as median_outdoor_hp_w,
  ROUND(APPROX_QUANTILES(outdoor_hp_w, 100)[OFFSET(75)], 0) as p75_outdoor_hp_w,
  ROUND(MAX(outdoor_hp_w), 0) as max_outdoor_hp_w,
  ROUND(AVG(outdoor_hp_w), 0) as avg_outdoor_hp_w,
  ROUND(AVG(shelly_indoor_w), 0) as avg_indoor_w,
  ROUND(AVG(eagle_delta_w), 0) as avg_total_delta_w,
  ROUND(MIN(outdoor_temp_f), 1) as min_temp_f,
  ROUND(MAX(outdoor_temp_f), 1) as max_temp_f
FROM power_analysis
GROUP BY entity_id, heating_mode, temp_range
ORDER BY
  entity_id,
  heating_mode,
  CASE temp_range
    -- Heating season order
    WHEN '<20°F' THEN 1
    WHEN '20-25°F' THEN 2
    WHEN '25-30°F' THEN 3
    WHEN '30-35°F' THEN 4
    WHEN '35-40°F' THEN 5
    WHEN '40-45°F' THEN 6
    WHEN '45-50°F' THEN 7
    WHEN '50-55°F' THEN 8
    WHEN '55-60°F' THEN 9
    WHEN '60°F+' THEN 10
    -- Cooling season order (uncomment if using cooling buckets)
    -- WHEN '<65°F' THEN 1
    -- WHEN '65-70°F' THEN 2
    -- WHEN '70-75°F' THEN 3
    -- WHEN '75-80°F' THEN 4
    -- WHEN '80-85°F' THEN 5
    -- WHEN '85-90°F' THEN 6
    -- WHEN '90-95°F' THEN 7
    -- WHEN '95-100°F' THEN 8
    -- WHEN '100°F+' THEN 9
    ELSE 99
  END;

-- ============================================================================
-- DETAILED TRANSITIONS (for validation and troubleshooting)
-- ============================================================================
-- Uncomment and run this query to see individual transitions
--
-- WITH hvac_transitions AS (
--   ... (same CTEs as above) ...
-- )
-- SELECT
--   hs.entity_id,
--   DATE(hs.transition_time) as date,
--   FORMAT_TIMESTAMP('%H:%M', hs.transition_time) as time,
--   ROUND(ot.outdoor_temp_f, 1) as outdoor_temp_f,
--   ROUND(epb.avg_eagle_before_w, 0) as eagle_before_w,
--   ROUND(epa.avg_eagle_after_w, 0) as eagle_after_w,
--   ROUND(epa.avg_eagle_after_w - epb.avg_eagle_before_w, 0) as eagle_delta_w,
--   ROUND(spa.avg_shelly_after_w, 0) as shelly_indoor_w,
--   ROUND((epa.avg_eagle_after_w - epb.avg_eagle_before_w) - spa.avg_shelly_after_w, 0) as outdoor_hp_estimate_w,
--   CASE
--     WHEN (epa.avg_eagle_after_w - epb.avg_eagle_before_w) < 600 THEN 'GAS'
--     ELSE 'HEAT_PUMP'
--   END as heating_mode
-- FROM heating_starts hs
-- JOIN eagle_power_before epb ON hs.entity_id = epb.entity_id AND hs.transition_time = epb.transition_time
-- JOIN eagle_power_after epa ON hs.entity_id = epa.entity_id AND hs.transition_time = epa.transition_time
-- LEFT JOIN shelly_power_after spa ON hs.entity_id = spa.entity_id AND hs.transition_time = spa.transition_time
-- JOIN outdoor_temp ot ON hs.entity_id = ot.entity_id AND hs.transition_time = ot.transition_time
-- WHERE (epa.avg_eagle_after_w - epb.avg_eagle_before_w) BETWEEN 50 AND 8000
--   AND epb.avg_eagle_before_w > 0
--   AND epa.avg_eagle_after_w > 0
-- ORDER BY ot.outdoor_temp_f, hs.entity_id, hs.transition_time;

-- ============================================================================
-- INTERPRETATION GUIDE
-- ============================================================================
--
-- Column Definitions:
-- - entity_id: Which HVAC zone (kitchen or upstairs)
-- - heating_mode: GAS (forced air) or HEAT_PUMP
-- - temp_range: Outdoor temperature bucket
-- - sample_count: Number of transitions analyzed (more is better, aim for 5+)
-- - median_outdoor_hp_w: MEDIAN outdoor heat pump power (use this for estimates)
-- - avg_outdoor_hp_w: AVERAGE outdoor heat pump power
-- - avg_indoor_w: AVERAGE indoor system power (Shelly measured)
-- - avg_total_delta_w: AVERAGE total HVAC load (should = indoor + outdoor)
-- - min_temp_f / max_temp_f: Actual temperature range in bucket
--
-- What to look for:
-- 1. Gas switchover temperature: Where heating_mode changes from HEAT_PUMP to GAS
-- 2. Power vs temperature trend: Heat pumps draw more power in cold weather
-- 3. Low sample counts (<5): Not enough data, wait for more transitions
-- 4. Outliers: Very high/low values may indicate measurement errors or other appliances
--
-- Updating estimates:
-- 1. Use MEDIAN values (more robust to outliers than average)
-- 2. Require at least 5 samples per temperature bucket for confidence
-- 3. Interpolate missing buckets using adjacent ranges
-- 4. Document sample counts in sensor attributes
--
-- Example output interpretation:
--   kitchen | HEAT_PUMP | 40-45°F | 10 samples | median=2200W | avg_indoor=540W
--   This means: At 40-45°F, outdoor heat pump draws ~2200W, indoor system ~540W
--   Update yaml: {% elif outdoor_temp < 45 %}2200{% endif %}
--
-- ============================================================================
