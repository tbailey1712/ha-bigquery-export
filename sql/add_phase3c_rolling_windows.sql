-- ============================================================================
-- PHASE 3C: Rolling Window Features (1h, 3h, 6h, 24h)
-- ============================================================================
-- Purpose: Add rolling window aggregations for trend detection, stability
--          analysis, and temporal pattern recognition
--
-- Phase 3C Features Added (20+ features):
--   - Temperature rolling averages and std dev (1h, 3h, 6h, 24h)
--   - Power rolling averages and trends (1h, 3h, 6h, 24h)
--   - HVAC runtime ratios (% time on)
--   - Temperature stability metrics
--   - Power consumption trends (increasing/decreasing)
--   - Outdoor temperature momentum
--
-- Created: November 23, 2025
-- ============================================================================

CREATE OR REPLACE VIEW `ha_data.sensor_data_with_rolling_windows` AS
SELECT
  e.*,

  -- ========================================
  -- OUTDOOR TEMPERATURE ROLLING AVERAGES
  -- ========================================

  -- 1-hour rolling average outdoor temp
  AVG(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) as outdoor_temp_1h_avg,

  -- 3-hour rolling average outdoor temp
  AVG(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as outdoor_temp_3h_avg,

  -- 6-hour rolling average outdoor temp
  AVG(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 6 HOUR PRECEDING AND CURRENT ROW
  ) as outdoor_temp_6h_avg,

  -- 24-hour rolling average outdoor temp
  AVG(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) as outdoor_temp_24h_avg,

  -- ========================================
  -- TEMPERATURE STABILITY (STD DEV)
  -- ========================================

  -- 1-hour temperature stability (lower = more stable)
  STDDEV(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) as outdoor_temp_1h_std,

  -- 3-hour temperature stability
  STDDEV(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as outdoor_temp_3h_std,

  -- 24-hour temperature stability
  STDDEV(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) as outdoor_temp_24h_std,

  -- ========================================
  -- TEMPERATURE MOMENTUM (TREND)
  -- ========================================

  -- Temperature trend: current vs 1h avg (positive = warming)
  e.outdoor_temp - AVG(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) as temp_trend_1h,

  -- Temperature trend: current vs 3h avg
  e.outdoor_temp - AVG(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as temp_trend_3h,

  -- Temperature trend: 1h avg vs 24h avg (sustained trend)
  AVG(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) - AVG(e.outdoor_temp) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) as temp_trend_1h_vs_24h,

  -- ========================================
  -- POWER ROLLING AVERAGES (FOR POWER SENSORS)
  -- ========================================

  -- 1-hour rolling average power
  AVG(e.power_value) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) as power_1h_avg,

  -- 3-hour rolling average power
  AVG(e.power_value) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as power_3h_avg,

  -- 6-hour rolling average power
  AVG(e.power_value) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 6 HOUR PRECEDING AND CURRENT ROW
  ) as power_6h_avg,

  -- 24-hour rolling average power
  AVG(e.power_value) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) as power_24h_avg,

  -- ========================================
  -- POWER TRENDS AND PATTERNS
  -- ========================================

  -- Power trend: current vs 1h avg (positive = increasing load)
  e.power_value - AVG(e.power_value) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) as power_trend_1h,

  -- Power trend: current vs 3h avg
  e.power_value - AVG(e.power_value) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as power_trend_3h,

  -- Power variability (std dev over 3h)
  STDDEV(e.power_value) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as power_3h_std,

  -- ========================================
  -- HVAC RUNTIME RATIOS
  -- ========================================

  -- 1-hour HVAC runtime ratio (% time power > 100W)
  COUNTIF(e.power_value > 100) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) / NULLIF(COUNT(*) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ), 0) as hvac_runtime_ratio_1h,

  -- 3-hour HVAC runtime ratio
  COUNTIF(e.power_value > 100) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) / NULLIF(COUNT(*) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ), 0) as hvac_runtime_ratio_3h,

  -- 6-hour HVAC runtime ratio
  COUNTIF(e.power_value > 100) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 6 HOUR PRECEDING AND CURRENT ROW
  ) / NULLIF(COUNT(*) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 6 HOUR PRECEDING AND CURRENT ROW
  ), 0) as hvac_runtime_ratio_6h,

  -- 24-hour HVAC runtime ratio
  COUNTIF(e.power_value > 100) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) / NULLIF(COUNT(*) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ), 0) as hvac_runtime_ratio_24h,

  -- ========================================
  -- HVAC CYCLE FREQUENCY (STARTUPS)
  -- ========================================

  -- Count of HVAC startups in last 1 hour
  COUNTIF(e.hvac_startup_event = TRUE) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) as hvac_startups_1h,

  -- Count of HVAC startups in last 3 hours
  COUNTIF(e.hvac_startup_event = TRUE) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as hvac_startups_3h,

  -- Count of HVAC startups in last 6 hours
  COUNTIF(e.hvac_startup_event = TRUE) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 6 HOUR PRECEDING AND CURRENT ROW
  ) as hvac_startups_6h,

  -- Count of HVAC startups in last 24 hours
  COUNTIF(e.hvac_startup_event = TRUE) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) as hvac_startups_24h,

  -- ========================================
  -- HEATING/COOLING DEGREE HOUR ACCUMULATION
  -- ========================================

  -- Sum of heating degree hours over 24h (cumulative heating demand)
  SUM(e.heating_degree_hours) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) as heating_degree_hours_24h_sum,

  -- Sum of cooling degree hours over 24h (cumulative cooling demand)
  SUM(e.cooling_degree_hours) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) as cooling_degree_hours_24h_sum,

  -- ========================================
  -- INDOOR COMFORT ROLLING AVERAGES
  -- ========================================

  -- 1-hour average indoor temperature (for climate entities)
  AVG(e.current_temperature) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) as indoor_temp_1h_avg,

  -- 3-hour average indoor temperature
  AVG(e.current_temperature) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as indoor_temp_3h_avg,

  -- Indoor temperature stability (3h std dev)
  STDDEV(e.current_temperature) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as indoor_temp_3h_std,

  -- ========================================
  -- OCCUPANCY ROLLING PATTERNS
  -- ========================================

  -- 1-hour average occupancy score
  AVG(e.occupancy_score) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
  ) as occupancy_1h_avg,

  -- 3-hour average occupancy score
  AVG(e.occupancy_score) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 3 HOUR PRECEDING AND CURRENT ROW
  ) as occupancy_3h_avg,

  -- 24-hour average occupancy score (baseline)
  AVG(e.occupancy_score) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
    RANGE BETWEEN INTERVAL 24 HOUR PRECEDING AND CURRENT ROW
  ) as occupancy_24h_avg

