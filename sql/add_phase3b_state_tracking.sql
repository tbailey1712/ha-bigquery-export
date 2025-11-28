-- ============================================================================
-- PHASE 3B: Previous State Tracking & State Transitions
-- ============================================================================
-- Purpose: Add LAG/LEAD features for state change detection, transitions,
--          and temporal patterns using window functions
--
-- Phase 3B Features Added (12 features):
--   - Previous state values (LAG)
--   - Time since last change
--   - HVAC startup/shutdown detection
--   - State duration tracking
--   - Temperature change rates
--   - Occupancy transitions
--   - Door/window state tracking
--
-- Created: November 23, 2025
-- ============================================================================

CREATE OR REPLACE VIEW `ha_data.sensor_data_with_state_tracking` AS
SELECT
  e.*,

  -- ========================================
  -- PREVIOUS STATE VALUES (LAG FEATURES)
  -- ========================================

  -- Previous numeric state value
  LAG(e.state_numeric, 1) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
  ) as previous_state,

  -- Previous timestamp
  LAG(e.last_changed, 1) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
  ) as previous_timestamp,

  -- Minutes since last state change (for this entity)
  TIMESTAMP_DIFF(
    e.last_changed,
    LAG(e.last_changed, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed),
    MINUTE
  ) as minutes_since_last_change_entity,

  -- State changed indicator (value different from previous)
  CASE
    WHEN e.state_numeric != LAG(e.state_numeric, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed)
    THEN TRUE
    ELSE FALSE
  END as state_value_changed,

  -- ========================================
  -- HVAC-SPECIFIC STATE TRACKING
  -- ========================================

  -- Previous HVAC mode
  LAG(e.hvac_mode, 1) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
  ) as previous_hvac_mode,

  -- HVAC mode changed
  CASE
    WHEN e.hvac_mode IS NOT NULL
         AND e.hvac_mode != LAG(e.hvac_mode, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed)
    THEN TRUE
    ELSE FALSE
  END as hvac_mode_changed,

  -- Previous thermostat setpoint
  LAG(e.target_temperature, 1) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
  ) as previous_setpoint,

  -- Setpoint change magnitude (degrees)
  e.target_temperature - LAG(e.target_temperature, 1) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
  ) as setpoint_change_degrees,

  -- Previous fan mode
  LAG(e.fan_mode, 1) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
  ) as previous_fan_mode,

  -- ========================================
  -- HVAC STARTUP/SHUTDOWN DETECTION
  -- ========================================

  -- HVAC startup event (power went from <100W to >100W)
  CASE
    WHEN e.power_value > 100
         AND LAG(e.power_value, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) <= 100
    THEN TRUE
    WHEN e.power_value > 100
         AND LAG(e.power_value, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) IS NULL
    THEN TRUE
    ELSE FALSE
  END as hvac_startup_event,

  -- HVAC shutdown event (power went from >100W to <100W)
  CASE
    WHEN e.power_value <= 100
         AND LAG(e.power_value, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) > 100
    THEN TRUE
    ELSE FALSE
  END as hvac_shutdown_event,

  -- ========================================
  -- TEMPERATURE CHANGE RATES
  -- ========================================

  -- Temperature change rate (degrees per hour)
  CASE
    WHEN e.temperature_value IS NOT NULL
         AND LAG(e.temperature_value, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) IS NOT NULL
    THEN (e.temperature_value - LAG(e.temperature_value, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed)) /
         NULLIF(
           TIMESTAMP_DIFF(
             e.last_changed,
             LAG(e.last_changed, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed),
             MINUTE
           ) / 60.0,
           0
         )
    ELSE NULL
  END as temp_change_per_hour,

  -- Temperature acceleration (rate of change of rate of change)
  CASE
    WHEN e.temperature_value IS NOT NULL
         AND LAG(e.temperature_value, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) IS NOT NULL
         AND LAG(e.temperature_value, 2) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) IS NOT NULL
    THEN (
      (e.temperature_value - LAG(e.temperature_value, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed)) -
      (LAG(e.temperature_value, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) -
       LAG(e.temperature_value, 2) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed))
    )
    ELSE NULL
  END as temp_acceleration,

  -- ========================================
  -- OCCUPANCY STATE TRANSITIONS
  -- ========================================

  -- Previous occupancy state
  LAG(e.occupancy_score, 1) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
  ) as previous_occupancy_score,

  -- Occupancy increased (arrival event)
  CASE
    WHEN e.occupancy_score > LAG(e.occupancy_score, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed)
    THEN TRUE
    ELSE FALSE
  END as occupancy_increased,

  -- Occupancy decreased (departure event)
  CASE
    WHEN e.occupancy_score < LAG(e.occupancy_score, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed)
    THEN TRUE
    ELSE FALSE
  END as occupancy_decreased,

  -- ========================================
  -- DOOR/WINDOW STATE TRACKING
  -- ========================================

  -- Previous door/window state (for binary sensors)
  LAG(e.state, 1) OVER (
    PARTITION BY e.entity_id
    ORDER BY e.last_changed
  ) as previous_door_state,

  -- Door opened event
  CASE
    WHEN e.entity_id LIKE '%door%'
         AND e.state = 'on'
         AND LAG(e.state, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) = 'off'
    THEN TRUE
    WHEN e.entity_id LIKE '%door%'
         AND e.state = 'open'
         AND LAG(e.state, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) = 'closed'
    THEN TRUE
    ELSE FALSE
  END as door_opened_event,

  -- Door closed event
  CASE
    WHEN e.entity_id LIKE '%door%'
         AND e.state = 'off'
         AND LAG(e.state, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) = 'on'
    THEN TRUE
    WHEN e.entity_id LIKE '%door%'
         AND e.state = 'closed'
         AND LAG(e.state, 1) OVER (PARTITION BY e.entity_id ORDER BY e.last_changed) = 'open'
    THEN TRUE
    ELSE FALSE
  END as door_closed_event

