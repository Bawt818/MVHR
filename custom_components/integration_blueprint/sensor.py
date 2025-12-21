"""Sensor platform for integration_blueprint."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import MVHRDataUpdateCoordinator

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

ENTITY_DESCRIPTIONS = (
    SensorEntityDescription(
        key="integration_blueprint",
        name="Integration Sensor",
        icon="mdi:format-quote-close",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    coordinator: MVHRDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        [
            EnergyLossSensor(coordinator),
        ]
    )


class EnergyLossSensor(
    CoordinatorEntity[MVHRDataUpdateCoordinator], SensorEntity
):
    """
    The main sensor for grass moisture.

    It inherits from CoordinatorEntity to auto-link with the coordinator.
    """

    # --- Properties for HA UI ---
    _attr_name = "Heat Loss"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = "W"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator: MVHRDataUpdateCoordinator) -> None:
        """Initialize the sensor."""
        # Pass the coordinator to the parent class
        super().__init__(coordinator)

        # Set a unique ID for this entity
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_heat_loss"

    @property
    def native_value(self) -> float | None:
        """Return the state of the sensor."""
        if self.coordinator.data:
            return self.coordinator.data["heat_loss"]
        return None
