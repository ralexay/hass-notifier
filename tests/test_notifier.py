"""Tests for the Universal Notifier integration."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from homeassistant.core import HomeAssistant

from custom_components.notifier import async_setup_entry, _resolve_default_provider
from custom_components.notifier.const import (
    CONF_DEFAULT_PROVIDER,
    CONF_PROVIDER_NAME,
    CONF_PROVIDER_TYPE,
    CONF_WEBHOOK_URL,
    DOMAIN,
    PROVIDER_KEYWORD_DEFAULT,
    PROVIDER_TYPE_MATTERMOST,
)
from custom_components.notifier.errors import NotifierConfigError
from custom_components.notifier.providers import MattermostProvider, MatrixProvider


# Test data
MATTERMOST_CONFIG = {
    CONF_PROVIDER_TYPE: PROVIDER_TYPE_MATTERMOST,
    CONF_PROVIDER_NAME: "test_mattermost",
    CONF_WEBHOOK_URL: "https://mattermost.example.com/hooks/test",
}

MATRIX_CONFIG = {
    "type": "matrix",
    "name": "test_matrix",
    "homeserver": "https://matrix.example.org",
    "user_id": "@test:matrix.org",
    "password": "test_password",
    "room_id": "!test:matrix.org",
}


class TestMattermostProvider:
    """Test Mattermost provider."""

    def test_validate_config_missing_webhook(self):
        """Test that webhook_url is required."""
        config = {CONF_PROVIDER_NAME: "test"}
        
        with pytest.raises(NotifierConfigError):
            MattermostProvider(config, "test")

    def test_validate_config_valid(self):
        """Test valid Mattermost configuration."""
        provider = MattermostProvider(MATTERMOST_CONFIG, "test")
        assert provider is not None
        assert provider.name == "test"

    @pytest.mark.asyncio
    async def test_send_message(self):
        """Test sending a message via Mattermost."""
        provider = MattermostProvider(MATTERMOST_CONFIG, "test")
        
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_post.return_value.__aenter__.return_value = mock_response
            
            # Should not raise
            await provider.send_message("Test message", "Test title")

    @pytest.mark.asyncio
    async def test_send_message_with_data(self):
        """Test sending message with additional data."""
        provider = MattermostProvider(MATTERMOST_CONFIG, "test")
        
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_post.return_value.__aenter__.return_value = mock_response
            
            await provider.send_message(
                "Test message",
                "Title",
                {"temperature": 25, "location": "living_room"}
            )

    @pytest.mark.asyncio
    async def test_test_connection_success(self):
        """Test successful connection test."""
        provider = MattermostProvider(MATTERMOST_CONFIG, "test")
        
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_post.return_value.__aenter__.return_value = mock_response
            
            result = await provider.test_connection()
            assert result is True

    @pytest.mark.asyncio
    async def test_test_connection_failure(self):
        """Test failed connection test."""
        provider = MattermostProvider(MATTERMOST_CONFIG, "test")
        
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_post.side_effect = Exception("Connection failed")
            
            result = await provider.test_connection()
            assert result is False

    def test_build_payload_with_title(self):
        """Test payload building with title."""
        provider = MattermostProvider(MATTERMOST_CONFIG, "test")
        payload = provider._build_payload("Test message", "Test title")
        
        assert "**Test title**" in payload["text"]
        assert "Test message" in payload["text"]

    def test_build_payload_without_title(self):
        """Test payload building without title."""
        provider = MattermostProvider(MATTERMOST_CONFIG, "test")
        payload = provider._build_payload("Test message")
        
        assert payload["text"] == "Test message"

    def test_build_payload_with_data(self):
        """Test payload building with additional data."""
        provider = MattermostProvider(MATTERMOST_CONFIG, "test")
        data = {"key1": "value1", "key2": "value2"}
        payload = provider._build_payload("Message", "Title", data)
        
        assert "attachments" in payload
        assert len(payload["attachments"]) > 0


class TestMatrixProvider:
    """Test Matrix provider."""

    def test_validate_config_missing_fields(self):
        """Test that all required fields are required."""
        config = {"homeserver": "https://matrix.org"}
        
        with pytest.raises(NotifierConfigError):
            MatrixProvider(config, "test")

    def test_validate_config_valid(self):
        """Test valid Matrix configuration."""
        provider = MatrixProvider(MATRIX_CONFIG, "test")
        assert provider is not None


# Integration tests
@pytest.mark.asyncio
async def test_async_setup_entry(hass: HomeAssistant):
    """Test integration setup."""
    mock_entry = MagicMock()
    mock_entry.entry_id = "test_entry"
    mock_entry.data = {"provider": MATTERMOST_CONFIG}
    mock_entry.async_on_unload = MagicMock()
    mock_entry.add_update_listener = MagicMock()
    
    hass.data = {}
    
    with patch("custom_components.notifier._create_provider") as mock_create:
        mock_provider = AsyncMock()
        mock_create.return_value = mock_provider
        
        result = await async_setup_entry(hass, mock_entry)
        
        assert result is True
        assert DOMAIN in hass.data
        assert "test_entry" in hass.data[DOMAIN]


@pytest.mark.asyncio
async def test_send_message_service(hass: HomeAssistant):
    """Test send_message service call."""
    from homeassistant.core import ServiceCall
    
    mock_entry = MagicMock()
    mock_entry.entry_id = "test_entry"
    mock_entry.data = {"provider": MATTERMOST_CONFIG}
    mock_entry.async_on_unload = MagicMock()
    mock_entry.add_update_listener = MagicMock()
    
    mock_provider = AsyncMock()
    mock_provider.send_message = AsyncMock()
    
    hass.data = {}
    
    with patch("custom_components.notifier._create_provider") as mock_create:
        mock_create.return_value = mock_provider
        await async_setup_entry(hass, mock_entry)
    
    # Create service call
    call = ServiceCall(
        "notifier",
        "send_message",
        {
            "provider": "test_mattermost",
            "message": "Test message",
            "title": "Test title"
        }
    )
    
    # Get the registered handler
    handlers = hass.services._services.get("notifier", {}).get("send_message", [])
    if handlers:
        await handlers[0](call)
        mock_provider.send_message.assert_called_once()


# Default provider tests
class TestDefaultProvider:
    """Test default provider functionality."""

    def test_resolve_default_provider_configured(self):
        """Test resolving default provider when explicitly configured."""
        entry = MagicMock()
        entry.data = {
            CONF_DEFAULT_PROVIDER: "mattermost_general",
            "provider": {CONF_PROVIDER_NAME: "matrix_alerts"}
        }
        
        result = _resolve_default_provider(entry)
        assert result == "mattermost_general"

    def test_resolve_default_provider_single_provider(self):
        """Test resolving default when only one provider configured."""
        entry = MagicMock()
        entry.data = {
            "provider": {CONF_PROVIDER_NAME: "mattermost_general"}
        }
        
        result = _resolve_default_provider(entry)
        assert result == "mattermost_general"

    def test_resolve_default_provider_none(self):
        """Test resolving default when no provider configured."""
        entry = MagicMock()
        entry.data = {}
        
        result = _resolve_default_provider(entry)
        assert result is None

    def test_resolve_default_provider_none_data(self):
        """Test resolving default when entry.data is None."""
        entry = MagicMock()
        entry.data = None
        
        result = _resolve_default_provider(entry)
        assert result is None


@pytest.mark.asyncio
async def test_send_message_with_default_keyword(hass: HomeAssistant):
    """Test send_message service call with 'default' keyword."""
    from homeassistant.core import ServiceCall
    
    mock_entry = MagicMock()
    mock_entry.entry_id = "test_entry"
    mock_entry.data = {
        "provider": MATTERMOST_CONFIG,
        CONF_DEFAULT_PROVIDER: "test_mattermost"
    }
    mock_entry.async_on_unload = MagicMock()
    mock_entry.add_update_listener = MagicMock()
    
    mock_provider = AsyncMock()
    mock_provider.send_message = AsyncMock()
    
    hass.data = {}
    
    with patch("custom_components.notifier._create_provider") as mock_create:
        mock_create.return_value = mock_provider
        await async_setup_entry(hass, mock_entry)
    
    # Create service call with "default" as provider
    call = ServiceCall(
        "notifier",
        "send_message",
        {
            "provider": PROVIDER_KEYWORD_DEFAULT,  # Use "default" keyword
            "message": "Test message",
            "title": "Test title"
        }
    )
    
    # Get the registered handler
    handlers = hass.services._services.get("notifier", {}).get("send_message", [])
    if handlers:
        await handlers[0](call)
        # Should resolve "default" to actual provider and call send_message
        mock_provider.send_message.assert_called_once()


@pytest.mark.asyncio
async def test_send_message_no_provider_with_default(hass: HomeAssistant):
    """Test send_message without provider when default is configured."""
    from homeassistant.core import ServiceCall
    
    mock_entry = MagicMock()
    mock_entry.entry_id = "test_entry"
    mock_entry.data = {
        "provider": MATTERMOST_CONFIG,
        CONF_DEFAULT_PROVIDER: "test_mattermost"
    }
    mock_entry.async_on_unload = MagicMock()
    mock_entry.add_update_listener = MagicMock()
    
    mock_provider = AsyncMock()
    mock_provider.send_message = AsyncMock()
    
    hass.data = {}
    
    with patch("custom_components.notifier._create_provider") as mock_create:
        mock_create.return_value = mock_provider
        await async_setup_entry(hass, mock_entry)
    
    # Create service call WITHOUT provider specified
    call = ServiceCall(
        "notifier",
        "send_message",
        {
            "message": "Test message"
            # No provider specified - should use default
        }
    )
    
    # Get the registered handler
    handlers = hass.services._services.get("notifier", {}).get("send_message", [])
    if handlers:
        await handlers[0](call)
        # Should use default provider and call send_message
        mock_provider.send_message.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
