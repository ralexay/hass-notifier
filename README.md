# Home Assistant Universal Notifier Integration

A flexible Home Assistant integration that provides a unified interface for sending notifications through multiple providers.

## Supported Providers

- **Matrix** - Send messages via Matrix protocol (requires matrix-client library)
- **Mattermost** - Send messages via Mattermost webhooks
- **HASS Built-in** - Use Home Assistant's native push notification service

## Features

- 🌐 **100% Web UI Configuration** - No YAML needed! Manage all providers through Home Assistant web interface
- 🔄 **Unified Interface** - Single entry point for all notification providers
- 🔌 **Pluggable Architecture** - Easy to add new notification providers
- ⚙️ **Multiple Providers** - Configure multiple providers, switch easily
- 🎯 **Default Provider** - Use `provider: "default"` in automations and switch providers with just a config change
- 📦 **Type-Safe** - Full type hints for better IDE support
- 🧪 **Connection Testing** - Test provider connection before saving

## Installation

1. Copy the `custom_components/notifier` folder to your Home Assistant `custom_components` directory
2. Restart Home Assistant
3. Go to **Settings → Devices & Services → Create Integration → Universal Notifier**

## Configuration

### Web UI Configuration (Recommended)

All provider configuration is done through the Home Assistant web interface:

1. **Add Integration:** Settings → Devices & Services → Create Integration → Universal Notifier
2. **Add Provider:** Universal Notifier → Configure → Add/Edit/Remove Providers → Add New Provider
3. **Set Default:** Universal Notifier → Configure → Set Default Provider

📖 **Full Guide:** [UI_CONFIGURATION.md](UI_CONFIGURATION.md) - Complete step-by-step instructions

### Service Call

```yaml
service: notifier.send_message
data:
  provider: "default"  # or "mattermost_general", "matrix_alerts", etc.
  title: "Alert"
  message: "This is a test message"
```

**Use `provider: "default"`** to easily switch providers! See [DEFAULT_PROVIDER.md](DEFAULT_PROVIDER.md) for details.

## Provider Configuration

### Mattermost
- `webhook_url` (required): Webhook URL from Mattermost
- `username` (optional): Bot username to display
- `icon_url` (optional): Bot avatar URL

### Matrix
- `homeserver` (required): Matrix homeserver URL
- `user_id` (required): Full user ID (e.g., @bot:matrix.org)
- `password` (required): User password
- `room_id` (required): Room ID to send messages to

### HASS
- Uses Home Assistant's native push notification service
- Requires mobile app or notify service configuration

## Architecture

```
custom_components/notifier/
├── __init__.py                 # Integration setup and service handlers
├── manifest.json              # Integration metadata
├── strings.json               # UI translations
├── config_flow.py             # Configuration UI flow
├── const.py                   # Constants and enums
├── errors.py                  # Custom exceptions
└── providers/
    ├── __init__.py
    ├── base.py               # Abstract base provider
    ├── mattermost.py         # Mattermost implementation
    ├── matrix.py             # Matrix implementation
    └── hass.py               # HASS built-in implementation
```

## Development

Contributions are welcome! To add a new provider:

1. Create a new file in `providers/` (e.g., `slack.py`)
2. Inherit from `BaseNotificationProvider`
3. Implement required methods: `send_message()`, `validate_config()`
4. Register in the main integration
