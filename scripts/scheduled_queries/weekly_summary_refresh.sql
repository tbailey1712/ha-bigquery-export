-- ============================================================================
-- SCHEDULED QUERY: Weekly Home Summary Refresh
-- ============================================================================
-- Schedule: Every Monday at 6:00 AM Pacific Time
-- Purpose: Aggregate the previous week's data into weekly_home_summary table
-- Runtime: ~30-60 seconds
-- Cost: ~$0.01 per run
--
-- Setup Instructions:
-- 1. Go to BigQuery Console: https://console.cloud.google.com/bigquery
-- 2. Click "Scheduled queries" in left navigation
-- 3. Click "CREATE SCHEDULED QUERY"
-- 4. Paste this SQL
-- 5. Set schedule: "every monday 06:00"
-- 6. Set destination: Append to table (handles MERGE internally)
-- 7. Save with name: "Weekly Home Summary Refresh"
-- ============================================================================

-- Delete last week's data if exists (to allow re-runs)
DELETE FROM `home-assistant-e8d2b.ha_data.weekly_home_summary`
WHERE week_start_date = DATE_TRUNC(DATE_SUB(CURRENT_DATE(), INTERVAL 1 WEEK), WEEK(MONDAY));

-- Insert fresh aggregation for last week
INSERT INTO `home-assistant-e8d2b.ha_data.weekly_home_summary`
(
  week_start_date, week_end_date, week_number, year,
  total_energy_kwh, total_cost_usd, avg_daily_energy_kwh, max_daily_energy_kwh, min_daily_energy_kwh,
  hvac_total_energy_kwh, hvac_total_cost_usd, hvac_basement_energy_kwh, hvac_attic_energy_kwh,
  hvac_runtime_hours, avg_outdoor_temp_f, min_outdoor_temp_f, max_outdoor_temp_f,
  avg_indoor_temp_f, avg_indoor_humidity_pct, avg_co2_ppm, max_co2_ppm,
  lights_total_cost_usd, server_rack_cost_usd, bathroom_floor_cost_usd, refrigerator_cost_usd,
  water_heater_cost_usd, office_heater_cost_usd, grow_tent_cost_usd,
  coffee_system_cost_usd, laundry_cost_usd, dishwasher_cost_usd,
  business_days_count, weekend_days_count, holiday_days_count,
  total_sensor_readings,
  energy_change_pct  -- Week-over-week trend
)

WITH
-- Previous week date range
week_range AS (
  SELECT
    DATE_TRUNC(DATE_SUB(CURRENT_DATE(), INTERVAL 1 WEEK), WEEK(MONDAY)) as week_start,
    DATE_SUB(DATE_TRUNC(CURRENT_DATE(), WEEK(MONDAY)), INTERVAL 1 DAY) as week_end
),

-- Previous week's data for comparison
previous_week AS (
  SELECT
    total_energy_kwh as prev_energy
  FROM `home-assistant-e8d2b.ha_data.weekly_home_summary`
  WHERE week_start_date = DATE_TRUNC(DATE_SUB(CURRENT_DATE(), INTERVAL 2 WEEK), WEEK(MONDAY))
),

-- Daily totals
daily_totals AS (
  SELECT
    DATE(last_changed) as date,
    SUM(CASE WHEN energy_value > 0 THEN energy_value END) / 1000 as daily_energy_kwh,
    AVG(outdoor_temp) as avg_outdoor_temp,
    MIN(outdoor_temp) as min_outdoor_temp,
    MAX(outdoor_temp) as max_outdoor_temp,
    AVG(current_temperature) as avg_indoor_temp,
    AVG(humidity_value) as avg_humidity,
    AVG(CASE WHEN entity_id LIKE '%co2%' AND entity_id NOT LIKE '%rate%' AND state_numeric IS NOT NULL
          THEN state_numeric END) as avg_co2,
    MAX(CASE WHEN entity_id LIKE '%co2%' AND entity_id NOT LIKE '%rate%' AND state_numeric IS NOT NULL
          THEN state_numeric END) as max_co2,
    COUNT(*) as reading_count
  FROM `home-assistant-e8d2b.ha_data.sensor_data_enriched`
  WHERE DATE(last_changed) BETWEEN
    (SELECT week_start FROM week_range) AND
    (SELECT week_end FROM week_range)
  GROUP BY date
),

-- Device costs
device_costs_weekly AS (
  SELECT
    SUM(CASE WHEN device_name LIKE '%HVAC%' THEN total_cost_usd END) as hvac_total_cost,
    SUM(CASE WHEN device_name = 'HVAC Basement' THEN total_energy_kwh END) as hvac_basement_energy,
    SUM(CASE WHEN device_name = 'HVAC Attic' THEN total_energy_kwh END) as hvac_attic_energy,
    SUM(CASE WHEN device_name LIKE '%HVAC%' THEN total_runtime_hours END) as hvac_runtime,
    SUM(CASE WHEN device_name = 'Lights (All)' THEN total_cost_usd END) as lights_cost,
    SUM(CASE WHEN device_name LIKE '%Server%' THEN total_cost_usd END) as server_cost,
    SUM(CASE WHEN device_name LIKE '%Bathroom%' THEN total_cost_usd END) as bathroom_cost,
    SUM(CASE WHEN device_name LIKE '%Refrigerator%' THEN total_cost_usd END) as fridge_cost,
    SUM(CASE WHEN device_name LIKE '%Water Heater%' THEN total_cost_usd END) as water_heater_cost,
    SUM(CASE WHEN device_name LIKE '%Office%Heater%' THEN total_cost_usd END) as office_heater_cost,
    SUM(CASE WHEN device_name LIKE '%Grow%' THEN total_cost_usd END) as grow_tent_cost,
    SUM(CASE WHEN device_name LIKE '%Coffee%' THEN total_cost_usd END) as coffee_cost,
    SUM(CASE WHEN device_name IN ('Washer', 'Dryer') THEN total_cost_usd END) as laundry_cost,
    SUM(CASE WHEN device_name = 'Dishwasher' THEN total_cost_usd END) as dishwasher_cost
  FROM `home-assistant-e8d2b.ha_data.daily_device_costs_summary`
  WHERE date BETWEEN
    (SELECT week_start FROM week_range) AND
    (SELECT week_end FROM week_range)
),

