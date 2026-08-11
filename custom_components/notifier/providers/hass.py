"""Home Assistant built-in notification provider."""

from typing import Any, Dict, Optional

from homeassistant.core import HomeAssistant
from homeassistant.services import async_call

from ..errors import NotifierConfigError, NotifierMessageError
from .base import BaseNotificationProvider


class HassProvider(BaseNotificationProvider):
    """Provider for Home Assistant built-in notify service."""

    def __init__(
        self, config: Dict[str, Any], name: str, hass: HomeAssistant
    ) -> None:
        """Initialize HASS provider.

        Args:
            config: Provider configuration
            name: Provider name
            hass: Home Assistant instance
        """
        self.hass = hass
        super().__init__(config, name)

    def validate_config(self) -> None:
        """Validate HASS configuration.

        For HASS provider, we just need the integration to be available.
        The actual notify service is expected to be configured in HA.
        """
        pass

    async def send_message(
        self,
        message: str,
        title: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Send message via Home Assistant notify service.

        Args:
            message: The message content
            title: Optional message title
            data: Optional additional data

        Raises:
            NotifierMessageError: If message sending fails
        """
        try:
            service_data: Dict[str, Any] = {"message": message}

            if title:
                service_data["title"] = title

            # Merge additional data if provided
            if data:
                service_data.update(data)

            # Call the notify service
            # Uses the default notify service; you can customize the service name
            # in config if needed
            await async_call(
                self.hass,
                "notify",
                "send_message",
                service_data,
            )

        except Exception as err:
            raise NotifierMessageError(
                f"Failed to send HASS notification: {err}"
            ) from err

    async def test_connection(self) -> bool:
        """Test HASS notification availability.

        Returns:
            True if notify service is available
        """
        try:
            # Check if notify service exists
            notify_services = self.hass.services.async_services().get("notify", {})
            return len(notify_services) > 0
        except Exception:
            return False
