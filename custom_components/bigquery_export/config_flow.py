"""Config flow for BigQuery Export integration."""
from __future__ import annotations

import json
import logging
import os
from typing import Any

import voluptuous as vol
import yaml

from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util.yaml import load_yaml

from homeassistant.helpers import selector

from .const import (
    CONF_ALLOWED_ENTITIES,
    CONF_DATASET_ID,
    CONF_DENIED_ATTRIBUTES,
    CONF_DENIED_ATTRIBUTES_EXCEPT,
    CONF_FILTERING_MODE,
    CONF_FILTERS_FILE,
    CONF_PROJECT_ID,
    CONF_SERVICE_ACCOUNT_KEY,
    CONF_TABLE_ID,
    DEFAULT_TABLE_ID,
    DOMAIN,
    FILTERING_MODE_EXCLUDE,
    FILTERING_MODE_INCLUDE,
)
from .filters import (
    FiltersFileError,
    format_denied_attributes,
    load_filters_file,
    parse_denied_attributes,
    parse_pattern_list,
    resolve_filters_path,
)
from .utils import _resolve_secret

_LOGGER = logging.getLogger(__name__)



STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_PROJECT_ID): str,
        vol.Required(CONF_DATASET_ID): str,
        vol.Optional(CONF_TABLE_ID, default=DEFAULT_TABLE_ID): str,
        vol.Required(CONF_SERVICE_ACCOUNT_KEY): str,
    }
)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect to BigQuery."""
    
    def _validate():
        try:
            # Resolve secret reference if needed
            service_account_key = _resolve_secret(hass, data[CONF_SERVICE_ACCOUNT_KEY])
            
            # Parse the service account key
            service_account_info = json.loads(service_account_key)
            
            # Basic validation - check if it looks like a service account key
            required_fields = ["type", "project_id", "private_key_id", "private_key", "client_email"]
            for field in required_fields:
                if field not in service_account_info:
                    raise InvalidServiceAccountKey(f"Missing required field: {field}")
            
            if service_account_info.get("type") != "service_account":
                raise InvalidServiceAccountKey("Not a service account key")
            
            # Try to create BigQuery client and test connection
            try:
                from google.cloud import bigquery
                from google.oauth2 import service_account
                from google.auth import exceptions as auth_exceptions
                
                # Create credentials
                credentials = service_account.Credentials.from_service_account_info(
                    service_account_info
                )
                
                # Initialize BigQuery client
                client = bigquery.Client(
                    credentials=credentials,
                    project=data[CONF_PROJECT_ID]
                )
                
                # Test connection by listing datasets
                datasets = list(client.list_datasets(max_results=1))
                
                # Check if the specified dataset exists
                dataset_id = data[CONF_DATASET_ID]
                dataset_exists = any(dataset.dataset_id == dataset_id for dataset in client.list_datasets())
                
                if not dataset_exists:
                    # Try to create the dataset
                    dataset = bigquery.Dataset(f"{data[CONF_PROJECT_ID]}.{dataset_id}")
                    dataset.location = "US"  # Default location
                    client.create_dataset(dataset)
                    _LOGGER.info("Created dataset: %s", dataset_id)
                
                _LOGGER.info("BigQuery connection validated successfully")
                
            except auth_exceptions.GoogleAuthError as err:
                raise InvalidAuth from err
            except Exception as err:
                _LOGGER.error("BigQuery connection test failed: %s", err)
                raise CannotConnect from err
            
            return {"title": f"BigQuery Export ({data[CONF_PROJECT_ID]})"}
            
        except json.JSONDecodeError as err:
            raise InvalidServiceAccountKey("Invalid JSON format") from err
        except (InvalidServiceAccountKey, InvalidAuth, CannotConnect):
            raise
        except Exception as err:
            _LOGGER.exception("Unexpected error validating BigQuery connection")
            raise CannotConnect from err
    
    return await hass.async_add_executor_job(_validate)


class BigQueryExportConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for BigQuery Export."""

    VERSION = 1
    
    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Create the options flow."""
        return OptionsFlowHandler()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        
        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except InvalidServiceAccountKey:
                errors["base"] = "invalid_service_account_key"
            except Exception:  # pylint: disable=broad-except
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(title=info["title"], data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect to BigQuery."""


