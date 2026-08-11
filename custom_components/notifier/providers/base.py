"""Base notification provider abstract class."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from ..errors import NotifierConfigError


class BaseNotificationProvider(ABC):
    """Abstract base class for notification providers."""

    def __init__(self, config: Dict[str, Any], name: str) -> None:
        """Initialize the provider.

        Args:
            config: Provider configuration dictionary
            name: Human-readable name for the provider instance
        """
        self.config = config
        self.name = name

        # Validate configuration on initialization
        self.validate_config()

    @abstractmethod
    def validate_config(self) -> None:
        """Validate the provider configuration.

        Should raise NotifierConfigError if configuration is invalid.
        """
        pass

    @abstractmethod
    async def send_message(
        self,
        message: str,
        title: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Send a notification message.

        Args:
            message: The message content to send
            title: Optional message title
            data: Optional additional data/metadata

        Raises:
            NotifierMessageError: If sending the message fails
        """
        pass

    @abstractmethod
    async def test_connection(self) -> bool:
        """Test the connection to the notification service.

        Returns:
            True if connection is successful, False otherwise
        """
        pass

    async def close(self) -> None:
        """Close any resources held by the provider.

        Override this method if your provider maintains connections.
        """
        pass

    def __repr__(self) -> str:
        """Return string representation."""
        return f"{self.__class__.__name__}(name={self.name})"
