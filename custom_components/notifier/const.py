"""Constants for the Universal Notifier integration."""

from enum import Enum

DOMAIN = "notifier"
CONF_PROVIDERS = "providers"
CONF_PROVIDER_TYPE = "type"
CONF_PROVIDER_NAME = "name"

# Provider types
PROVIDER_TYPE_MATRIX = "matrix"
PROVIDER_TYPE_MATTERMOST = "mattermost"
PROVIDER_TYPE_HASS = "hass"

PROVIDER_TYPES = [
    PROVIDER_TYPE_MATRIX,
    PROVIDER_TYPE_MATTERMOST,
    PROVIDER_TYPE_HASS,
]

# Mattermost config keys
CONF_WEBHOOK_URL = "webhook_url"
CONF_USERNAME = "username"
CONF_ICON_URL = "icon_url"

# Matrix config keys
CONF_HOMESERVER = "homeserver"
CONF_USER_ID = "user_id"
CONF_PASSWORD = "password"
CONF_ROOM_ID = "room_id"

# Service call constants
SERVICE_SEND_MESSAGE = "send_message"
ATTR_PROVIDER = "provider"
ATTR_TITLE = "title"
ATTR_MESSAGE = "message"
ATTR_DATA = "data"

# Default provider configuration
CONF_DEFAULT_PROVIDER = "default_provider"
CONF_FALLBACK_PROVIDERS = "fallback_providers"
PROVIDER_KEYWORD_DEFAULT = "default"

# Default values
DEFAULT_USERNAME_MATTERMOST = "Home Assistant Bot"

# Timeouts
MATRIX_TIMEOUT = 10
MATTERMOST_TIMEOUT = 10


class ProviderType(str, Enum):
    """Enum for provider types."""

    MATRIX = PROVIDER_TYPE_MATRIX
    MATTERMOST = PROVIDER_TYPE_MATTERMOST
    HASS = PROVIDER_TYPE_HASS
