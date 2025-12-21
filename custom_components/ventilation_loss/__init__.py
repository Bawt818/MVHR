"""Custom integration to calculate energy losses by MVHR with Home Assistant."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .const import DOMAIN, PLATFORMS
from .coordinator import MVHRDataUpdateCoordinator

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant


# https://developers.home-assistant.io/docs/config_entries_index/#setting-up-an-entry
async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Set up this integration using UI."""
    coordinator = MVHRDataUpdateCoordinator(
        hass=hass,
        config=entry.data,
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    # 1. --- Unload Platforms ---
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        # 2. --- Clean up Data ---
        hass.data[DOMAIN].pop(entry.entry_id)

    return unloaded
