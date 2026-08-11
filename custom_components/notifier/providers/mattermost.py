"""Mattermost notification provider."""

from typing import Any, Dict, Optional

import aiohttp

from ..const import (
    CONF_ICON_URL,
    CONF_USERNAME,
    CONF_WEBHOOK_URL,
    DEFAULT_USERNAME_MATTERMOST,
    MATTERMOST_TIMEOUT,
)
from ..errors import (
    NotifierAuthenticationError,
    NotifierConfigError,
    NotifierConnectionError,
    NotifierMessageError,
)
from .base import BaseNotificationProvider


class MattermostProvider(BaseNotificationProvider):
    """Provider for sending messages via Mattermost webhook."""

    def validate_config(self) -> None:
        """Validate Mattermost configuration."""
        if not self.config.get(CONF_WEBHOOK_URL):
            raise NotifierConfigError(
                "Mattermost provider requires 'webhook_url' configuration"
            )

    async def send_message(
        self,
        message: str,
        title: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Send message via Mattermost webhook.

        Args:
            message: The message content
            title: Optional message title
            data: Optional additional data

        Raises:
            NotifierMessageError: If message sending fails
        """
        try:
            payload = self._build_payload(message, title, data)
            webhook_url = self.config.get(CONF_WEBHOOK_URL)

            timeout = aiohttp.ClientTimeout(total=MATTERMOST_TIMEOUT)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.post(webhook_url, json=payload) as resp:
                    if resp.status not in (200, 201):
                        text = await resp.text()
                        raise NotifierMessageError(
                            f"Mattermost webhook returned {resp.status}: {text}"
                        )
        except NotifierMessageError:
            raise
        except aiohttp.ClientConnectorError as err:
            raise NotifierConnectionError(
                f"Failed to connect to Mattermost: {err}"
            ) from err
        except Exception as err:
            raise NotifierMessageError(f"Failed to send Mattermost message: {err}") from err

    async def test_connection(self) -> bool:
        """Test Mattermost webhook connection.

        Returns:
            True if connection successful
        """
        try:
            webhook_url = self.config.get(CONF_WEBHOOK_URL)
            timeout = aiohttp.ClientTimeout(total=MATTERMOST_TIMEOUT)

            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.post(
                    webhook_url,
                    json={"text": "Connection test from Home Assistant Notifier"},
                ) as resp:
                    return resp.status in (200, 201)
        except Exception:
            return False

    def _build_payload(
        self,
        message: str,
        title: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Build Mattermost webhook payload.

        Args:
            message: Message content
            title: Optional title
            data: Optional additional data

        Returns:
            Payload dictionary for webhook
        """
        payload: Dict[str, Any] = {}

        # Set username
        username = self.config.get(CONF_USERNAME, DEFAULT_USERNAME_MATTERMOST)
        payload["username"] = username

        # Set icon
        if icon_url := self.config.get(CONF_ICON_URL):
            payload["icon_url"] = icon_url

        # Build message content with title if provided
        if title:
            payload["text"] = f"**{title}**\n{message}"
        else:
            payload["text"] = message

        # Add additional data as attachments if provided
        if data:
            payload["attachments"] = [
                {
                    "fallback": f"Additional data: {data}",
                    "text": self._format_data_as_text(data),
                    "color": "#808080",
                }
            ]

        return payload

    @staticmethod
    def _format_data_as_text(data: Dict[str, Any]) -> str:
        """Format data dictionary as readable text.

        Args:
            data: Data dictionary to format

        Returns:
            Formatted text string
        """
        lines = []
        for key, value in data.items():
            lines.append(f"- **{key}**: {value}")
        return "\n".join(lines)
