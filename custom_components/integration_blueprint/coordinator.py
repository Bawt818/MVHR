"""DataUpdateCoordinator for integration_blueprint."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant, State

from .calculations import calculate_heat_loss
from .const import (
    CONF_EXTR_HUMI,
    CONF_EXTR_TEMP,
    CONF_FLOW_RATE,
    CONF_SUPP_HUMI,
    CONF_SUPP_TEMP,
    DOMAIN,
    LOGGER,
)


# https://developers.home-assistant.io/docs/integration_fetching_data#coordinated-single-api-poll-for-data-for-all-entities
class MVHRDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching moisture data from the API."""

    def __init__(self, hass: HomeAssistant, config: dict) -> None:
        """Initialize."""
        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=15),
        )

        # --- Store the User-Selected Entity IDs ---
        self.extr_temp_entity_id = config[CONF_EXTR_TEMP]
        self.extr_humi_entity_id = config[CONF_EXTR_HUMI]
        self.supp_temp_entity_id = config[CONF_SUPP_TEMP]
        self.supp_humi_entity_id = config[CONF_SUPP_HUMI]
        self.flow_rate = config[CONF_FLOW_RATE]

        # --- State storage ---
        self.heat_loss: float = 0.0

    async def _async_update_data(self) -> dict:
        try:
            # --- Fetching and unpacking data dict ---
            data = self._fetch_and_prepare_data()

            extr_temp: float = data["extr_temp"]
            extr_humi: float = data["extr_humi"]
            supp_temp: float = data["supp_temp"]
            supp_humi: float = data["supp_humi"]
            flow_rate: float = data["flow_rate"]

            # --- 1. Calculate Dew Point ---
            heat_loss = calculate_heat_loss(
                extr_temp,
                extr_humi,
                supp_temp,
                supp_humi,
                flow_rate
                )

            # --- 4. Save the new state ---
            self.heat_loss = round(heat_loss, 3)

        except Exception as e:
            msg = f"Error updating data: {e}"
            raise UpdateFailed(msg) from e
        else:
            # --- 5. Return the data for sensors to use ---
            return {
                "heat_loss": self.heat_loss,
            }

    def _fetch_and_prepare_data(self) -> dict:
        # --- 1. Fetching ---
        extr_temp_state = self.hass.states.get(self.extr_temp_entity_id)
        extr_humi_state = self.hass.states.get(self.extr_humi_entity_id)
        supp_temp_state = self.hass.states.get(self.supp_temp_entity_id)
        supp_humi_state = self.hass.states.get(self.supp_humi_entity_id)
        flow_rate_state = self.hass.states.get(self.flow_rate)


        if not all(
            [
                extr_temp_state,
                extr_humi_state,
                supp_temp_state,
                supp_humi_state,
                flow_rate_state,
            ]
        ):
            msg = "One or more required entities are missing."
            raise UpdateFailed(msg)

        try:
            # --- 2. Cleaning & Conversion ---

            data = {}

            data["extr_temp"] = self._get_float_state(
                extr_temp_state, "Extract Temperature Sensor")
            data["extr_humi"] = self._get_float_state(
                extr_humi_state, "Extract Humidity Sensor")
            data["supp_temp"] = self._get_float_state(
                supp_temp_state, "Supply Temperature Sensor")
            data["supp_humi"] = self._get_float_state(
                supp_humi_state, "Supply Humidity Sensor")
            data["flow_rate"] = self._get_float_state(
                flow_rate_state, "Flow Rate Sensor")


        except Exception as e:
            msg = f"Error fetching data: {e}"
            raise UpdateFailed(msg) from e
        else:
            return data

    def _get_float_state(self, state_obj: State | None, name: str) -> float:
        """Convert a sensor's state attribute to a float."""
        if state_obj is None:
            msg = f"Required entity {name} could not be found (is None)."
            raise UpdateFailed(msg)

        if state_obj.state in ["unavailable", "unknown", "none"]:
            msg = f"State for {name} is unavailable or unknown ('{state_obj.state}')."
            raise UpdateFailed(msg)

        try:
            return float(state_obj.state)
        except (ValueError, TypeError) as err:
            msg = f"Failed to convert state for {name} ('{state_obj.state}') to float."
            raise UpdateFailed(msg) from err