FROM `ha_data.sensor_data_with_state_tracking` e

-- Only process data from state tracking view (already filtered to 90 days)
;

-- ============================================================================
-- VALIDATION QUERIES
-- ============================================================================

-- Check rolling averages for HVAC power sensor
-- SELECT
--   entity_id,
--   FORMAT_TIMESTAMP('%Y-%m-%d %H:%M', last_changed) as timestamp,
--   power_value as current_power,
--   ROUND(power_1h_avg, 1) as power_1h_avg,
--   ROUND(power_3h_avg, 1) as power_3h_avg,
--   ROUND(power_24h_avg, 1) as power_24h_avg,
--   ROUND(hvac_runtime_ratio_1h * 100, 1) as runtime_pct_1h,
--   hvac_startups_6h
-- FROM `ha_data.sensor_data_with_rolling_windows`
-- WHERE entity_id = 'sensor.hvac_whole_house_total_power'
--   AND DATE(last_changed) = CURRENT_DATE()
-- ORDER BY last_changed DESC
-- LIMIT 20;

-- Check temperature rolling averages and trends
-- SELECT
--   entity_id,
--   FORMAT_TIMESTAMP('%Y-%m-%d %H:%M', last_changed) as timestamp,
--   ROUND(outdoor_temp, 1) as current_temp,
--   ROUND(outdoor_temp_1h_avg, 1) as temp_1h_avg,
--   ROUND(outdoor_temp_3h_avg, 1) as temp_3h_avg,
--   ROUND(outdoor_temp_24h_avg, 1) as temp_24h_avg,
--   ROUND(temp_trend_1h, 2) as trend_1h,
--   ROUND(outdoor_temp_1h_std, 2) as stability_1h
-- FROM `ha_data.sensor_data_with_rolling_windows`
-- WHERE entity_id LIKE '%hvac%power%'
--   AND DATE(last_changed) = CURRENT_DATE()
--   AND outdoor_temp IS NOT NULL
-- ORDER BY last_changed DESC
-- LIMIT 20;

-- Check HVAC cycle frequency patterns
-- SELECT
--   entity_id,
--   DATE(last_changed) as date,
--   MAX(hvac_startups_1h) as max_startups_1h,
--   MAX(hvac_startups_6h) as max_startups_6h,
--   MAX(hvac_startups_24h) as total_startups_day,
--   ROUND(AVG(hvac_runtime_ratio_24h) * 100, 1) as avg_runtime_pct
-- FROM `ha_data.sensor_data_with_rolling_windows`
-- WHERE entity_id = 'sensor.hvac_whole_house_total_power'
--   AND DATE(last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
-- GROUP BY entity_id, date
-- ORDER BY date DESC;

-- Check degree hour accumulation
-- SELECT
--   FORMAT_TIMESTAMP('%Y-%m-%d %H:00', last_changed) as hour,
--   ROUND(AVG(heating_degree_hours), 1) as current_hdd,
--   ROUND(AVG(heating_degree_hours_24h_sum), 1) as hdd_24h_total,
--   ROUND(AVG(cooling_degree_hours), 1) as current_cdd,
--   ROUND(AVG(cooling_degree_hours_24h_sum), 1) as cdd_24h_total
-- FROM `ha_data.sensor_data_with_rolling_windows`
-- WHERE entity_id LIKE '%hvac%power%'
--   AND DATE(last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 3 DAY)
-- GROUP BY hour
-- ORDER BY hour DESC
-- LIMIT 24;
