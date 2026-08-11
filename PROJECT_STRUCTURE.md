# Project Structure

```
hass-notifier/
│
├── README.md                           # Main project documentation
├── QUICKSTART.md                       # 5-minute setup guide
├── INSTALL.md                          # Detailed installation & configuration
├── EXAMPLES.md                         # Usage examples and automations
├── DEVELOPMENT.md                      # Guide for extending with new providers
├── ARCHITECTURE.md                     # System design and architecture
├── CHANGELOG.md                        # Version history and roadmap
│
├── requirements.txt                    # Development dependencies
├── .gitignore                          # Git ignore patterns
│
├── custom_components/notifier/
│   │
│   ├── __init__.py                    # Integration setup & service handlers
│   │   - async_setup_entry()          # Load providers and register services
│   │   - async_unload_entry()         # Cleanup on unload
│   │   - _handle_send_message()       # Service call handler
│   │   - _create_provider()           # Factory for provider instances
│   │
│   ├── manifest.json                  # Integration metadata
│   │   - domain: "notifier"
│   │   - version: "0.1.0"
│   │   - requirements: [matrix-client.py, aiohttp]
│   │
│   ├── strings.json                   # UI translations and labels
│   │   - config flow strings
│   │   - service descriptions
│   │   - error messages
│   │
│   ├── const.py                       # Constants and configuration keys
│   │   - DOMAIN = "notifier"
│   │   - SERVICE_SEND_MESSAGE
│   │   - PROVIDER_TYPE_* enums
│   │   - CONF_* configuration keys
│   │
│   ├── errors.py                      # Custom exception hierarchy
│   │   - NotifierError (base)
│   │   - NotifierConfigError
│   │   - NotifierConnectionError
│   │   - NotifierAuthenticationError
│   │   - NotifierMessageError
│   │
│   ├── config_flow.py                 # Configuration UI flow
│   │   - NotifierConfigFlow
│   │     - async_step_user()
│   │     - async_step_add_provider()
│   │     - async_step_mattermost()
│   │     - async_step_matrix()
│   │     - async_step_hass()
│   │   - NotifierOptionsFlow
│   │
│   └── providers/                     # Notification provider implementations
│       │
│       ├── __init__.py               # Provider exports
│       │
│       ├── base.py                   # Abstract base provider class
│       │   - BaseNotificationProvider
│       │     - __init__()
│       │     - validate_config()         [abstract]
│       │     - send_message()            [abstract]
│       │     - test_connection()         [abstract]
│       │     - close()
│       │
│       ├── mattermost.py             # Mattermost webhook implementation
│       │   - MattermostProvider
│       │     - Uses: aiohttp for webhook API calls
│       │     - Features: Rich formatting, attachments, custom username
│       │     - Config: webhook_url, username, icon_url
│       │
│       ├── matrix.py                 # Matrix protocol implementation
│       │   - MatrixProvider
│       │     - Uses: matrix-client.py library
│       │     - Features: Room messaging, connection pooling
│       │     - Config: homeserver, user_id, password, room_id
│       │
│       └── hass.py                   # Home Assistant built-in implementation
│           - HassProvider
│             - Uses: Home Assistant's notify service
│             - Features: Delegates to existing notify service
│             - Config: minimal (just provider name)
│
└── tests/                             # Test suite
    │
    └── test_notifier.py              # Comprehensive tests
        - TestMattermostProvider
          - test_validate_config*
          - test_send_message*
          - test_test_connection*
          - test_build_payload*
        - TestMatrixProvider
          - test_validate_config*
        - Integration tests
          - test_async_setup_entry
          - test_send_message_service


## Configuration Entry Data Structure

After user configures via UI, this structure is stored:

```python
ConfigEntry(
    domain="notifier",
    entry_id="abc123",
    data={
        "provider": {
            "type": "mattermost|matrix|hass",
            "name": "provider_instance_name",
            
            # For Mattermost:
            "webhook_url": "https://...",
            "username": "Bot Name",          # optional
            "icon_url": "https://...",       # optional
            
            # For Matrix:
            "homeserver": "https://matrix.org",
            "user_id": "@bot:matrix.org",
            "password": "***",
            "room_id": "!roomid:matrix.org",
            
            # For HASS:
            # (minimal config, just the type and name)
        }
    }
)
```


## Runtime State Structure

Home Assistant maintains provider instances in memory:

```python
hass.data = {
    "notifier": {
        "entry_id_abc123": {
            "providers": {
                "mattermost_general": MattermostProvider(...),
                "matrix_alerts": MatrixProvider(...),
                "hass_mobile": HassProvider(...),
            },
            "entry": ConfigEntry(...),
        }
    }
}
```


## Service Call Structure

When user calls the service from automation:

```python
ServiceCall(
    domain="notifier",
    service="send_message",
    data={
        # Required:
        "provider": "mattermost_general",   # Key to lookup in registry
        "message": "Hello World",           # Message content
        
        # Optional:
        "title": "Alert",                   # Message title
        "data": {                           # Additional metadata
            "temperature": "25°C",
            "location": "living_room",
        }
    }
)
```


## File Dependencies

```
__init__.py
├── imports: const, errors, config_flow, providers
├── calls: async_setup_entry, async_unload_entry
└── registers: SERVICE_SEND_MESSAGE

config_flow.py
├── imports: const, errors, providers
└── creates: Mattermost/Matrix/HassProvider instances

const.py
└── standalone (no imports)

errors.py
└── standalone (no imports)

providers/base.py
├── imports: errors
└── defines: BaseNotificationProvider ABC

providers/mattermost.py
├── imports: const, errors, base
├── uses: aiohttp (external)
└── defines: MattermostProvider

providers/matrix.py
├── imports: const, errors, base
├── uses: matrix-client (external, optional import)
└── defines: MatrixProvider

providers/hass.py
├── imports: errors, base
├── uses: homeassistant (built-in)
└── defines: HassProvider

providers/__init__.py
├── imports: base, mattermost, matrix, hass
└── exports: all providers

strings.json
└── referenced by: HomeAssistant UI framework

manifest.json
└── referenced by: HomeAssistant integration loader
```


## Adding a New Provider Checklist

When adding a new provider (e.g., Slack):

- [ ] Create `providers/slack.py`
  - [ ] Import from `base`, `const`, `errors`
  - [ ] Define `SlackProvider(BaseNotificationProvider)`
  - [ ] Implement `validate_config()`
  - [ ] Implement `send_message()`
  - [ ] Implement `test_connection()`
  - [ ] Implement `close()` if needed
- [ ] Add to `providers/__init__.py` exports
- [ ] Update `const.py` with `PROVIDER_TYPE_SLACK` and config keys
- [ ] Add config flow step to `config_flow.py`
  - [ ] Add `async_step_slack()`
  - [ ] Add error handling
- [ ] Update `strings.json` with UI labels
- [ ] Update `__init__.py._create_provider()` to handle new type
- [ ] Add tests to `tests/test_notifier.py`
- [ ] Update `DEVELOPMENT.md` example (if using as reference)


## Testing Coverage

The test suite covers:

- ✅ Configuration validation for each provider
- ✅ Message sending with and without title/data
- ✅ Connection testing (success and failure)
- ✅ Payload formatting
- ✅ Integration setup and teardown
- ✅ Service call handling
- ✅ Error scenarios

Run tests:
```bash
pytest tests/test_notifier.py -v
```
