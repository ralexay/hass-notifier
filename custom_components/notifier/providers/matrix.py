"""Matrix notification provider."""

from typing import Any, Dict, Optional

from ..const import (
    CONF_HOMESERVER,
    CONF_PASSWORD,
    CONF_ROOM_ID,
    CONF_USER_ID,
    MATRIX_TIMEOUT,
)
from ..errors import (
    NotifierAuthenticationError,
    NotifierConfigError,
    NotifierConnectionError,
    NotifierMessageError,
)
from .base import BaseNotificationProvider


class MatrixProvider(BaseNotificationProvider):
    """Provider for sending messages via Matrix protocol."""

    def __init__(self, config: Dict[str, Any], name: str) -> None:
        """Initialize Matrix provider.

        Args:
            config: Provider configuration
            name: Provider name
        """
        self._client = None
        super().__init__(config, name)

    def validate_config(self) -> None:
        """Validate Matrix configuration."""
        required_fields = [
            CONF_HOMESERVER,
            CONF_USER_ID,
            CONF_PASSWORD,
            CONF_ROOM_ID,
        ]

        for field in required_fields:
            if not self.config.get(field):
                raise NotifierConfigError(
                    f"Matrix provider requires '{field}' configuration"
                )

    async def send_message(
        self,
        message: str,
        title: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Send message via Matrix.

        Args:
            message: The message content
            title: Optional message title
            data: Optional additional data

        Raises:
            NotifierMessageError: If message sending fails
        """
        try:
            client = await self._get_client()

            # Format message with title if provided
            full_message = message
            if title:
                full_message = f"**{title}**\n{message}"

            # Add data as formatted text if provided
            if data:
                data_text = self._format_data_as_text(data)
                full_message = f"{full_message}\n\n{data_text}"

            # Send message
            room_id = self.config.get(CONF_ROOM_ID)
            await client.send_message(room_id, full_message)

        except NotifierMessageError:
            raise
        except Exception as err:
            raise NotifierMessageError(f"Failed to send Matrix message: {err}") from err

    async def test_connection(self) -> bool:
        """Test Matrix connection.

        Returns:
            True if connection successful
        """
        try:
            client = await self._get_client()
            # Simple test: try to get sync state
            await client.api.get_sync()
            return True
        except Exception:
            return False

    async def close(self) -> None:
        """Close Matrix client connection."""
        if self._client:
            try:
                await self._client.logout()
            except Exception:
                pass
            self._client = None

    async def _get_client(self):
        """Get or create Matrix client.

        Returns:
            Matrix client instance

        Raises:
            NotifierConnectionError: If unable to connect
            NotifierAuthenticationError: If authentication fails
        """
        if self._client is not None:
            return self._client

        try:
            # Import here to make matrix-client optional
            from matrix_client.client import MatrixClient

            homeserver = self.config.get(CONF_HOMESERVER)
            user_id = self.config.get(CONF_USER_ID)
            password = self.config.get(CONF_PASSWORD)

            client = MatrixClient(homeserver, timeout=MATRIX_TIMEOUT)

            # Login
            try:
                client.login_with_password(user_id, password)
            except Exception as err:
                raise NotifierAuthenticationError(
                    f"Matrix authentication failed: {err}"
                ) from err

            self._client = client
            return client

        except ImportError as err:
            raise NotifierConnectionError(
                "matrix-client library not installed. "
                "Install with: pip install matrix-client.py"
            ) from err
        except NotifierAuthenticationError:
            raise
        except Exception as err:
            raise NotifierConnectionError(f"Failed to connect to Matrix: {err}") from err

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
