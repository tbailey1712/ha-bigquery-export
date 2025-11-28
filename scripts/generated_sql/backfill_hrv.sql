-- Garmin HRV Data Backfill
-- Generated: 2025-11-10T15:48:41.039587
-- Total records: 112
-- Source: Garmin CSV exports

-- BACKUP ALREADY CREATED: sensor_data_hrv_backup_20251110


INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '9d105b5c-12fb-45dd-85ba-57a2bb7434d4', TIMESTAMP('2025-09-15T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 47, "baseline_max_ms": 56, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-15T06:00:00+00:00'),
  NULL, NULL, NULL,
  '3cea080c-dad5-4bc2-a0c1-be2b43490ec0', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 9, 'autumn', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.036936+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '535f63e4-2f3b-49d9-b2bc-4e403281d8f3', TIMESTAMP('2025-09-14T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '47', '{"overnight_hrv_ms": 47, "baseline_min_ms": 47, "baseline_max_ms": 56, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-14T06:00:00+00:00'),
  NULL, NULL, NULL,
  'a5e5c4b2-8aea-448e-9fa0-a1bbee03da48', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 9, 'autumn', TRUE,
  47, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037126+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'bef57892-c5b6-454e-9c5c-9b90db3a11e2', TIMESTAMP('2025-09-13T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '47', '{"overnight_hrv_ms": 47, "baseline_min_ms": 47, "baseline_max_ms": 56, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-13T06:00:00+00:00'),
  NULL, NULL, NULL,
  '343862bf-e3d0-4afd-bc98-a8d5b7288a1d', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 9, 'autumn', TRUE,
  47, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037156+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'c66bba91-c82a-4fd7-b51e-afdd9b61cbb5', TIMESTAMP('2025-09-12T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '46', '{"overnight_hrv_ms": 46, "baseline_min_ms": 47, "baseline_max_ms": 56, "seven_day_avg_ms": 43, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-12T06:00:00+00:00'),
  NULL, NULL, NULL,
  '2fa757b8-967b-4683-91f0-6836cfa012b9', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 9, 'autumn', TRUE,
  46, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037180+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '7981b452-5724-48e3-aeb2-bebd01c7afc7', TIMESTAMP('2025-09-11T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '36', '{"overnight_hrv_ms": 36, "baseline_min_ms": 47, "baseline_max_ms": 56, "seven_day_avg_ms": 43, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-11T06:00:00+00:00'),
  NULL, NULL, NULL,
  '232d80a9-7e51-43da-afea-9073f3a1a95c', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 9, 'autumn', TRUE,
  36, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037199+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '8c53fa64-28f6-425f-8d7a-c2d03e039219', TIMESTAMP('2025-09-10T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 45, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-10T06:00:00+00:00'),
  NULL, NULL, NULL,
  'd7f063be-ba88-48b5-8d3f-2e584d6f3c8d', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 9, 'autumn', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037220+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '71618346-cea7-4188-bb5c-f0c291b6e0c8', TIMESTAMP('2025-09-09T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '47', '{"overnight_hrv_ms": 47, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 45, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-09T06:00:00+00:00'),
  NULL, NULL, NULL,
  'f2bbfe99-5219-4136-b0eb-5163eaa28238', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 9, 'autumn', TRUE,
  47, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037239+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '5398c222-88a1-4c67-b71d-ff5ef26210d9', TIMESTAMP('2025-09-08T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 46, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-08T06:00:00+00:00'),
  NULL, NULL, NULL,
  'a56655a2-c210-493f-9a5e-0305e60ca9cf', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 9, 'autumn', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037268+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '1ebbe6b2-48e9-4335-a738-d987899d5599', TIMESTAMP('2025-09-07T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-07T06:00:00+00:00'),
  NULL, NULL, NULL,
  '627edd55-a49f-4edd-9f85-ba27752c6468', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 9, 'autumn', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037292+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '53a42353-0c8b-4c4a-bbae-7cb844a4d716', TIMESTAMP('2025-09-06T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-06T06:00:00+00:00'),
  NULL, NULL, NULL,
  '51bce83a-b754-4cee-a73b-a3daa63dadf1', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 9, 'autumn', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037310+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'b95a7d88-9915-4958-ac64-8857c540fb4f', TIMESTAMP('2025-09-05T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '46', '{"overnight_hrv_ms": 46, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-05T06:00:00+00:00'),
  NULL, NULL, NULL,
  '5a85a72e-e776-4517-b05a-72ee0ed88b26', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 9, 'autumn', TRUE,
  46, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037325+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'edb7a70a-6bc0-4d34-8cab-f6b2e4726e91', TIMESTAMP('2025-09-04T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-04T06:00:00+00:00'),
  NULL, NULL, NULL,
  '420e12b4-09ec-4ac5-925f-9ef68ad36d23', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 9, 'autumn', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037340+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '415566ed-3a11-4a33-b628-68c2231858c1', TIMESTAMP('2025-09-03T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '47', '{"overnight_hrv_ms": 47, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-03T06:00:00+00:00'),
  NULL, NULL, NULL,
  '8fecba8c-9513-423b-b25d-69f412d5ae27', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 9, 'autumn', TRUE,
  47, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037356+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '4830a4ea-a671-4dc1-a7d4-cccc38bc0e71', TIMESTAMP('2025-09-02T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '50', '{"overnight_hrv_ms": 50, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-02T06:00:00+00:00'),
  NULL, NULL, NULL,
  '5160c210-3c37-48e9-a5a6-07803803393d', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 9, 'autumn', TRUE,
  50, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037370+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '33495d78-ba2d-44dc-8712-0558709d5e62', TIMESTAMP('2025-09-01T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '55', '{"overnight_hrv_ms": 55, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-01T06:00:00+00:00'),
  NULL, NULL, NULL,
  '0f47e4a9-9f23-4e23-9516-44f4a511d082', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 9, 'autumn', TRUE,
  55, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037384+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'f727955e-f3fd-4f12-9e06-24df0f528cda', TIMESTAMP('2025-08-31T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-31T06:00:00+00:00'),
  NULL, NULL, NULL,
  '838c163d-03c6-4dba-87ce-5cf6680cffab', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 8, 'summer', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037398+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'af0fbbdd-beea-4021-81e0-f3b769b37d0a', TIMESTAMP('2025-08-30T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '55', '{"overnight_hrv_ms": 55, "baseline_min_ms": 47, "baseline_max_ms": 57, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-30T06:00:00+00:00'),
  NULL, NULL, NULL,
  'c9ad2c24-0341-4f93-99f0-e87279fded7f', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 8, 'summer', TRUE,
  55, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037412+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'ea9fcdc1-814c-4524-aceb-d797f1c36bb3', TIMESTAMP('2025-08-29T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 47, "baseline_max_ms": 58, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-29T06:00:00+00:00'),
  NULL, NULL, NULL,
  'ef14bef3-8272-449d-8c0f-d694987d06ac', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 8, 'summer', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037425+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '6c543a57-cb68-496a-a040-602aa83297f0', TIMESTAMP('2025-08-28T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 47, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-28T06:00:00+00:00'),
  NULL, NULL, NULL,
  'c119f190-2512-46e7-811b-4c2837121bf2', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 8, 'summer', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037441+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'd7577073-04bb-4ca7-9bd4-e6604c4c9bba', TIMESTAMP('2025-08-27T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '46', '{"overnight_hrv_ms": 46, "baseline_min_ms": 47, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-27T06:00:00+00:00'),
  NULL, NULL, NULL,
  '25b5cb42-fe87-49e6-b6d5-a64e444aadca', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 8, 'summer', TRUE,
  46, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037455+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '2bb48569-d32c-454f-9e7a-ecdd8195b3be', TIMESTAMP('2025-08-26T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '53', '{"overnight_hrv_ms": 53, "baseline_min_ms": 47, "baseline_max_ms": 58, "seven_day_avg_ms": 50, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-26T06:00:00+00:00'),
  NULL, NULL, NULL,
  '098f04bc-6c47-4aee-8aae-ecfd0ea019e4', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 8, 'summer', TRUE,
  53, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037468+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'b56fc494-16f9-4b4a-a8cf-b278b85aecd8', TIMESTAMP('2025-08-25T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '51', '{"overnight_hrv_ms": 51, "baseline_min_ms": 47, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-25T06:00:00+00:00'),
  NULL, NULL, NULL,
  'dfc03a8e-7a39-43f8-b388-957832342fe3', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 8, 'summer', TRUE,
  51, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037482+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'ff953cda-2bea-484e-a296-003d4703b93f', TIMESTAMP('2025-08-24T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 47, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-24T06:00:00+00:00'),
  NULL, NULL, NULL,
  'a4c6bf37-348f-4964-92b5-f0daa120bf8f', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 8, 'summer', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037495+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '85b1b258-65a2-453f-8451-ccf0c4b742bb', TIMESTAMP('2025-08-23T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 47, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-23T06:00:00+00:00'),
  NULL, NULL, NULL,
  'a56fb4b7-1328-43aa-9e2e-86e42e61bf9d', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 8, 'summer', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037508+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '21a41448-a69e-4fa1-8382-3746745d8d5f', TIMESTAMP('2025-08-22T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '52', '{"overnight_hrv_ms": 52, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-22T06:00:00+00:00'),
  NULL, NULL, NULL,
  '5d536899-792c-4db8-b4ea-2fefcb3afbe3', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 8, 'summer', TRUE,
  52, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037522+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'd58f15ab-4688-4f80-9544-778cf28437d1', TIMESTAMP('2025-08-21T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '51', '{"overnight_hrv_ms": 51, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-21T06:00:00+00:00'),
  NULL, NULL, NULL,
  '34b8c84e-e117-419d-a3d1-1003e89bb8fe', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 8, 'summer', TRUE,
  51, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037535+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '4612da81-5871-432e-8aa4-d5008307ed89', TIMESTAMP('2025-08-20T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '51', '{"overnight_hrv_ms": 51, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-20T06:00:00+00:00'),
  NULL, NULL, NULL,
  '0d3f1c43-0098-43e4-837a-ff5096784a2f', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 8, 'summer', TRUE,
  51, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037548+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '1b9ba9d7-e894-4d14-8bb8-68a06332058f', TIMESTAMP('2025-08-19T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '50', '{"overnight_hrv_ms": 50, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-19T06:00:00+00:00'),
  NULL, NULL, NULL,
  '9286ec9e-9dda-4514-8a9a-8065383758cc', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 8, 'summer', TRUE,
  50, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037571+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '2685f38e-28ed-428c-9047-295838b312ae', TIMESTAMP('2025-08-18T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '47', '{"overnight_hrv_ms": 47, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-18T06:00:00+00:00'),
  NULL, NULL, NULL,
  'a0a97dd5-0bad-47e9-bb1d-f78b9e3f82cb', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 8, 'summer', TRUE,
  47, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037880+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'a74eb158-b8fb-4a75-bf1a-b2023bc27392', TIMESTAMP('2025-08-17T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-17T06:00:00+00:00'),
  NULL, NULL, NULL,
  '598aea55-067d-4158-b145-8a09dfbbefde', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 8, 'summer', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037908+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'bb07dd31-a43b-4fb8-b772-7473f433d4a0', TIMESTAMP('2025-08-16T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-16T06:00:00+00:00'),
  NULL, NULL, NULL,
  'a8e1051e-a33e-4fc8-a7d4-de6f09b281a7', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 8, 'summer', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037929+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '8dc69095-42fd-42be-a589-2f909d2344a4', TIMESTAMP('2025-08-15T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '49', '{"overnight_hrv_ms": 49, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 50, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-15T06:00:00+00:00'),
  NULL, NULL, NULL,
  'ae389436-a5e5-449b-90ff-6e5fea70ecdf', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 8, 'summer', TRUE,
  49, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037946+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'a9795212-c95d-488f-acf9-ce98226bbbc3', TIMESTAMP('2025-08-14T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 50, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-14T06:00:00+00:00'),
  NULL, NULL, NULL,
  'c378ed34-88fd-43fa-a3d3-371e5198d5df', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 8, 'summer', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037962+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '4425ef67-60a2-47cc-8e59-7255fed31490', TIMESTAMP('2025-08-13T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '48', '{"overnight_hrv_ms": 48, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 50, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-13T06:00:00+00:00'),
  NULL, NULL, NULL,
  '28c52698-aa3a-42c0-874b-2b8be345e897', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 8, 'summer', TRUE,
  48, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037978+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '53d6c25a-9d58-495b-91ab-8c335ab9ac79', TIMESTAMP('2025-08-12T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '50', '{"overnight_hrv_ms": 50, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 51, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-12T06:00:00+00:00'),
  NULL, NULL, NULL,
  'e865281b-cbbf-4b3e-9c99-c0352afbd80f', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 8, 'summer', TRUE,
  50, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.037995+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '0f1bb1b5-528d-47d6-9133-c42ad2a49fa5', TIMESTAMP('2025-08-11T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '55', '{"overnight_hrv_ms": 55, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 51, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-11T06:00:00+00:00'),
  NULL, NULL, NULL,
  '3bc3e3aa-da42-44e1-b272-f33a33c49816', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 8, 'summer', TRUE,
  55, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038010+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'c0b14101-6201-4c5b-bc00-b695aa81a00d', TIMESTAMP('2025-08-10T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '54', '{"overnight_hrv_ms": 54, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 51, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-10T06:00:00+00:00'),
  NULL, NULL, NULL,
  '76462c99-b6be-4c7c-b0cb-af98ae4929d5', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 8, 'summer', TRUE,
  54, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038024+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '7a4a11b6-9e11-45f6-9bc6-06f7eefbe228', TIMESTAMP('2025-08-09T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '46', '{"overnight_hrv_ms": 46, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-09T06:00:00+00:00'),
  NULL, NULL, NULL,
  'd7caeb70-9dc7-4f13-a9f0-7e2606a7fece', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 8, 'summer', TRUE,
  46, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038039+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'f94da9b7-ee98-4ab5-ad11-946eeac866a9', TIMESTAMP('2025-08-08T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '53', '{"overnight_hrv_ms": 53, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-08T06:00:00+00:00'),
  NULL, NULL, NULL,
  '44022851-fb6d-4326-a2c1-4cbee8862874', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 8, 'summer', TRUE,
  53, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038054+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '0ad200b5-7d93-4c21-a89c-20e566331f1f', TIMESTAMP('2025-08-07T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-07T06:00:00+00:00'),
  NULL, NULL, NULL,
  '87802b2c-312e-49e7-899c-0a91c63d0bb1', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 8, 'summer', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038069+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '3e887970-d1e1-486a-b1e5-b39f51086f5c', TIMESTAMP('2025-08-06T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '55', '{"overnight_hrv_ms": 55, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-06T06:00:00+00:00'),
  NULL, NULL, NULL,
  '4f2188c7-6ed6-48c4-9dec-95c1759d8e28', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 8, 'summer', TRUE,
  55, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038086+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '58fb47f6-b62b-47d2-884e-26d2ee5b025a', TIMESTAMP('2025-08-05T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '53', '{"overnight_hrv_ms": 53, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-05T06:00:00+00:00'),
  NULL, NULL, NULL,
  '98270a90-5c89-473f-8e14-75fd4602a5cd', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 8, 'summer', TRUE,
  53, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038101+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '31ce6f12-3f2a-43fb-b30c-05c84c38d3ac', TIMESTAMP('2025-08-04T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '51', '{"overnight_hrv_ms": 51, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-04T06:00:00+00:00'),
  NULL, NULL, NULL,
  '096814a1-8415-4536-8faa-5102f408b917', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 8, 'summer', TRUE,
  51, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038116+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '0328b24a-d579-495b-acc1-c8d8073b0bae', TIMESTAMP('2025-08-03T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '42', '{"overnight_hrv_ms": 42, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-03T06:00:00+00:00'),
  NULL, NULL, NULL,
  'b0e58f53-486c-4137-8851-83b8bd326d39', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 8, 'summer', TRUE,
  42, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038132+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '62a5fb7a-f611-4a18-beaa-6176bd6603a2', TIMESTAMP('2025-08-02T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-02T06:00:00+00:00'),
  NULL, NULL, NULL,
  'ae7ca703-6aaa-46f6-b8ca-94957a3c1a24', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 8, 'summer', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038147+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '7a417146-084f-44ad-af3a-2a8173d21696', TIMESTAMP('2025-08-01T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '55', '{"overnight_hrv_ms": 55, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-08-01T06:00:00+00:00'),
  NULL, NULL, NULL,
  '41782f8c-a032-4880-8dd7-4ba79ebaf187', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 8, 'summer', TRUE,
  55, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038161+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '75d02264-30a8-4e43-8d1c-d7baa2219e8a', TIMESTAMP('2025-07-31T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-31T06:00:00+00:00'),
  NULL, NULL, NULL,
  '9980877f-05fd-43d3-96ab-b18be7f8e917', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 7, 'summer', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038176+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '385822ec-e3a9-49e0-879c-ed4cca4bdcb9', TIMESTAMP('2025-07-30T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '49', '{"overnight_hrv_ms": 49, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-30T06:00:00+00:00'),
  NULL, NULL, NULL,
  '9d3b084f-8a67-46d2-83de-56c1c451d0ff', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 7, 'summer', TRUE,
  49, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038191+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '23d259a0-1c2e-41a2-937b-4a352314c758', TIMESTAMP('2025-07-29T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '52', '{"overnight_hrv_ms": 52, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-29T06:00:00+00:00'),
  NULL, NULL, NULL,
  '12ce56d5-8604-45b6-a6e1-d48309cd058a', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 7, 'summer', TRUE,
  52, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038205+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '6a8242a2-8f74-4855-b73b-a6c66be5d58d', TIMESTAMP('2025-07-28T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '51', '{"overnight_hrv_ms": 51, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-28T06:00:00+00:00'),
  NULL, NULL, NULL,
  '36d80d25-2330-4c4d-9b17-b1ddb52734fb', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 7, 'summer', TRUE,
  51, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038219+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'efa4d617-78e8-4785-b680-e2dfa6a355e5', TIMESTAMP('2025-07-27T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-27T06:00:00+00:00'),
  NULL, NULL, NULL,
  'dd58fbfe-9e76-4def-a6e5-166c3ef2977e', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 7, 'summer', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038233+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '2c920fe2-f722-4512-aeed-eb341da8f52b', TIMESTAMP('2025-07-26T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-26T06:00:00+00:00'),
  NULL, NULL, NULL,
  '7da51a30-41c0-4e89-9d93-1e901636e96b', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 7, 'summer', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038248+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'af86194f-b5a4-49f0-9e0a-38e056db0fac', TIMESTAMP('2025-07-25T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '52', '{"overnight_hrv_ms": 52, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 48, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-25T06:00:00+00:00'),
  NULL, NULL, NULL,
  '8427d4b5-3f37-41d9-88df-62edb4d8fa44', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 7, 'summer', TRUE,
  52, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038262+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '323aa033-9a78-4438-9c41-cc8115cb85f8', TIMESTAMP('2025-07-24T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '46', '{"overnight_hrv_ms": 46, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 49, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-24T06:00:00+00:00'),
  NULL, NULL, NULL,
  'f4005fb1-9187-4f23-9896-819c1e90dc33', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 7, 'summer', TRUE,
  46, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038275+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '5c672d49-0f5f-4d5d-93f1-e99e5bb5dfd5', TIMESTAMP('2025-07-23T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '46', '{"overnight_hrv_ms": 46, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 51, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-23T06:00:00+00:00'),
  NULL, NULL, NULL,
  '5a2b3d4e-f5ec-42b7-92be-2463f99f2a2a', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 7, 'summer', TRUE,
  46, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038288+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '160d08fb-3c39-46da-87b7-7041654df7cc', TIMESTAMP('2025-07-22T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '52', '{"overnight_hrv_ms": 52, "baseline_min_ms": 46, "baseline_max_ms": 58, "seven_day_avg_ms": 52, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-07-22T06:00:00+00:00'),
  NULL, NULL, NULL,
  '9d57e093-9df0-4847-9aa4-2928c6df0492', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 7, 'summer', TRUE,
  52, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038310+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'af1f35f3-699b-4260-b1ab-56d509e13493', TIMESTAMP('2025-11-10T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 41, "baseline_max_ms": 50, "seven_day_avg_ms": 41, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-10T06:00:00+00:00'),
  NULL, NULL, NULL,
  'bd0e9be5-68bd-497c-8b04-d8ab9fba2af6', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 11, 'autumn', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038509+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'af12ddbf-6f80-40bd-8553-2831fcb06572', TIMESTAMP('2025-11-09T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 41, "baseline_max_ms": 50, "seven_day_avg_ms": 41, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-09T06:00:00+00:00'),
  NULL, NULL, NULL,
  'c47774a5-eb15-4f9c-965b-512350634d11', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 11, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038526+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '957fe846-1c41-4b63-831b-af8ccc925e7d', TIMESTAMP('2025-11-08T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '32', '{"overnight_hrv_ms": 32, "baseline_min_ms": 41, "baseline_max_ms": 50, "seven_day_avg_ms": 42, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-08T06:00:00+00:00'),
  NULL, NULL, NULL,
  'dbe00581-0437-4115-bcf5-94d4e04ef56e', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 11, 'autumn', TRUE,
  32, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038543+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '97147a7f-11ff-4c60-9c88-0f059f87c7a2', TIMESTAMP('2025-11-07T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '42', '{"overnight_hrv_ms": 42, "baseline_min_ms": 41, "baseline_max_ms": 50, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-07T06:00:00+00:00'),
  NULL, NULL, NULL,
  '386bdd8e-f760-44da-a567-28a56b2adc44', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 11, 'autumn', TRUE,
  42, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038558+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'ed004295-e7cc-4e24-bc2b-4d4908d0af92', TIMESTAMP('2025-11-06T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '41', '{"overnight_hrv_ms": 41, "baseline_min_ms": 41, "baseline_max_ms": 50, "seven_day_avg_ms": 45, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-06T06:00:00+00:00'),
  NULL, NULL, NULL,
  'd20cd517-bc89-415b-94f0-ec92e33ea4df', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 11, 'autumn', TRUE,
  41, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038573+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'ea2bdda5-f1c8-4b32-8b1c-9b055ecadcf3', TIMESTAMP('2025-11-05T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 41, "baseline_max_ms": 50, "seven_day_avg_ms": 45, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-05T06:00:00+00:00'),
  NULL, NULL, NULL,
  '5d47f7df-b218-4ca5-8b9d-e9cefbb6d10d', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 11, 'autumn', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038588+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '98078b2b-f5ac-432d-aaa5-2cd4be3434dc', TIMESTAMP('2025-11-04T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '48', '{"overnight_hrv_ms": 48, "baseline_min_ms": 41, "baseline_max_ms": 51, "seven_day_avg_ms": 45, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-04T06:00:00+00:00'),
  NULL, NULL, NULL,
  '0063f694-485e-4424-a4bb-c0b0883445d0', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 11, 'autumn', TRUE,
  48, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038603+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '03d6ba18-1f90-48ee-8ee4-ddcd2517876f', TIMESTAMP('2025-11-03T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 41, "baseline_max_ms": 51, "seven_day_avg_ms": 45, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-03T06:00:00+00:00'),
  NULL, NULL, NULL,
  'afbfb285-4d89-4773-9eb8-aec0b87a2310', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 11, 'autumn', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038618+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '22c16371-6128-437d-8ee2-fff2901da412', TIMESTAMP('2025-11-02T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '47', '{"overnight_hrv_ms": 47, "baseline_min_ms": 41, "baseline_max_ms": 51, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-02T06:00:00+00:00'),
  NULL, NULL, NULL,
  '4f563b6a-9f8c-4fab-92db-c247c95aeb50', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 11, 'autumn', TRUE,
  47, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038633+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'df717fbc-11aa-4f30-a1a5-51907370367a', TIMESTAMP('2025-11-01T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 41, "baseline_max_ms": 51, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-11-01T06:00:00+00:00'),
  NULL, NULL, NULL,
  '5e72e313-980e-4f8f-a617-18cfbbe7631d', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 11, 'autumn', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038648+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'e8ad0519-4231-4ef3-a11b-b1694ba04ec3', TIMESTAMP('2025-10-31T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '48', '{"overnight_hrv_ms": 48, "baseline_min_ms": 41, "baseline_max_ms": 51, "seven_day_avg_ms": 43, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-31T06:00:00+00:00'),
  NULL, NULL, NULL,
  'fb9072da-04a3-444d-8343-123a20612a1b', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 10, 'autumn', TRUE,
  48, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038662+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '9809ac13-4881-48aa-8779-9460c4a6e067', TIMESTAMP('2025-10-30T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 41, "baseline_max_ms": 51, "seven_day_avg_ms": 43, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-30T06:00:00+00:00'),
  NULL, NULL, NULL,
  '30fa11ef-3c08-42ea-968d-9db561ed2c33', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 10, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038676+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'd346b78b-3b7b-44ce-ad4e-f6af3576e58b', TIMESTAMP('2025-10-29T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 41, "baseline_max_ms": 52, "seven_day_avg_ms": 43, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-29T06:00:00+00:00'),
  NULL, NULL, NULL,
  'f0dea4ac-cb8a-47d0-90cb-b0f5b699a622', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 10, 'autumn', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038690+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '2adcdc92-67e2-40de-a2a3-4d7c1f62867b', TIMESTAMP('2025-10-28T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '48', '{"overnight_hrv_ms": 48, "baseline_min_ms": 41, "baseline_max_ms": 52, "seven_day_avg_ms": 42, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-28T06:00:00+00:00'),
  NULL, NULL, NULL,
  '33e50af6-5543-4f66-bd41-d892ecf614ca', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 10, 'autumn', TRUE,
  48, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038704+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'e9a9b9bd-c9a9-4360-acbc-1a0d54da293b', TIMESTAMP('2025-10-27T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '41', '{"overnight_hrv_ms": 41, "baseline_min_ms": 41, "baseline_max_ms": 52, "seven_day_avg_ms": 42, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-27T06:00:00+00:00'),
  NULL, NULL, NULL,
  'b3c521a0-437b-404e-ada2-06d7748fc6ae', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 10, 'autumn', TRUE,
  41, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038718+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'e4ab20af-7cc2-4845-9592-19a02b567f32', TIMESTAMP('2025-10-26T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '42', '{"overnight_hrv_ms": 42, "baseline_min_ms": 41, "baseline_max_ms": 52, "seven_day_avg_ms": 41, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-26T06:00:00+00:00'),
  NULL, NULL, NULL,
  'b71ffcd6-847b-4bdc-8624-f3c96f341200', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 10, 'autumn', TRUE,
  42, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038732+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '6c3578cb-51e8-4850-9e16-313b7391f2a2', TIMESTAMP('2025-10-25T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '42', '{"overnight_hrv_ms": 42, "baseline_min_ms": 42, "baseline_max_ms": 52, "seven_day_avg_ms": 41, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-25T06:00:00+00:00'),
  NULL, NULL, NULL,
  '79efa845-4b0c-4f1a-8bd7-e15b5b719518', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 10, 'autumn', TRUE,
  42, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038746+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '6f6e15aa-7efb-44b9-a1bb-deda3a40b084', TIMESTAMP('2025-10-24T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 42, "baseline_max_ms": 53, "seven_day_avg_ms": 41, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-24T06:00:00+00:00'),
  NULL, NULL, NULL,
  '20c5238d-653c-4f93-8a53-b1ca18fed9a1', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 10, 'autumn', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038762+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'fe4ab415-50bb-4da0-aa7a-d0c4db804d6f', TIMESTAMP('2025-10-23T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '42', '{"overnight_hrv_ms": 42, "baseline_min_ms": 42, "baseline_max_ms": 53, "seven_day_avg_ms": 40, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-23T06:00:00+00:00'),
  NULL, NULL, NULL,
  'daa776be-6fa2-48a6-b9e0-cb22fb1571a4', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 10, 'autumn', TRUE,
  42, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038776+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '46c905de-ee2c-42f4-badf-07bf7632775f', TIMESTAMP('2025-10-22T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 42, "baseline_max_ms": 53, "seven_day_avg_ms": 40, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-22T06:00:00+00:00'),
  NULL, NULL, NULL,
  '91a4691f-566c-4bfc-b30f-17673ea0325f', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 10, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038791+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '43520892-b257-4b80-a79d-a2254d1daf75', TIMESTAMP('2025-10-21T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 42, "baseline_max_ms": 53, "seven_day_avg_ms": 40, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-21T06:00:00+00:00'),
  NULL, NULL, NULL,
  '505a9cfd-477d-4818-aedf-9e67bc02b7e8', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 10, 'autumn', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038804+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '8623a50a-f7b0-4de6-adcb-33af1be66aa2', TIMESTAMP('2025-10-20T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '40', '{"overnight_hrv_ms": 40, "baseline_min_ms": 42, "baseline_max_ms": 53, "seven_day_avg_ms": 40, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-20T06:00:00+00:00'),
  NULL, NULL, NULL,
  '562c8aa6-87ba-41ea-9369-b5e73857e221', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 10, 'autumn', TRUE,
  40, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038818+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'c6e8c978-4aea-4f1a-ab13-dd7bd2f8df30', TIMESTAMP('2025-10-19T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '40', '{"overnight_hrv_ms": 40, "baseline_min_ms": 42, "baseline_max_ms": 54, "seven_day_avg_ms": 39, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-19T06:00:00+00:00'),
  NULL, NULL, NULL,
  'bd2b39ed-109f-4f6d-8a46-d9cd239766bf', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 10, 'autumn', TRUE,
  40, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038831+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '5c466fd5-ea3c-4e0d-a81b-d27182e6d856', TIMESTAMP('2025-10-18T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 43, "baseline_max_ms": 53, "seven_day_avg_ms": 39, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-18T06:00:00+00:00'),
  NULL, NULL, NULL,
  'db05132a-615d-49eb-9d1a-65b7d39b7c6e', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 10, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038844+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'fa148851-851b-4d73-abbb-6b741531977e', TIMESTAMP('2025-10-17T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 43, "baseline_max_ms": 53, "seven_day_avg_ms": 38, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-17T06:00:00+00:00'),
  NULL, NULL, NULL,
  '2e5ce699-4de3-4e97-bebb-71d79a6a3467', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 10, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038857+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'aa977d13-dcff-4bb6-91af-3a49178a7e72', TIMESTAMP('2025-10-16T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 43, "baseline_max_ms": 54, "seven_day_avg_ms": 38, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-16T06:00:00+00:00'),
  NULL, NULL, NULL,
  '622f2e6c-9cd4-46c4-bdf5-b5d8b4d0d526', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 10, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038870+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'dbe094ea-abcd-4608-b292-cde7dd2e9d69', TIMESTAMP('2025-10-15T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 43, "baseline_max_ms": 54, "seven_day_avg_ms": 39, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-15T06:00:00+00:00'),
  NULL, NULL, NULL,
  '6ebad1cb-fd62-4a9b-b175-292889f00a45', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 10, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038883+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'fb26e8b9-7008-43c4-89c6-be7c10c849e7', TIMESTAMP('2025-10-14T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 43, "baseline_max_ms": 54, "seven_day_avg_ms": 39, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-14T06:00:00+00:00'),
  NULL, NULL, NULL,
  'b87e8a1f-3332-40e0-aa19-cc4b88f7f299', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 10, 'autumn', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.038904+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '968ca2bc-d6ad-41d9-b1ab-f540d3c1c2b0', TIMESTAMP('2025-10-13T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '37', '{"overnight_hrv_ms": 37, "baseline_min_ms": 43, "baseline_max_ms": 54, "seven_day_avg_ms": 38, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-13T06:00:00+00:00'),
  NULL, NULL, NULL,
  '0104d9cc-e433-4055-8b9d-815521559e9b', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 10, 'autumn', TRUE,
  37, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039087+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '9cecb0a5-2253-4ae7-aeff-d43417917ee0', TIMESTAMP('2025-10-12T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '35', '{"overnight_hrv_ms": 35, "baseline_min_ms": 43, "baseline_max_ms": 54, "seven_day_avg_ms": 39, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-12T06:00:00+00:00'),
  NULL, NULL, NULL,
  'e47f0a40-b9aa-4b4d-855c-4dc6165120b4', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 10, 'autumn', TRUE,
  35, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039103+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'ad4bd5d6-8340-4597-a62d-fad162c0b3eb', TIMESTAMP('2025-10-11T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '37', '{"overnight_hrv_ms": 37, "baseline_min_ms": 44, "baseline_max_ms": 54, "seven_day_avg_ms": 39, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-11T06:00:00+00:00'),
  NULL, NULL, NULL,
  'bf5091a5-884e-4cd7-9109-7181ed8b8554', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 10, 'autumn', TRUE,
  37, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039118+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'd956dfc2-3965-4831-aba7-8552b6346775', TIMESTAMP('2025-10-10T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '38', '{"overnight_hrv_ms": 38, "baseline_min_ms": 44, "baseline_max_ms": 54, "seven_day_avg_ms": 40, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-10T06:00:00+00:00'),
  NULL, NULL, NULL,
  '254952fd-3a18-4865-8c1a-5c2f1bc5985d', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 10, 'autumn', TRUE,
  38, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039133+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '48cfa2ec-a793-494c-bcc0-4015b42cda07', TIMESTAMP('2025-10-09T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '40', '{"overnight_hrv_ms": 40, "baseline_min_ms": 44, "baseline_max_ms": 54, "seven_day_avg_ms": 42, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-09T06:00:00+00:00'),
  NULL, NULL, NULL,
  '0cb4e577-8723-42e3-84e6-5c5bb0fc2dec', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 10, 'autumn', TRUE,
  40, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039147+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '3c26fdf0-8631-4945-92b9-ba678af7193c', TIMESTAMP('2025-10-08T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '40', '{"overnight_hrv_ms": 40, "baseline_min_ms": 44, "baseline_max_ms": 54, "seven_day_avg_ms": 42, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-08T06:00:00+00:00'),
  NULL, NULL, NULL,
  '8d346ae2-dad6-4144-948c-0f27d5f80ffe', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 10, 'autumn', TRUE,
  40, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039162+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'a881b4ce-1d07-43c4-b422-cd68b9301119', TIMESTAMP('2025-10-07T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '41', '{"overnight_hrv_ms": 41, "baseline_min_ms": 44, "baseline_max_ms": 54, "seven_day_avg_ms": 43, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-07T06:00:00+00:00'),
  NULL, NULL, NULL,
  'b70b3e02-2f91-494d-a17a-6ffa67d56214', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 10, 'autumn', TRUE,
  41, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039176+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '0b0e5649-569e-4269-8e7f-64eff252e944', TIMESTAMP('2025-10-06T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 45, "baseline_max_ms": 55, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-06T06:00:00+00:00'),
  NULL, NULL, NULL,
  '0925f911-e3ac-4594-98c6-df2200692197', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 10, 'autumn', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039191+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '9495ce85-142b-40e5-956f-0a3a021f0043', TIMESTAMP('2025-10-05T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '36', '{"overnight_hrv_ms": 36, "baseline_min_ms": 44, "baseline_max_ms": 54, "seven_day_avg_ms": 45, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-05T06:00:00+00:00'),
  NULL, NULL, NULL,
  'e1150f15-1d52-4bdd-a7ac-a2a48312ab78', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 10, 'autumn', TRUE,
  36, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039206+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '6aa2e8dc-d0e0-47c8-bca4-b8ce4b15acd4', TIMESTAMP('2025-10-04T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 44, "baseline_max_ms": 54, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-04T06:00:00+00:00'),
  NULL, NULL, NULL,
  'b3385270-a3fb-4917-b63f-a1a96039f4fd', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 10, 'autumn', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039220+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '0f6fd483-b0b5-4588-862f-a47b17bb2d5e', TIMESTAMP('2025-10-03T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '50', '{"overnight_hrv_ms": 50, "baseline_min_ms": 44, "baseline_max_ms": 54, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-03T06:00:00+00:00'),
  NULL, NULL, NULL,
  '3fba0c23-daf0-4d2f-8a4a-bc08fad66c10', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 10, 'autumn', TRUE,
  50, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039236+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '4bee1d7c-0351-4d0e-aef4-30b873ef3ec1', TIMESTAMP('2025-10-02T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 44, "baseline_max_ms": 55, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-02T06:00:00+00:00'),
  NULL, NULL, NULL,
  '12fb8dff-2c2c-4449-9421-0ad34c60aea9', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 10, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039251+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'f5d97ad7-bba1-4e7a-840b-71565a2e57f0', TIMESTAMP('2025-10-01T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '49', '{"overnight_hrv_ms": 49, "baseline_min_ms": 44, "baseline_max_ms": 55, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-10-01T06:00:00+00:00'),
  NULL, NULL, NULL,
  '49f2ef8c-738c-4812-8b0c-7c9ee8255261', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 10, 'autumn', TRUE,
  49, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039265+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '2f9a296b-1b8a-4d42-8b7d-f8e745bec40b', TIMESTAMP('2025-09-30T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '46', '{"overnight_hrv_ms": 46, "baseline_min_ms": 44, "baseline_max_ms": 55, "seven_day_avg_ms": 47, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-30T06:00:00+00:00'),
  NULL, NULL, NULL,
  '2ff79acb-2060-4891-b8ac-d11339c2f2c9', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 9, 'autumn', TRUE,
  46, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039279+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '7e1f6202-445e-4fe8-941c-1be2d8ce8117', TIMESTAMP('2025-09-29T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '59', '{"overnight_hrv_ms": 59, "baseline_min_ms": 44, "baseline_max_ms": 55, "seven_day_avg_ms": 45, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-29T06:00:00+00:00'),
  NULL, NULL, NULL,
  '7088a3d2-4dee-43cc-9177-91ca6dfd3053', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 9, 'autumn', TRUE,
  59, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039294+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '019285bd-52ba-445b-b27b-335d82f0def9', TIMESTAMP('2025-09-28T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '44', '{"overnight_hrv_ms": 44, "baseline_min_ms": 45, "baseline_max_ms": 55, "seven_day_avg_ms": 43, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-28T06:00:00+00:00'),
  NULL, NULL, NULL,
  '962ea1c6-7fec-40b9-940d-114af848e9ac', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 9, 'autumn', TRUE,
  44, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039308+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'd041898b-2252-4438-bd4d-6bd4aad6869a', TIMESTAMP('2025-09-27T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '43', '{"overnight_hrv_ms": 43, "baseline_min_ms": 45, "baseline_max_ms": 55, "seven_day_avg_ms": 42, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-27T06:00:00+00:00'),
  NULL, NULL, NULL,
  '05303694-a8d7-482e-a061-c4de8298ddaa', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 9, 'autumn', TRUE,
  43, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039322+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '6081caef-9683-44a8-b78a-c115aae15846', TIMESTAMP('2025-09-26T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '49', '{"overnight_hrv_ms": 49, "baseline_min_ms": 45, "baseline_max_ms": 55, "seven_day_avg_ms": 41, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-26T06:00:00+00:00'),
  NULL, NULL, NULL,
  '11b62c27-4211-44c2-b630-4bde755d8d85', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 9, 'autumn', TRUE,
  49, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039336+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'ec2aefc3-5bc8-4551-9250-63b5b6eadb15', TIMESTAMP('2025-09-25T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '42', '{"overnight_hrv_ms": 42, "baseline_min_ms": 45, "baseline_max_ms": 55, "seven_day_avg_ms": 40, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-25T06:00:00+00:00'),
  NULL, NULL, NULL,
  '922a7c12-7fd3-4e6c-931d-ec71f7ee4be6', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 9, 'autumn', TRUE,
  42, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039350+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '1cd7f203-b1fc-4657-ad21-318f57d546a9', TIMESTAMP('2025-09-24T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 46, "baseline_max_ms": 55, "seven_day_avg_ms": 39, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-24T06:00:00+00:00'),
  NULL, NULL, NULL,
  'f760f223-f9f2-4f1a-adf6-be2722375a8c', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 9, 'autumn', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039364+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '702941f5-9b9a-40da-9ae1-8ff715e09d04', TIMESTAMP('2025-09-23T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 46, "baseline_max_ms": 55, "seven_day_avg_ms": 39, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-23T06:00:00+00:00'),
  NULL, NULL, NULL,
  '8fe4ef80-5296-40e0-8713-2e65b8700d30', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 9, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039380+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '958169ee-a7b6-485e-aaa9-70469cd0f0e2', TIMESTAMP('2025-09-22T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '40', '{"overnight_hrv_ms": 40, "baseline_min_ms": 46, "baseline_max_ms": 55, "seven_day_avg_ms": 40, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-22T06:00:00+00:00'),
  NULL, NULL, NULL,
  '7d816682-6e68-4106-9329-3646ef021a42', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 0, False, False, 'morning', 9, 'autumn', TRUE,
  40, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039394+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  'd711cb3d-25c5-4ec4-ac27-5f8217133ceb', TIMESTAMP('2025-09-21T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '39', '{"overnight_hrv_ms": 39, "baseline_min_ms": 46, "baseline_max_ms": 55, "seven_day_avg_ms": 40, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-21T06:00:00+00:00'),
  NULL, NULL, NULL,
  '53a5a463-6ba8-4e0c-a9f1-b2f3ef8825ca', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 6, True, False, 'morning', 9, 'autumn', TRUE,
  39, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039408+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '0438d625-16a5-4851-bf96-0d786e5f1c1a', TIMESTAMP('2025-09-20T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '38', '{"overnight_hrv_ms": 38, "baseline_min_ms": 46, "baseline_max_ms": 56, "seven_day_avg_ms": 41, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-20T06:00:00+00:00'),
  NULL, NULL, NULL,
  '23ebfebd-ab05-476d-8c50-2a5f91e11d61', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 5, True, False, 'morning', 9, 'autumn', TRUE,
  38, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039422+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '841757bb-74f1-476b-9ff0-262f780ffeae', TIMESTAMP('2025-09-19T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '38', '{"overnight_hrv_ms": 38, "baseline_min_ms": 46, "baseline_max_ms": 56, "seven_day_avg_ms": 43, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-19T06:00:00+00:00'),
  NULL, NULL, NULL,
  'c9054013-5313-4881-945c-2766fa1c860a', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 4, False, False, 'morning', 9, 'autumn', TRUE,
  38, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039436+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '5c89fe32-ee4b-4e08-9ee6-05254d92cf26', TIMESTAMP('2025-09-18T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '37', '{"overnight_hrv_ms": 37, "baseline_min_ms": 46, "baseline_max_ms": 56, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-18T06:00:00+00:00'),
  NULL, NULL, NULL,
  'f6e0aae8-d686-4e37-af34-37b7f1be95a0', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 3, False, False, 'morning', 9, 'autumn', TRUE,
  37, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039450+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '4859432b-4e4b-431c-bf83-a6b09e6ec2e0', TIMESTAMP('2025-09-17T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '41', '{"overnight_hrv_ms": 41, "baseline_min_ms": 46, "baseline_max_ms": 56, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-17T06:00:00+00:00'),
  NULL, NULL, NULL,
  'e8bf2463-a13c-416f-b3e4-2caef3202a9b', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 2, False, False, 'morning', 9, 'autumn', TRUE,
  41, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039464+00:00')
);

INSERT INTO `home-assistant-e8d2b.ha_data.sensor_data` (
  record_id, timestamp, record_type, entity_id, domain,
  state, state_attributes, last_updated,
  event_type, event_data, triggered_by,
  context_id, context_user_id,
  friendly_name, unit_of_measurement, area_id, area_name, labels,
  hour_of_day, day_of_week, is_weekend, is_night, time_of_day, month, season, state_changed,
  state_numeric, temperature_value, humidity_value, power_value, energy_value,
  room, device_category, hvac_mode, hvac_action, target_temperature, current_temperature, fan_mode,
  export_timestamp
) VALUES (
  '9fa494d3-ec66-443c-af42-7968578f74d4', TIMESTAMP('2025-09-16T06:00:00+00:00'), 'state', 'sensor.hrv_status', 'sensor',
  '45', '{"overnight_hrv_ms": 45, "baseline_min_ms": 47, "baseline_max_ms": 56, "seven_day_avg_ms": 44, "source": "garmin_csv_backfill", "device_class": "measurement"}', TIMESTAMP('2025-09-16T06:00:00+00:00'),
  NULL, NULL, NULL,
  '3fc3bbdb-32ee-4399-9dee-586edb381255', NULL,
  'HRV Status', 'ms', NULL, NULL, [],
  6, 1, False, False, 'morning', 9, 'autumn', TRUE,
  45, NULL, NULL, NULL, NULL,
  NULL, 'fitness', NULL, NULL, NULL, NULL, NULL,
  TIMESTAMP('2025-11-10T21:48:41.039482+00:00')
);