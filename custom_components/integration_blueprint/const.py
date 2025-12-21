"""Constants for integration_blueprint."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "integration_blueprint"
ATTRIBUTION = "Data provided by http://jsonplaceholder.typicode.com/"

# --- Configuration Keys ---
CONF_TEMP_SENSOR = "temp_sensor"
CONF_HUMI_SENSOR = "humidity_sensor"
CONF_SUN_SENSOR = "sun_sensor"  # Usually sun.sun, but let's allow selection
CONF_RAIN_SENSOR = "rain_sensor"
CONF_SOLAR_SENSOR = "solar_sensor"
CONF_WEATHER_ENTITY = "weather_entity"
