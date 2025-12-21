"""Config flow for MVHR."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

if TYPE_CHECKING:
    from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_EXTR_HUMI,
    CONF_EXTR_TEMP,
    CONF_FLOW_RATE,
    CONF_SUPP_HUMI,
    CONF_SUPP_TEMP,
    DOMAIN,
)

STEP_USER_DATA_SCHEMA = vol.Schema({})


class MVHRConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Moisture Tracker."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        # --- 1. Check if it's already set up ---
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        # --- 2. Handle the user submitting the form ---
        if user_input is not None:
            return self.async_create_entry(title="MVHR", data=user_input)

        # Define the form schema with Selectors
        data_schema = vol.Schema(
            {
                vol.Required(CONF_EXTR_TEMP): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain="sensor", device_class="temperature"
                    )
                ),
                vol.Required(CONF_EXTR_HUMI): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain="sensor", device_class="humidity"
                    )
                ),
                vol.Required(CONF_SUPP_TEMP): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain="sensor", device_class="temperature"
                    )
                ),
                vol.Required(CONF_SUPP_HUMI): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain="sensor", device_class="humidity"
                    )
                ),
                vol.Required(CONF_FLOW_RATE): selector.NumberSelector(
                    selector.EntitySelectorConfig(
                        domain="sensor", state_class="measurement"
                    )
                ),
            }
        )

        # --- 3. Show the form to the user ---
        return self.async_show_form(step_id="user", data_schema=data_schema)
