# Development Guide

This guide explains how to extend the Universal Notifier integration with new providers or features.

## Architecture Overview

```
Integration Entry Point (__init__.py)
    ↓
Service Handler (handle_send_message)
    ↓
Provider Registry (config_entry → providers)
    ↓
Specific Provider Implementation
    └─→ Mattermost / Matrix / HASS
```

## Adding a New Provider

### Step 1: Create Provider Class

Create a new file in `providers/` that inherits from `BaseNotificationProvider`:

```python
# custom_components/notifier/providers/slack.py

from typing import Any, Dict, Optional
import aiohttp
from ..const import CONF_WEBHOOK_URL
from ..errors import NotifierConfigError, NotifierMessageError
from .base import BaseNotificationProvider


class SlackProvider(BaseNotificationProvider):
    """Provider for sending messages via Slack webhooks."""

    def validate_config(self) -> None:
        """Validate Slack configuration."""
        if not self.config.get(CONF_WEBHOOK_URL):
            raise NotifierConfigError("Slack webhook_url is required")

    async def send_message(
        self,
        message: str,
        title: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Send message via Slack webhook."""
        try:
            payload = self._build_payload(message, title, data)
            webhook_url = self.config.get(CONF_WEBHOOK_URL)
            
            async with aiohttp.ClientSession() as session:
                async with session.post(webhook_url, json=payload) as resp:
                    if resp.status != 200:
                        raise NotifierMessageError(f"Slack API error: {resp.status}")
        except Exception as err:
            raise NotifierMessageError(f"Failed to send Slack message: {err}") from err

    async def test_connection(self) -> bool:
        """Test Slack webhook connection."""
        try:
            webhook_url = self.config.get(CONF_WEBHOOK_URL)
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    webhook_url,
                    json={"text": "Connection test"}
                ) as resp:
                    return resp.status == 200
        except Exception:
            return False

    def _build_payload(self, message: str, title: Optional[str], data: Optional[Dict]) -> Dict:
        """Build Slack payload."""
        text = f"*{title}*\n{message}" if title else message
        return {"text": text}
```

### Step 2: Add Constants

Update `const.py` to include configuration keys for your provider:

```python
# Provider type
PROVIDER_TYPE_SLACK = "slack"
PROVIDER_TYPES = [PROVIDER_TYPE_SLACK, ...]

# Slack config keys (reuse CONF_WEBHOOK_URL if applicable)
# or add new ones specific to your provider
```

### Step 3: Register Provider

Update `__init__.py` to create instances of your provider:

```python
from .providers import SlackProvider

async def _create_provider(hass: HomeAssistant, provider_type: str, config: Dict) -> Any:
    # ... existing code ...
    elif provider_type == PROVIDER_TYPE_SLACK:
        return SlackProvider(config, provider_name)
```

### Step 4: Add Config Flow

Update `config_flow.py` with configuration UI step:

```python
async def async_step_slack(self, user_input: Optional[Dict[str, Any]] = None) -> FlowResult:
    """Configure Slack provider."""
    errors = {}
    
    if user_input is not None:
        config = {CONF_WEBHOOK_URL: user_input.get(CONF_WEBHOOK_URL)}
        provider = SlackProvider(config, user_input.get(CONF_PROVIDER_NAME))
        
        if not await provider.test_connection():
            errors["base"] = "connection_failed"
        else:
            # Store config...
            return self.async_create_entry(...)
    
    return self.async_show_form(step_id="slack", ...)
```

### Step 5: Add Strings

Update `strings.json` with UI labels:

```json
{
  "config": {
    "step": {
      "slack": {
        "title": "Slack Configuration",
        "data": {
          "name": "Provider Name",
          "webhook_url": "Webhook URL"
        }
      }
    }
  }
}
```

### Step 6: Export Provider

Update `providers/__init__.py`:

```python
from .slack import SlackProvider

__all__ = [
    "BaseNotificationProvider",
    "SlackProvider",
    # ... other providers
]
```

## Provider Interface Requirements

Every provider must implement these methods:

### `validate_config()`
- Called during initialization
- Should raise `NotifierConfigError` if config is invalid
- Used to validate required keys exist and have reasonable values

### `send_message(message, title=None, data=None)`
- Core method for sending messages
- `message`: Required string content
- `title`: Optional string title
- `data`: Optional dict with additional metadata
- Should raise `NotifierMessageError` on failure
- Must be async

### `test_connection()`
- Test if provider can communicate with service
- Return `True` if successful, `False` otherwise
- Used during config setup
- Should handle exceptions gracefully
- Must be async

### `close()` (optional)
- Called when integration unloads
- Use for cleanup (closing connections, releasing resources)
- Default implementation is a no-op
- Must be async

## Error Handling

Use custom exceptions from `errors.py`:

- `NotifierConfigError`: Configuration validation failed
- `NotifierConnectionError`: Cannot connect to service
- `NotifierAuthenticationError`: Authentication failed
- `NotifierMessageError`: Message sending failed

Example:

```python
try:
    # attempt to send
except aiohttp.ClientConnectorError as err:
    raise NotifierConnectionError(f"Connection failed: {err}") from err
except Exception as err:
    raise NotifierMessageError(f"Send failed: {err}") from err
```

## Testing Your Provider

### Unit Tests

```python
# tests/test_providers/test_slack.py

import pytest
from custom_components.notifier.providers import SlackProvider
from custom_components.notifier.errors import NotifierConfigError


@pytest.mark.asyncio
async def test_slack_send_message():
    config = {"webhook_url": "https://hooks.slack.com/..."}
    provider = SlackProvider(config, "test_slack")
    
    # Should not raise
    await provider.send_message("Test message", "Title")


def test_slack_validate_config():
    config = {}  # Missing webhook_url
    
    with pytest.raises(NotifierConfigError):
        SlackProvider(config, "test")
```

### Integration Tests

Create an automation that tests your provider with real credentials (use test webhooks).

## Best Practices

1. **Timeouts**: Set reasonable timeouts for network requests
2. **Error Messages**: Be descriptive in error messages for debugging
3. **Logging**: Use `_LOGGER.debug()` for detailed information
4. **Resource Cleanup**: Override `close()` to clean up connections
5. **Type Hints**: Use complete type hints for IDE support
6. **Docstrings**: Document public methods
7. **Validation**: Validate config early in `validate_config()`
8. **Formatting**: Format messages appropriately for each service

## Performance Considerations

- Keep `test_connection()` fast (< 5 seconds)
- Use connection pooling for HTTP requests
- Consider caching authentication tokens
- Don't block on I/O in synchronous methods

## Security Considerations

- Never log credentials or sensitive data
- Store passwords in Home Assistant's secure storage
- Validate webhook URLs format
- Use HTTPS for all external communications
- Sanitize user input before sending

## Dependencies

Add external dependencies to `manifest.json`:

```json
{
  "requirements": [
    "slack-sdk>=3.0.0",
    "aiohttp>=3.8.0"
  ]
}
```

Keep dependencies minimal to reduce installation footprint.