FROM `ha_data.sensor_data_enriched` e

-- Only process data from enriched view (already filtered to 90 days)
;

-- ============================================================================
-- VALIDATION QUERIES
-- ============================================================================

-- Check HVAC startup/shutdown detection
-- SELECT
--   entity_id,
--   FORMAT_TIMESTAMP('%Y-%m-%d %H:%M', last_changed) as timestamp,
--   power_value,
--   previous_state as prev_power,
--   hvac_startup_event,
--   hvac_shutdown_event
-- FROM `ha_data.sensor_data_with_state_tracking`
-- WHERE DATE(last_changed) = CURRENT_DATE()
--   AND entity_id = 'sensor.hvac_whole_house_total_power'
--   AND (hvac_startup_event = TRUE OR hvac_shutdown_event = TRUE)
-- ORDER BY last_changed DESC
-- LIMIT 10;

-- Check temperature change rates
-- SELECT
--   entity_id,
--   FORMAT_TIMESTAMP('%Y-%m-%d %H:%M', last_changed) as timestamp,
--   temperature_value as current_temp,
--   previous_state as prev_temp,
--   temp_change_per_hour,
--   temp_acceleration
-- FROM `ha_data.sensor_data_with_state_tracking`
-- WHERE DATE(last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 1 DAY)
--   AND entity_id = 'sensor.openweather3_temperature'
--   AND temp_change_per_hour IS NOT NULL
-- ORDER BY ABS(temp_change_per_hour) DESC
-- LIMIT 10;

-- Check door open/close events
-- SELECT
--   entity_id,
--   FORMAT_TIMESTAMP('%Y-%m-%d %H:%M', last_changed) as timestamp,
--   state as current_state,
--   previous_door_state,
--   door_opened_event,
--   door_closed_event
-- FROM `ha_data.sensor_data_with_state_tracking`
-- WHERE DATE(last_changed) = CURRENT_DATE()
--   AND entity_id LIKE '%door%'
--   AND (door_opened_event = TRUE OR door_closed_event = TRUE)
-- ORDER BY last_changed DESC
-- LIMIT 20;

-- Check setpoint changes
-- SELECT
--   entity_id,
--   FORMAT_TIMESTAMP('%Y-%m-%d %H:%M', last_changed) as timestamp,
--   target_temperature as current_setpoint,
--   previous_setpoint,
--   setpoint_change_degrees,
--   hvac_mode,
--   hvac_mode_changed
-- FROM `ha_data.sensor_data_with_state_tracking`
-- WHERE DATE(last_changed) >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
--   AND domain = 'climate'
--   AND setpoint_change_degrees IS NOT NULL
--   AND ABS(setpoint_change_degrees) > 0
-- ORDER BY ABS(setpoint_change_degrees) DESC
-- LIMIT 10;
