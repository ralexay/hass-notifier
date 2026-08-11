"""Universal Notifier integration for Home Assistant."""

import logging
from typing import Any, Dict, Optional

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_TYPE
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import HomeAssistantError

from .config_flow import NotifierConfigFlow, NotifierOptionsFlow
from .const import (
    ATTR_DATA,
    ATTR_MESSAGE,
    ATTR_PROVIDER,
    ATTR_TITLE,
    CONF_DEFAULT_PROVIDER,
    CONF_PROVIDER_NAME,
    CONF_PROVIDER_TYPE,
    CONF_PROVIDERS,
    DOMAIN,
    PROVIDER_KEYWORD_DEFAULT,
    PROVIDER_TYPE_HASS,
    PROVIDER_TYPE_MATRIX,
    PROVIDER_TYPE_MATTERMOST,
    SERVICE_SEND_MESSAGE,
)
from .errors import NotifierError
from .providers import HassProvider, MatrixProvider, MattermostProvider

_LOGGER = logging.getLogger(__name__)

PLATFORMS = []  # No platforms for this integration


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Universal Notifier from a config entry.

    Args:
        hass: Home Assistant instance
        entry: Config entry

    Returns:
        True if setup successful
    """
    hass.data.setdefault(DOMAIN, {})

    # Initialize provider registry for this entry
    provider_registry: Dict[str, Any] = {}
    hass.data[DOMAIN][entry.entry_id] = {
        "providers": provider_registry,
        "entry": entry,
    }

    # Load providers from entry data
    providers_config = entry.data.get(CONF_PROVIDERS, {})
    
    if providers_config:
        for provider_name, provider_config in providers_config.items():
            provider_type = provider_config.get(CONF_PROVIDER_TYPE)

            try:
                provider = await _create_provider(hass, provider_type, provider_config)
                provider_registry[provider_name] = provider

                _LOGGER.info("Loaded notification provider: %s (%s)", provider_name, provider_type)

            except NotifierError as err:
                _LOGGER.error("Failed to load provider %s: %s", provider_name, err)
                # Don't fail setup if one provider fails, just log it
                continue
    else:
        _LOGGER.debug("No providers configured for Universal Notifier")

    # Register service
    async def handle_send_message(call: ServiceCall) -> None:
        """Handle send_message service call."""
        await _handle_send_message(hass, call, entry.entry_id)

    hass.services.async_register(
        DOMAIN,
        SERVICE_SEND_MESSAGE,
        handle_send_message,
    )

    _LOGGER.info("Universal Notifier integration loaded with %d providers", len(provider_registry))

    # Set up options flow
    entry.async_on_unload(entry.add_update_listener(_update_listener))
    
    # Register options flow
    hass.config_entries.async_setup_platforms(entry, PLATFORMS)

    return True


async def _create_provider(
    hass: HomeAssistant, provider_type: str, config: Dict[str, Any]
) -> Any:
    """Create a notification provider instance.

    Args:
        hass: Home Assistant instance
        provider_type: Type of provider to create
        config: Provider configuration

    Returns:
        Provider instance

    Raises:
        NotifierError: If provider creation fails
    """
    provider_name = config.get(CONF_PROVIDER_NAME, "unknown")

    if provider_type == PROVIDER_TYPE_MATTERMOST:
        return MattermostProvider(config, provider_name)

    elif provider_type == PROVIDER_TYPE_MATRIX:
        return MatrixProvider(config, provider_name)

    elif provider_type == PROVIDER_TYPE_HASS:
        return HassProvider(config, provider_name, hass)

    else:
        raise NotifierError(f"Unknown provider type: {provider_type}")


def _resolve_default_provider(entry: ConfigEntry) -> Optional[str]:
    """Resolve the default provider from entry configuration.

    Args:
        entry: Config entry

    Returns:
        Default provider name or None if not configured
    """
    entry_data = entry.data or {}
    
    # Check if a default provider is explicitly configured
    default_provider = entry_data.get(CONF_DEFAULT_PROVIDER)
    
    if default_provider:
        return default_provider
    
    # Fallback: if only one provider is configured, use it as default
    providers = entry_data.get(CONF_PROVIDERS, {})
    if len(providers) == 1:
        return list(providers.keys())[0]
    
    return None


async def _handle_send_message(
    hass: HomeAssistant, call: ServiceCall, entry_id: str
) -> None:
    """Handle send_message service call.

    Args:
        hass: Home Assistant instance
        call: Service call
        entry_id: Config entry ID
    """
    try:
        provider_name = call.data.get(ATTR_PROVIDER)
        message = call.data.get(ATTR_MESSAGE)
        title = call.data.get(ATTR_TITLE)
        data = call.data.get(ATTR_DATA)

        if not message:
            raise HomeAssistantError("Message is required")

        # Get provider registry and entry config
        provider_registry = hass.data[DOMAIN][entry_id]["providers"]
        entry = hass.data[DOMAIN][entry_id]["entry"]

        # Resolve default provider if needed
        if not provider_name or provider_name == PROVIDER_KEYWORD_DEFAULT:
            provider_name = _resolve_default_provider(entry)
            if not provider_name:
                raise HomeAssistantError(
                    "No provider specified and no default provider configured"
                )

        provider = provider_registry.get(provider_name)

        if not provider:
            raise HomeAssistantError(f"Provider not found: {provider_name}")

        # Send message
        await provider.send_message(message, title, data)
        _LOGGER.debug(
            "Message sent via %s: %s", provider_name, message[:50]
        )

    except HomeAssistantError as err:
        _LOGGER.error("Service call failed: %s", err)
        raise
    except NotifierError as err:
        _LOGGER.error("Notification provider error: %s", err)
        raise HomeAssistantError(f"Failed to send message: {err}") from err
    except Exception as err:
        _LOGGER.error("Unexpected error in service call: %s", err)
        raise HomeAssistantError(f"Unexpected error: {err}") from err


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry.

    Args:
        hass: Home Assistant instance
        entry: Config entry

    Returns:
        True if unload successful
    """
    # Close all providers
    provider_registry = hass.data[DOMAIN][entry.entry_id]["providers"]
    for provider in provider_registry.values():
        await provider.close()

    # Remove entry data
    del hass.data[DOMAIN][entry.entry_id]

    _LOGGER.info("Universal Notifier integration unloaded")
    return True


async def _update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Update listener for config entry changes."""
    await hass.config_entries.async_reload(entry.entry_id)
