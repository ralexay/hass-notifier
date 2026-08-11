"""Custom exceptions for the Universal Notifier integration."""


class NotifierError(Exception):
    """Base exception for notifier errors."""

    pass


class NotifierConfigError(NotifierError):
    """Exception raised for configuration errors."""

    pass


class NotifierProviderError(NotifierError):
    """Exception raised for provider-related errors."""

    pass


class NotifierConnectionError(NotifierProviderError):
    """Exception raised when unable to connect to notification service."""

    pass


class NotifierAuthenticationError(NotifierProviderError):
    """Exception raised when authentication fails."""

    pass


class NotifierMessageError(NotifierProviderError):
    """Exception raised when message sending fails."""

    pass