class InvalidAuth(HomeAssistantError):
    """Error to indicate there is invalid auth."""


class InvalidServiceAccountKey(HomeAssistantError):
    """Error to indicate there is an invalid service account key."""


_MULTILINE = selector.TextSelector(selector.TextSelectorConfig(multiline=True))
_FIELD_ENTITY_FILTERS = "entity_filters"


def build_options_schema(options: dict[str, Any]) -> vol.Schema:
    """Build the options form for the stored options.

    When a filters file is set it owns the filters, so the form only offers
    the file name; clearing it brings the editable fields back.
    """
    filters_file = options.get(CONF_FILTERS_FILE) or ""
    file_field = {
        vol.Optional(
            CONF_FILTERS_FILE, description={"suggested_value": filters_file}
        ): selector.TextSelector(),
    }
    if filters_file:
        return vol.Schema(file_field)

    return vol.Schema({
        vol.Required(
            CONF_FILTERING_MODE,
            default=options.get(CONF_FILTERING_MODE, FILTERING_MODE_EXCLUDE),
        ): vol.In({
            FILTERING_MODE_EXCLUDE: "Export All (with exclusions)",
            FILTERING_MODE_INCLUDE: "Include Only - Secure allowlist mode",
        }),
        vol.Optional(
            _FIELD_ENTITY_FILTERS,
            description={"suggested_value": "\n".join(options.get(CONF_ALLOWED_ENTITIES) or [])},
        ): _MULTILINE,
        vol.Optional(
            CONF_DENIED_ATTRIBUTES,
            description={
                "suggested_value": format_denied_attributes(options.get(CONF_DENIED_ATTRIBUTES) or {})
            },
        ): _MULTILINE,
        vol.Optional(
            CONF_DENIED_ATTRIBUTES_EXCEPT,
            description={
                "suggested_value": "\n".join(options.get(CONF_DENIED_ATTRIBUTES_EXCEPT) or [])
            },
        ): _MULTILINE,
        **file_field,
    })


def process_options_input(user_input: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    """Turn submitted form text into stored options.

    Options the form does not show (including the UI filters while a filters
    file is in charge) are kept as they are.
    """
    options = dict(current)
    options[CONF_FILTERS_FILE] = (user_input.get(CONF_FILTERS_FILE) or "").strip()
    if current.get(CONF_FILTERS_FILE):
        return options

    options[CONF_FILTERING_MODE] = user_input.get(CONF_FILTERING_MODE, FILTERING_MODE_EXCLUDE)
    options[CONF_ALLOWED_ENTITIES] = parse_pattern_list(user_input.get(_FIELD_ENTITY_FILTERS, ""))
    options[CONF_DENIED_ATTRIBUTES] = parse_denied_attributes(
        user_input.get(CONF_DENIED_ATTRIBUTES, "")
    )
    options[CONF_DENIED_ATTRIBUTES_EXCEPT] = parse_pattern_list(
        user_input.get(CONF_DENIED_ATTRIBUTES_EXCEPT, "")
    )
    return options


class OptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for BigQuery Export."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}
        current = dict(self.config_entry.options)

        if user_input is not None:
            options = process_options_input(user_input, current)
            filters_file = options[CONF_FILTERS_FILE]
            if filters_file:
                try:
                    path = resolve_filters_path(self.hass.config.config_dir, filters_file)
                    await self.hass.async_add_executor_job(load_filters_file, path)
                except FiltersFileError as err:
                    _LOGGER.error("Filters file rejected: %s", err)
                    errors[CONF_FILTERS_FILE] = "invalid_filters_file"
            if not errors:
                return self.async_create_entry(title="", data=options)

        filters_file = current.get(CONF_FILTERS_FILE) or ""
        return self.async_show_form(
            step_id="file_managed" if filters_file else "init",
            data_schema=build_options_schema(current),
            errors=errors,
            description_placeholders={"filters_file": filters_file},
        )

    async def async_step_file_managed(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Options while a filters file is in charge of the filters."""
        return await self.async_step_init(user_input)
