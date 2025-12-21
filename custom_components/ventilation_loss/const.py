"""Constants for MVHR."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "ventilation_loss"
ATTRIBUTION = "Data provided by http://jsonplaceholder.typicode.com/"
PLATFORMS: list[str] = ["sensor"]

# --- Configuration Keys ---
CONF_EXTR_TEMP = "extract_temperature"
CONF_EXTR_HUMI = "extract_humidity"
CONF_SUPP_TEMP = "supply_temperature"
CONF_SUPP_HUMI = "supply_humidity"
CONF_FLOW_RATE = "flow_rate"