-- Holidays
holidays AS (
  SELECT holiday_date FROM (
    SELECT DATE('2025-01-01') as holiday_date UNION ALL
    SELECT DATE('2025-01-20') UNION ALL SELECT DATE('2025-02-17') UNION ALL
    SELECT DATE('2025-05-26') UNION ALL SELECT DATE('2025-07-04') UNION ALL
    SELECT DATE('2025-09-01') UNION ALL SELECT DATE('2025-10-13') UNION ALL
    SELECT DATE('2025-11-11') UNION ALL SELECT DATE('2025-11-27') UNION ALL
    SELECT DATE('2025-12-25')
  )
)

-- Final aggregation
SELECT
  (SELECT week_start FROM week_range) as week_start_date,
  (SELECT week_end FROM week_range) as week_end_date,
  EXTRACT(WEEK FROM (SELECT week_start FROM week_range)) as week_number,
  EXTRACT(YEAR FROM (SELECT week_start FROM week_range)) as year,

  -- Energy metrics
  ROUND(SUM(dt.daily_energy_kwh), 2) as total_energy_kwh,
  ROUND(SUM(dt.daily_energy_kwh) * 0.1667, 2) as total_cost_usd,
  ROUND(AVG(dt.daily_energy_kwh), 2) as avg_daily_energy_kwh,
  ROUND(MAX(dt.daily_energy_kwh), 2) as max_daily_energy_kwh,
  ROUND(MIN(dt.daily_energy_kwh), 2) as min_daily_energy_kwh,

  -- HVAC metrics
  ROUND(COALESCE(dcw.hvac_basement_energy, 0) + COALESCE(dcw.hvac_attic_energy, 0), 2) as hvac_total_energy_kwh,
  ROUND(dcw.hvac_total_cost, 2) as hvac_total_cost_usd,
  ROUND(dcw.hvac_basement_energy, 2) as hvac_basement_energy_kwh,
  ROUND(dcw.hvac_attic_energy, 2) as hvac_attic_energy_kwh,
  ROUND(dcw.hvac_runtime, 1) as hvac_runtime_hours,

  -- Weather metrics
  ROUND(AVG(dt.avg_outdoor_temp), 1) as avg_outdoor_temp_f,
  ROUND(MIN(dt.min_outdoor_temp), 1) as min_outdoor_temp_f,
  ROUND(MAX(dt.max_outdoor_temp), 1) as max_outdoor_temp_f,

  -- Indoor climate
  ROUND(AVG(dt.avg_indoor_temp), 1) as avg_indoor_temp_f,
  ROUND(AVG(dt.avg_humidity), 1) as avg_indoor_humidity_pct,
  ROUND(AVG(dt.avg_co2), 0) as avg_co2_ppm,
  ROUND(MAX(dt.max_co2), 0) as max_co2_ppm,

  -- Device costs
  ROUND(dcw.lights_cost, 2) as lights_total_cost_usd,
  ROUND(dcw.server_cost, 2) as server_rack_cost_usd,
  ROUND(dcw.bathroom_cost, 2) as bathroom_floor_cost_usd,
  ROUND(dcw.fridge_cost, 2) as refrigerator_cost_usd,
  ROUND(dcw.water_heater_cost, 2) as water_heater_cost_usd,
  ROUND(dcw.office_heater_cost, 2) as office_heater_cost_usd,
  ROUND(dcw.grow_tent_cost, 2) as grow_tent_cost_usd,
  ROUND(dcw.coffee_cost, 2) as coffee_system_cost_usd,
  ROUND(dcw.laundry_cost, 2) as laundry_cost_usd,
  ROUND(dcw.dishwasher_cost, 2) as dishwasher_cost_usd,

  -- Day type counts
  COUNTIF(EXTRACT(DAYOFWEEK FROM dt.date) NOT IN (1, 7) AND dt.date NOT IN (SELECT holiday_date FROM holidays)) as business_days_count,
  COUNTIF(EXTRACT(DAYOFWEEK FROM dt.date) IN (1, 7)) as weekend_days_count,
  COUNTIF(dt.date IN (SELECT holiday_date FROM holidays)) as holiday_days_count,

  -- Data quality
  SUM(dt.reading_count) as total_sensor_readings,

  -- Week-over-week change
  ROUND(
    CASE WHEN pw.prev_energy > 0
      THEN ((SUM(dt.daily_energy_kwh) - pw.prev_energy) / pw.prev_energy) * 100
      ELSE NULL
    END,
  1) as energy_change_pct

FROM daily_totals dt
CROSS JOIN device_costs_weekly dcw
CROSS JOIN previous_week pw
GROUP BY dcw.hvac_total_cost, dcw.hvac_basement_energy, dcw.hvac_attic_energy, dcw.hvac_runtime,
  dcw.lights_cost, dcw.server_cost, dcw.bathroom_cost, dcw.fridge_cost, dcw.water_heater_cost,
  dcw.office_heater_cost, dcw.grow_tent_cost, dcw.coffee_cost, dcw.laundry_cost, dcw.dishwasher_cost,
  pw.prev_energy;
